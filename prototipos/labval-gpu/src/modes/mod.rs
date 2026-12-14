//! The GPU modes, the shared options and the output (dump and timing lines, see README.md, Formats).

pub mod cibcom;
pub mod dense;
pub mod dense_gs_blocks;
pub mod dense_jacobi;
pub mod dense_jgs;
pub mod sparse_jgs;

use crate::economy::Economy;
use std::fs::File;
use std::io::{self, BufWriter, Write};
use std::path::{Path, PathBuf};

#[derive(Clone, Debug)]
pub struct Options {
    pub reps: usize,
    pub passes: usize,
    pub tol: Option<f64>,
    pub max_passes: usize,
    pub dump: Option<PathBuf>,
    pub dump_passes: Option<PathBuf>,
}

#[derive(Clone, Debug, Default)]
pub struct RunResult {
    pub val: Vec<f64>,
    pub pp: Vec<f64>,
    pub passes: usize,
    pub converged: bool,
    pub nvrtc_ms: f64,
    pub upload_ms: f64,
    /// Host-side preparation before the upload (derivation, chunking), for the modes that have one.
    pub prepare_ms: Option<f64>,
    pub loop_ms: Vec<f64>,
    pub download_ms: f64,
}

/// One number per line, the shortest representation that reads back as the same double.
pub fn write_dump(path: &Path, val: &[f64], pp: &[f64]) -> io::Result<()> {
    let mut w = BufWriter::new(File::create(path)?);
    for x in val.iter().chain(pp) {
        writeln!(w, "{x}")?;
    }
    w.flush()
}

pub fn dump_pass(dir: &Path, k: usize, val: &[f64], pp: &[f64]) -> io::Result<()> {
    std::fs::create_dir_all(dir)?;
    write_dump(&dir.join(format!("pass_{k:02}.txt")), val, pp)
}

/// Maximum that propagates NaN (f64::max would ignore a NaN and report "converged" on corrupt data).
pub fn nan_max(v: &[f64]) -> f64 {
    v.iter().fold(0.0f64, |a, &b| if a.is_nan() || b.is_nan() { f64::NAN } else { a.max(b) })
}

pub fn density_label(eco: &Economy) -> &'static str {
    if eco.nnz() == eco.r * eco.c { "dense" } else { "sparse" }
}

/// Timing lines on stderr (one per repetition) and the dump, if requested.
pub fn write_output(mode: &str, eco: &Economy, r: &RunResult, op: &Options) -> io::Result<()> {
    let n = eco.r + 1;
    let sum: f64 = r.val.iter().sum();
    for (i, t) in r.loop_ms.iter().enumerate() {
        eprintln!(
            "side=rust mode={mode} n={n} density={} rep={} loop_ms={t:.3} passes={} sum_val={sum:.6}",
            density_label(eco),
            i + 1,
            r.passes
        );
    }
    if let Some(p) = &op.dump {
        write_dump(p, &r.val, &r.pp)?;
    }
    Ok(())
}
