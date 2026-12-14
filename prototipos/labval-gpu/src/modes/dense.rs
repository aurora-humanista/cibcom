//! What the dense modes share: uploading F, K and the vectors, and the memory they need.

use crate::binary::Header;
use crate::economy::Economy;
use crate::gpu::{ms, Gpu, Res};
use cudarc::driver::CudaSlice;
use std::time::Instant;

pub const ROWS_PER_SLICE: usize = 64;

pub struct DenseData {
    pub r: usize,
    pub c: usize,
    pub f: CudaSlice<f64>,
    pub k: CudaSlice<f64>,
    pub lab: CudaSlice<f64>,
    pub imp: CudaSlice<f64>,
    pub out: CudaSlice<f64>,
    /// Σ out in column order, like the totprice of his loop.
    pub totprice: f64,
    pub profitrate: f64,
    pub epsilon: f64,
}

/// GPU bytes for a dense mode: F and K (R × C), the per-slice partials and ~16 vectors of C.
pub fn memory_needed(h: &Header) -> usize {
    let slices = h.r.div_ceil(ROWS_PER_SLICE);
    8 * (2 * h.r * h.c + 2 * slices * h.c + 16 * h.c)
}

/// Builds dense F and K on the host and uploads everything; returns the data and the upload time (ms).
pub fn upload(g: &Gpu, eco: &Economy) -> Res<(DenseData, f64)> {
    let (f, k) = (eco.dense_f(), eco.dense_k());
    let mut totprice = 0.0f64;
    for &o in &eco.out {
        totprice += o;
    }
    let t = Instant::now();
    let s = &g.stream;
    let d = DenseData {
        r: eco.r,
        c: eco.c,
        f: s.clone_htod(&f)?,
        k: s.clone_htod(&k)?,
        lab: s.clone_htod(&eco.lab)?,
        imp: s.clone_htod(&eco.imp)?,
        out: s.clone_htod(&eco.out)?,
        totprice,
        profitrate: eco.profitrate,
        epsilon: eco.epsilon,
    };
    s.synchronize()?;
    Ok((d, ms(t)))
}
