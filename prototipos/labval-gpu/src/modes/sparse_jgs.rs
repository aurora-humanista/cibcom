//! Same end point as the LabVal loop, with the jgs pass, on the matrix in CSC (non-zeros only).
//! Same stopping rule as dense-jgs.

use super::{dump_pass, nan_max, Options, RunResult};
use crate::binary::Header;
use crate::economy::Economy;
use crate::gpu::{ms, Gpu, Res};
use cudarc::driver::{LaunchConfig, PushKernelArg};
use std::time::Instant;

const BLOCK: u32 = 128;
const RBLOCK: u32 = 256;
/// Entries per column chunk: no warp walks more than this.
pub const L: usize = 2048;

/// Chunks of at most L entries, in column order: (column, start, end) and, per column, the index
/// of its first chunk (`col_start`, length C + 1).
pub struct Chunks {
    pub col: Vec<u32>,
    pub start: Vec<u64>,
    pub end: Vec<u64>,
    pub col_start: Vec<u32>,
}

pub fn chunks(colptr: &[u64]) -> Chunks {
    let c = colptr.len() - 1;
    let mut p = Chunks { col: Vec::new(), start: Vec::new(), end: Vec::new(), col_start: Vec::with_capacity(c + 1) };
    for j in 0..c {
        p.col_start.push(p.col.len() as u32);
        let (mut a, b) = (colptr[j], colptr[j + 1]);
        while a < b {
            let e = (a + L as u64).min(b);
            p.col.push(j as u32);
            p.start.push(a);
            p.end.push(e);
            a = e;
        }
    }
    p.col_start.push(p.col.len() as u32);
    p
}

/// GPU bytes: rowidx, F, K, the chunks (up to C + nnz/L) and ~16 vectors of C.
pub fn memory_needed(h: &Header) -> usize {
    let nchunks = h.c + h.nnz / L + 1;
    h.nnz * (4 + 8 + 8) + nchunks * (4 + 8 + 8 + 16) + (h.c + 1) * 4 + 16 * 8 * h.c
}

pub fn run(g: &Gpu, eco: &Economy, op: &Options) -> Res<RunResult> {
    let source = [include_str!("../kernels/dense.cu"), include_str!("../kernels/sparse.cu")].concat();
    let (m, nvrtc_ms) = g.compile(&source)?;
    let k_part = m.load_function("csc_partial_jgs")?;
    let k_tot = m.load_function("csc_coltotal")?;
    let k_scl = m.load_function("rescale")?;
    let k_tt = m.load_function("total_sum")?;
    let k_vs = m.load_function("scale_vs")?;
    let k_var = m.load_function("variation")?;
    let t_prep = Instant::now();
    let ch = chunks(&eco.colptr);
    let prepare_ms = ms(t_prep);
    let nchunks = ch.col.len();
    let c = eco.c;
    let mut totprice = 0.0f64;
    for &o in &eco.out {
        totprice += o;
    }
    let s = &g.stream;
    let t = Instant::now();
    let rowidx = s.clone_htod(&eco.rowidx)?;
    let f = s.clone_htod(&eco.f)?;
    let k = s.clone_htod(&eco.k)?;
    let lab = s.clone_htod(&eco.lab)?;
    let imp = s.clone_htod(&eco.imp)?;
    let out = s.clone_htod(&eco.out)?;
    let pcol = s.clone_htod(&ch.col)?;
    let pstart = s.clone_htod(&ch.start)?;
    let pend = s.clone_htod(&ch.end)?;
    let cstart = s.clone_htod(&ch.col_start)?;
    s.synchronize()?;
    let upload_ms = ms(t);

    let cblocks = (c as u32).div_ceil(RBLOCK);
    let mut pa = s.alloc_zeros::<f64>(nchunks.max(1))?;
    let mut pb = s.alloc_zeros::<f64>(nchunks.max(1))?;
    let mut ct = s.alloc_zeros::<f64>(c)?;
    let mut cpp = s.alloc_zeros::<f64>(c)?;
    let mut prev = s.alloc_zeros::<f64>(c)?;
    let mut bsum = s.alloc_zeros::<f64>(cblocks as usize)?;
    let mut tot = s.alloc_zeros::<f64>(1)?;
    let mut bmax = s.alloc_zeros::<f64>(cblocks as usize)?;
    let mut v = s.alloc_zeros::<f64>(c)?;
    let mut vs = s.alloc_zeros::<f64>(c)?;
    let mut vpp = s.alloc_zeros::<f64>(c)?;
    let (ci, cbi, npi) = (c as i32, cblocks as i32, nchunks as i32);
    let exports = (c - 1) as i32;
    // one warp per chunk: BLOCK / 32 chunks per block
    let cfg_part = LaunchConfig { grid_dim: ((nchunks as u32).div_ceil(BLOCK / 32).max(1), 1, 1), block_dim: (BLOCK, 1, 1), shared_mem_bytes: 0 };
    let cfg_tot = LaunchConfig { grid_dim: (cblocks, 1, 1), block_dim: (RBLOCK, 1, 1), shared_mem_bytes: 0 };
    let cfg_one = LaunchConfig { grid_dim: (1, 1, 1), block_dim: (1, 1, 1), shared_mem_bytes: 0 };
    let cfg_vec = LaunchConfig { grid_dim: ((c as u32).div_ceil(BLOCK), 1, 1), block_dim: (BLOCK, 1, 1), shared_mem_bytes: 0 };
    let limit = if op.tol.is_some() { op.max_passes } else { op.passes };
    let (profitrate, epsilon) = (eco.profitrate, eco.epsilon);

    let mut res = RunResult { nvrtc_ms, upload_ms, prepare_ms: Some(prepare_ms), ..Default::default() };
    let (mut hv, mut hpp) = (vec![0.0f64; c], vec![0.0f64; c]);
    let mut hmax = vec![0.0f64; cblocks as usize];
    let runs = op.reps + usize::from(op.dump_passes.is_some());
    for run_idx in 0..runs {
        let recording = op.dump_passes.is_some() && run_idx == 0;
        let t = Instant::now();
        s.memset_zeros(&mut v)?;
        s.memset_zeros(&mut vpp)?;
        s.memset_zeros(&mut prev)?;
        let mut iter = 0usize;
        let mut converged = op.tol.is_none();
        while iter < limit {
            iter += 1;
            let first = i32::from(iter == 1);
            let mut b = s.launch_builder(&k_vs);
            b.arg(&v).arg(&mut vs).arg(&tot).arg(&totprice).arg(&ci).arg(&first);
            unsafe { b.launch(cfg_vec) }?;
            let mut b = s.launch_builder(&k_part);
            b.arg(&pcol).arg(&pstart).arg(&pend).arg(&rowidx).arg(&f).arg(&k).arg(&v).arg(&vs)
                .arg(&mut pa).arg(&mut pb).arg(&npi).arg(&profitrate);
            unsafe { b.launch(cfg_part) }?;
            let mut b = s.launch_builder(&k_tot);
            b.arg(&cstart).arg(&pa).arg(&pb).arg(&lab).arg(&imp).arg(&v).arg(&vpp)
                .arg(&mut ct).arg(&mut cpp).arg(&mut bsum).arg(&ci).arg(&exports);
            unsafe { b.launch(cfg_tot) }?;
            let mut b = s.launch_builder(&k_tt);
            b.arg(&bsum).arg(&cbi).arg(&mut tot);
            unsafe { b.launch(cfg_one) }?;
            if recording {
                s.memcpy_dtoh(&ct, &mut hv)?;
                s.memcpy_dtoh(&cpp, &mut hpp)?;
                dump_pass(op.dump_passes.as_ref().unwrap(), iter, &hv, &hpp)?;
            }
            if let Some(tol) = op.tol {
                let mut b = s.launch_builder(&k_var);
                b.arg(&ct).arg(&mut prev).arg(&mut bmax).arg(&ci);
                unsafe { b.launch(cfg_tot) }?;
                s.memcpy_dtoh(&bmax, &mut hmax)?;
                let m = nan_max(&hmax);
                if iter > 1 && m < tol {
                    converged = true;
                    break;
                }
            } else if iter == op.passes {
                break;
            }
            let normalise = 1i32;
            let mut b = s.launch_builder(&k_scl);
            b.arg(&ct).arg(&cpp).arg(&out).arg(&tot).arg(&mut v).arg(&mut vpp)
                .arg(&ci).arg(&totprice).arg(&epsilon).arg(&normalise);
            unsafe { b.launch(cfg_vec) }?;
        }
        s.synchronize()?;
        if !recording {
            res.loop_ms.push(ms(t));
        }
        res.passes = iter;
        res.converged = converged;
    }
    let t = Instant::now();
    s.memcpy_dtoh(&ct, &mut hv)?;
    s.memcpy_dtoh(&cpp, &mut hpp)?;
    res.download_ms = ms(t);
    res.val = hv;
    res.pp = hpp;
    Ok(res)
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn chunks_cover_the_columns_without_exceeding_l() {
        let colptr = vec![0u64, 3, 3, 3 + 2 * L as u64 + 5, 3 + 2 * L as u64 + 6];
        let p = chunks(&colptr);
        assert_eq!(p.col_start, vec![0, 1, 1, 4, 5]);
        for i in 0..p.col.len() {
            assert!(p.end[i] - p.start[i] <= L as u64 && p.end[i] > p.start[i]);
        }
        assert_eq!(p.start[1], 3);
        assert_eq!(p.end[3], 3 + 2 * L as u64 + 5);
    }
}
