//! Dense Jacobi (the one from the throwaway test, generalized to R × C): 11 fixed passes.

use super::dense::{upload, ROWS_PER_SLICE};
use super::{dump_pass, Options, RunResult};
use crate::economy::Economy;
use crate::gpu::{ms, Gpu, Res};
use cudarc::driver::{LaunchConfig, PushKernelArg};
use std::time::Instant;

const BLOCK: u32 = 128;
const RBLOCK: u32 = 256; // must match sh[256] in dense.cu

pub fn run(g: &Gpu, eco: &Economy, op: &Options) -> Res<RunResult> {
    let (m, nvrtc_ms) = g.compile(include_str!("../kernels/dense.cu"))?;
    let k_part = m.load_function("colsum_partial")?;
    let k_tot = m.load_function("coltotal")?;
    let k_scl = m.load_function("rescale")?;
    let k_tt = m.load_function("total_sum")?;
    let (d, upload_ms) = upload(g, eco)?;
    let s = &g.stream;
    let (r, c) = (d.r, d.c);
    let slices = r.div_ceil(ROWS_PER_SLICE);
    let cblocks = (c as u32).div_ceil(RBLOCK);
    let mut pa = s.alloc_zeros::<f64>(slices * c)?;
    let mut pb = s.alloc_zeros::<f64>(slices * c)?;
    let mut ct = s.alloc_zeros::<f64>(c)?;
    let mut cpp = s.alloc_zeros::<f64>(c)?;
    let mut bsum = s.alloc_zeros::<f64>(cblocks as usize)?;
    let mut tot = s.alloc_zeros::<f64>(1)?;
    let mut v = s.alloc_zeros::<f64>(c)?;
    let mut vpp = s.alloc_zeros::<f64>(c)?;
    let (ri, ci, si, cbi, rps) = (r as i32, c as i32, slices as i32, cblocks as i32, ROWS_PER_SLICE as i32);
    let exports = (c - 1) as i32;
    let cfg_part = LaunchConfig { grid_dim: ((c as u32).div_ceil(BLOCK), slices as u32, 1), block_dim: (BLOCK, 1, 1), shared_mem_bytes: 0 };
    let cfg_tot = LaunchConfig { grid_dim: (cblocks, 1, 1), block_dim: (RBLOCK, 1, 1), shared_mem_bytes: 0 };
    let cfg_one = LaunchConfig { grid_dim: (1, 1, 1), block_dim: (1, 1, 1), shared_mem_bytes: 0 };
    let cfg_scl = LaunchConfig { grid_dim: ((c as u32).div_ceil(BLOCK), 1, 1), block_dim: (BLOCK, 1, 1), shared_mem_bytes: 0 };

    let mut res = RunResult { passes: op.passes, converged: true, nvrtc_ms, upload_ms, ..Default::default() };
    let (mut hv, mut hpp) = (vec![0.0f64; c], vec![0.0f64; c]);
    // one extra run, outside the timer, when the dump of every pass is requested
    let runs = op.reps + usize::from(op.dump_passes.is_some());
    for run_idx in 0..runs {
        let recording = op.dump_passes.is_some() && run_idx == 0;
        let t = Instant::now();
        s.memset_zeros(&mut v)?;
        s.memset_zeros(&mut vpp)?;
        for iter in 1..=op.passes {
            let mut b = s.launch_builder(&k_part);
            b.arg(&d.f).arg(&d.k).arg(&v).arg(&mut pa).arg(&mut pb).arg(&ri).arg(&ci).arg(&rps).arg(&d.profitrate);
            unsafe { b.launch(cfg_part) }?;
            let mut b = s.launch_builder(&k_tot);
            b.arg(&pa).arg(&pb).arg(&d.lab).arg(&d.imp).arg(&v).arg(&vpp)
                .arg(&mut ct).arg(&mut cpp).arg(&mut bsum).arg(&ci).arg(&si).arg(&exports);
            unsafe { b.launch(cfg_tot) }?;
            let mut b = s.launch_builder(&k_tt);
            b.arg(&bsum).arg(&cbi).arg(&mut tot);
            unsafe { b.launch(cfg_one) }?;
            if recording {
                s.memcpy_dtoh(&ct, &mut hv)?;
                s.memcpy_dtoh(&cpp, &mut hpp)?;
                dump_pass(op.dump_passes.as_ref().unwrap(), iter, &hv, &hpp)?;
            }
            let normalise = i32::from(iter < op.passes);
            let mut b = s.launch_builder(&k_scl);
            b.arg(&ct).arg(&cpp).arg(&d.out).arg(&tot).arg(&mut v).arg(&mut vpp)
                .arg(&ci).arg(&d.totprice).arg(&d.epsilon).arg(&normalise);
            unsafe { b.launch(cfg_scl) }?;
        }
        s.synchronize()?;
        if !recording {
            res.loop_ms.push(ms(t));
        }
    }
    let t = Instant::now();
    s.memcpy_dtoh(&ct, &mut hv)?;
    s.memcpy_dtoh(&cpp, &mut hpp)?;
    res.download_ms = ms(t);
    res.val = hv;
    res.pp = hpp;
    Ok(res)
}
