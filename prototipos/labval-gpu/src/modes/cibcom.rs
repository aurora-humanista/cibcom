//! The cibcom computations on the GPU, in Jacobi with the stopping rule of Algoritmos.md (--tol is
//! ε; default 1e-6): `cibcom-h` (§2, H = l + H A, A in CSC) and `cibcom-x` (§1, x = A x + y, A in CSR).
//! Derivation, as in the Java side: a_ij = F_ij / out_j, l_j = lab_j / out_j + imp_j / out_j / e, on
//! the R × R block (columns j < R).

use super::sparse_jgs::{chunks, L};
use super::{nan_max, Options, RunResult};
use crate::binary::Header;
use crate::economy::Economy;
use crate::gpu::{ms, Gpu, Res};
use cudarc::driver::{LaunchConfig, PushKernelArg};
use std::borrow::Cow;
use std::time::Instant;

const BLOCK: u32 = 128;
const RBLOCK: u32 = 256;

#[derive(Clone, Copy, PartialEq, Eq)]
pub enum Quantity {
    H,
    X,
}

/// A in CSC (ptr = colptr) or CSR (ptr = rowptr), with idx = rows or columns, and the base vector.
/// For H, ptr and idx are the economy's own arrays (borrowed, not copied).
struct MatrixParts<'a> {
    ptr: Cow<'a, [u64]>,
    idx: Cow<'a, [u32]>,
    a: Vec<f64>,
    base: Vec<f64>,
}

/// Threads for the host-side preparation: LABVAL_THREADS if set, otherwise every logical core.
fn threads() -> usize {
    if let Some(t) = std::env::var("LABVAL_THREADS").ok().and_then(|s| s.parse::<usize>().ok()) {
        return t.max(1);
    }
    std::thread::available_parallelism().map(|n| n.get()).unwrap_or(1)
}

/// Splits the items 0..m (m = prefix.len() − 1; item k weighs prefix[k+1] − prefix[k]) into at most
/// t contiguous, non-empty ranges of about the same weight, in order, covering every item.
fn balanced_ranges(prefix: &[u64], t: usize) -> Vec<(usize, usize)> {
    let m = prefix.len() - 1;
    let (lo, hi) = (prefix[0], prefix[m]);
    let t = t.max(1);
    let mut out = Vec::with_capacity(t);
    let mut start = 0usize;
    for k in 1..=t {
        let end = if k == t {
            m
        } else {
            let target = lo + (hi - lo) * k as u64 / t as u64;
            prefix.partition_point(|&x| x < target).clamp(start, m)
        };
        if end > start {
            out.push((start, end));
            start = end;
        }
    }
    if out.is_empty() {
        out.push((0, m));
    }
    out
}

/// Cuts the first n items off `rest` and returns them (disjoint mutable pieces for the threads).
fn take_front<'a, T>(rest: &mut &'a mut [T], n: usize) -> &'a mut [T] {
    let (head, tail) = std::mem::take(rest).split_at_mut(n);
    *rest = tail;
    head
}

/// a_ij = F_ij / out_j for the columns j < r, in CSC order; threads take ranges of columns with
/// about the same number of entries.
fn divide_by_out(eco: &Economy, r: usize, t: usize) -> Vec<f64> {
    let cp = &eco.colptr[..=r];
    let mut a = vec![0.0f64; cp[r] as usize];
    std::thread::scope(|s| {
        let mut rest: &mut [f64] = &mut a;
        for (j0, j1) in balanced_ranges(cp, t) {
            let mine = take_front(&mut rest, (cp[j1] - cp[j0]) as usize);
            s.spawn(move || {
                let base = cp[j0] as usize;
                for j in j0..j1 {
                    let o = eco.out[j];
                    for p in cp[j] as usize..cp[j + 1] as usize {
                        mine[p - base] = eco.f[p] / o;
                    }
                }
            });
        }
    });
    a
}

/// Output bytes per row bucket in the CSR transpose (12 bytes per entry): small enough for the
/// scattered writes inside one bucket to stay in cache.
const BUCKET_BYTES: usize = 4 << 20;

/// The R × R block in CSR (columns in increasing order within each row) with a_ij = F_ij / out_j,
/// built from the economy's CSC in three parallel passes that read every entry once:
/// (1) threads take ranges of columns and count their entries per row bucket;
/// (2) each thread copies its entries (row, column, a_ij) into its own region, grouped by bucket,
///     in column order (a few thousand sequential write streams per thread, which stay in cache);
/// (3) threads take ranges of buckets and spread each bucket's entries into its rows, reading the
///     threads' pieces in thread order (= column order), with every write inside one bucket.
/// The order inside each row is the column order, so the result does not depend on t.
fn csr_bucketed(eco: &Economy, r: usize, t: usize, bucket_bytes: usize) -> (Vec<u64>, Vec<u32>, Vec<f64>) {
    let cp = &eco.colptr[..=r];
    let nnz = cp[r] as usize;
    if r == 0 {
        return (vec![0], Vec::new(), Vec::new());
    }
    let rows = &eco.rowidx[..nnz];
    // rows per bucket: a power of two, so the bucket of row i is i >> shift
    let nb_target = (nnz * 12 / bucket_bytes.max(1)).clamp(1, r);
    let shift = r.div_ceil(nb_target).next_power_of_two().trailing_zeros();
    let rpb = 1usize << shift;
    let nb = r.div_ceil(rpb);
    let cols = balanced_ranges(cp, t);

    // (1) counts[k][b] = entries of thread k in bucket b
    let counts: Vec<Vec<u64>> = std::thread::scope(|s| {
        let hs: Vec<_> = cols
            .iter()
            .map(|&(j0, j1)| {
                s.spawn(move || {
                    let mut c = vec![0u64; nb];
                    for &i in &rows[cp[j0] as usize..cp[j1] as usize] {
                        c[(i as usize) >> shift] += 1;
                    }
                    c
                })
            })
            .collect();
        hs.into_iter().map(|h| h.join().expect("count thread")).collect()
    });
    // inner[k][b] = where bucket b starts inside thread k's region; bstart[b] = where bucket b
    // starts in the output (buckets hold consecutive rows, so they follow each other)
    let inner: Vec<Vec<u64>> = counts
        .iter()
        .map(|c| {
            let mut o = vec![0u64; nb];
            for b in 1..nb {
                o[b] = o[b - 1] + c[b - 1];
            }
            o
        })
        .collect();
    let mut bstart = vec![0u64; nb + 1];
    for b in 0..nb {
        bstart[b + 1] = bstart[b] + counts.iter().map(|c| c[b]).sum::<u64>();
    }

    // (2) thread k's region is [cp[j0], cp[j1]) of the temporary arrays, grouped by bucket
    let (mut trow, mut tcol, mut tval) = (vec![0u32; nnz], vec![0u32; nnz], vec![0.0f64; nnz]);
    std::thread::scope(|s| {
        let (mut rr, mut rc, mut rv): (&mut [u32], &mut [u32], &mut [f64]) = (&mut trow, &mut tcol, &mut tval);
        for (k, &(j0, j1)) in cols.iter().enumerate() {
            let len = (cp[j1] - cp[j0]) as usize;
            let (mr, mc, mv) = (take_front(&mut rr, len), take_front(&mut rc, len), take_front(&mut rv, len));
            let mut pos = inner[k].clone();
            s.spawn(move || {
                for j in j0..j1 {
                    let o = eco.out[j];
                    for p in cp[j] as usize..cp[j + 1] as usize {
                        let i = rows[p];
                        let q = &mut pos[(i as usize) >> shift];
                        let e = *q as usize;
                        mr[e] = i;
                        mc[e] = j as u32;
                        mv[e] = eco.f[p] / o;
                        *q += 1;
                    }
                }
            });
        }
    });

    // (3) threads take ranges of buckets with about the same number of entries
    let mut rowptr = vec![0u64; r + 1];
    let (mut idx, mut a) = (vec![0u32; nnz], vec![0.0f64; nnz]);
    std::thread::scope(|s| {
        let (trow, tcol, tval) = (&trow, &tcol, &tval);
        let (counts, inner, cols, bstart) = (&counts, &inner, &cols, &bstart);
        let mut rp: &mut [u64] = &mut rowptr[1..];
        let (mut ri, mut ra): (&mut [u32], &mut [f64]) = (&mut idx, &mut a);
        for (b0, b1) in balanced_ranges(bstart, t) {
            let (i0, i1) = (b0 * rpb, (b1 * rpb).min(r));
            let len = (bstart[b1] - bstart[b0]) as usize;
            let (mp, mi, ma) = (take_front(&mut rp, i1 - i0), take_front(&mut ri, len), take_front(&mut ra, len));
            s.spawn(move || {
                let out0 = bstart[b0];
                let mut pos = vec![0u64; rpb];
                for b in b0..b1 {
                    let (ib0, ib1) = (b * rpb, ((b + 1) * rpb).min(r));
                    // the pieces of bucket b, one per thread of pass (2), in thread order
                    let piece = |k: usize| {
                        let st = (cp[cols[k].0] + inner[k][b]) as usize;
                        st..st + counts[k][b] as usize
                    };
                    let pos = &mut pos[..ib1 - ib0];
                    pos.iter_mut().for_each(|c| *c = 0);
                    for k in 0..cols.len() {
                        for &i in &trow[piece(k)] {
                            pos[i as usize - ib0] += 1;
                        }
                    }
                    // first position of each row (relative to this range's output) and rowptr
                    let mut acc = bstart[b] - out0;
                    for (li, c) in pos.iter_mut().enumerate() {
                        let n = *c;
                        *c = acc;
                        acc += n;
                        mp[ib0 - i0 + li] = out0 + acc;
                    }
                    for k in 0..cols.len() {
                        for e in piece(k) {
                            let q = &mut pos[trow[e] as usize - ib0];
                            mi[*q as usize] = tcol[e];
                            ma[*q as usize] = tval[e];
                            *q += 1;
                        }
                    }
                }
            });
        }
    });
    (rowptr, idx, a)
}

fn derive(eco: &Economy, q: Quantity) -> MatrixParts<'_> {
    derive_with(eco, q, threads())
}

fn derive_with(eco: &Economy, q: Quantity, t: usize) -> MatrixParts<'_> {
    let r = eco.r;
    match q {
        Quantity::H => {
            let nnz_a = eco.colptr[r] as usize;
            let l = (0..r).map(|j| eco.lab[j] / eco.out[j] + eco.imp[j] / eco.out[j] / eco.e).collect();
            MatrixParts {
                ptr: Cow::Borrowed(&eco.colptr[..=r]),
                idx: Cow::Borrowed(&eco.rowidx[..nnz_a]),
                a: divide_by_out(eco, r, t),
                base: l,
            }
        }
        Quantity::X => {
            let (ptr, idx, a) = csr_bucketed(eco, r, t, BUCKET_BYTES);
            MatrixParts { ptr: Cow::Owned(ptr), idx: Cow::Owned(idx), a, base: eco.y.clone() }
        }
    }
}

/// GPU bytes: A (index + value), the chunks and ~8 vectors of R.
pub fn memory_needed(h: &Header) -> usize {
    let nchunks = h.r + h.nnz / L + 1;
    h.nnz * (4 + 8) + nchunks * (4 + 8 + 8 + 8) + 8 * 8 * h.c
}

pub fn run(g: &Gpu, eco: &Economy, op: &Options, q: Quantity) -> Res<RunResult> {
    let (m, nvrtc_ms) = g.compile(include_str!("../kernels/cibcom.cu"))?;
    let k_part = m.load_function("cib_partial")?;
    let k_sum = m.load_function("cib_sum")?;
    let k_var = m.load_function("cib_variation")?;
    let t = Instant::now();
    let mat = derive(eco, q);
    let ch = chunks(&mat.ptr);
    let prepare_ms = ms(t);
    let (r, np) = (eco.r, ch.col.len());
    let eps = op.tol.unwrap_or(1e-6);
    let mode = if q == Quantity::H { 0i32 } else { 1i32 };

    let s = &g.stream;
    let t = Instant::now();
    let idx = s.clone_htod(&mat.idx[..])?;
    let a = s.clone_htod(&mat.a)?;
    let base = s.clone_htod(&mat.base)?;
    let pstart = s.clone_htod(&ch.start)?;
    let pend = s.clone_htod(&ch.end)?;
    let cstart = s.clone_htod(&ch.col_start)?;
    s.synchronize()?;
    let upload_ms = ms(t);

    let rblocks = (r as u32).div_ceil(RBLOCK);
    let mut part = s.alloc_zeros::<f64>(np.max(1))?;
    let mut z = [s.alloc_zeros::<f64>(r)?, s.alloc_zeros::<f64>(r)?];
    let mut bmax = s.alloc_zeros::<f64>(rblocks as usize)?;
    let (ri, npi) = (r as i32, np as i32);
    // one warp per chunk: BLOCK / 32 chunks per block
    let cfg_part = LaunchConfig { grid_dim: ((np as u32).div_ceil(BLOCK / 32).max(1), 1, 1), block_dim: (BLOCK, 1, 1), shared_mem_bytes: 0 };
    let cfg_vec = LaunchConfig { grid_dim: ((r as u32).div_ceil(BLOCK), 1, 1), block_dim: (BLOCK, 1, 1), shared_mem_bytes: 0 };
    let cfg_red = LaunchConfig { grid_dim: (rblocks, 1, 1), block_dim: (RBLOCK, 1, 1), shared_mem_bytes: 0 };

    let mut res = RunResult { nvrtc_ms, upload_ms, prepare_ms: Some(prepare_ms), ..Default::default() };
    let mut hmax = vec![0.0f64; rblocks as usize];
    let mut current = 0usize;
    for _ in 0..op.reps {
        let t = Instant::now();
        // H ← l or x ← y
        s.memcpy_dtod(&base, &mut z[0])?;
        current = 0;
        let (mut iter, mut converged) = (0usize, false);
        while iter < op.max_passes {
            iter += 1;
            let (old, fresh) = if current == 0 {
                let (x, y) = z.split_at_mut(1);
                (&x[0], &mut y[0])
            } else {
                let (x, y) = z.split_at_mut(1);
                (&y[0], &mut x[0])
            };
            let mut b = s.launch_builder(&k_part);
            b.arg(&pstart).arg(&pend).arg(&idx).arg(&a).arg(old).arg(&mut part).arg(&npi);
            unsafe { b.launch(cfg_part) }?;
            let mut b = s.launch_builder(&k_sum);
            b.arg(&cstart).arg(&part).arg(&base).arg(&mut *fresh).arg(&ri);
            unsafe { b.launch(cfg_vec) }?;
            let mut b = s.launch_builder(&k_var);
            b.arg(&*fresh).arg(old).arg(&mut bmax).arg(&ri).arg(&eps).arg(&mode);
            unsafe { b.launch(cfg_red) }?;
            current = 1 - current;
            s.memcpy_dtoh(&bmax, &mut hmax)?;
            if nan_max(&hmax) < eps {
                converged = true;
                break;
            }
        }
        s.synchronize()?;
        res.loop_ms.push(ms(t));
        res.passes = iter;
        res.converged = converged;
    }
    let t = Instant::now();
    let mut hz = vec![0.0f64; r];
    s.memcpy_dtoh(&z[current], &mut hz)?;
    res.download_ms = ms(t);
    res.val = hz;
    Ok(res)
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::economy::{generate, Density};

    /// The single-threaded derivation (the code before parallelization) that the parallel one must
    /// reproduce bit for bit: (ptr, idx, a, base).
    fn derive_serial(eco: &Economy, q: Quantity) -> (Vec<u64>, Vec<u32>, Vec<f64>, Vec<f64>) {
        let r = eco.r;
        let nnz_a = eco.colptr[r] as usize;
        let mut a = Vec::with_capacity(nnz_a);
        for j in 0..r {
            for p in eco.colptr[j] as usize..eco.colptr[j + 1] as usize {
                a.push(eco.f[p] / eco.out[j]);
            }
        }
        match q {
            Quantity::H => {
                let l = (0..r).map(|j| eco.lab[j] / eco.out[j] + eco.imp[j] / eco.out[j] / eco.e).collect();
                (eco.colptr[..=r].to_vec(), eco.rowidx[..nnz_a].to_vec(), a, l)
            }
            Quantity::X => {
                let mut count = vec![0u64; r + 1];
                for &i in &eco.rowidx[..nnz_a] {
                    count[i as usize + 1] += 1;
                }
                for i in 0..r {
                    count[i + 1] += count[i];
                }
                let mut pos = count.clone();
                let (mut idx, mut ar) = (vec![0u32; nnz_a], vec![0.0f64; nnz_a]);
                for j in 0..r {
                    for p in eco.colptr[j] as usize..eco.colptr[j + 1] as usize {
                        let i = eco.rowidx[p] as usize;
                        let t = pos[i] as usize;
                        pos[i] += 1;
                        idx[t] = j as u32;
                        ar[t] = a[p];
                    }
                }
                (count, idx, ar, eco.y.clone())
            }
        }
    }

    fn bits(v: &[f64]) -> Vec<u64> {
        v.iter().map(|x| x.to_bits()).collect()
    }

    #[test]
    fn parallel_derivation_matches_serial_bit_for_bit() {
        for (n, d) in [(300, Density::Sparse), (200, Density::Dense), (5000, Density::Sparse)] {
            let eco = generate(n, d, 3).eco;
            for q in [Quantity::H, Quantity::X] {
                let (ptr, idx, a, base) = derive_serial(&eco, q);
                for t in [1, 2, 3, 7, 24, 1000] {
                    let got = derive_with(&eco, q, t);
                    assert_eq!(&*got.ptr, &ptr[..], "ptr n={n} t={t}");
                    assert_eq!(&*got.idx, &idx[..], "idx n={n} t={t}");
                    assert_eq!(bits(&got.a), bits(&a), "a n={n} t={t}");
                    assert_eq!(bits(&got.base), bits(&base), "base n={n} t={t}");
                }
            }
        }
    }

    #[test]
    fn bucketed_transpose_matches_serial_with_many_buckets() {
        for (n, d) in [(300, Density::Sparse), (200, Density::Dense), (5000, Density::Sparse)] {
            let eco = generate(n, d, 3).eco;
            let (ptr, idx, a, _) = derive_serial(&eco, Quantity::X);
            for t in [1, 3, 24] {
                for bytes in [1, 100, 5000, BUCKET_BYTES] {
                    let (gp, gi, ga) = csr_bucketed(&eco, eco.r, t, bytes);
                    assert_eq!(gp, ptr, "rowptr n={n} t={t} bytes={bytes}");
                    assert_eq!(gi, idx, "idx n={n} t={t} bytes={bytes}");
                    assert_eq!(bits(&ga), bits(&a), "a n={n} t={t} bytes={bytes}");
                }
            }
        }
    }

    #[test]
    fn balanced_ranges_are_contiguous_and_cover_everything() {
        let prefix: Vec<u64> = [0u64, 5, 5, 6, 40, 41, 41, 100].to_vec();
        for t in [1, 2, 3, 5, 7, 20] {
            let rg = balanced_ranges(&prefix, t);
            assert!(rg.len() <= t && !rg.is_empty());
            assert_eq!(rg[0].0, 0);
            assert_eq!(rg.last().unwrap().1, prefix.len() - 1);
            for w in rg.windows(2) {
                assert_eq!(w[0].1, w[1].0);
            }
        }
    }
}
