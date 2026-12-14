//! labval-gpu --mode M --input economy.bin [--reps 5] [--passes 11] [--tol X]
//!            [--max-passes 1000 (10000 in the cibcom modes)] [--dump F] [--dump-passes DIR]
//! Modes: dense-jacobi, dense-gs-blocks, dense-jgs, sparse-jgs, cibcom-h, cibcom-x.
//! Exit codes: 0 ok, 1 error, 2 does not fit in the GPU, 3 did not converge.

use labval_gpu::binary;
use labval_gpu::gpu::{ms, DoesNotFit, Gpu, Res};
use labval_gpu::modes::{self, cibcom, dense_gs_blocks, dense_jacobi, dense_jgs, sparse_jgs, Options};
use std::path::PathBuf;
use std::time::Instant;

fn main() {
    let wall = Instant::now();
    match run(wall) {
        Ok(code) => std::process::exit(code),
        Err(e) => {
            if let Some(nf) = e.downcast_ref::<DoesNotFit>() {
                eprintln!("side=rust {nf}");
                std::process::exit(2);
            }
            eprintln!("labval-gpu: {e}");
            std::process::exit(1);
        }
    }
}

/// The mode, the input file and the options, from the command line (without the program name).
fn parse(a: &[String]) -> Res<(String, PathBuf, Options)> {
    let opt = |name: &str| a.iter().position(|x| x == name).and_then(|i| a.get(i + 1).cloned());
    let usage = "usage: labval-gpu --mode M --input economy.bin [options]";
    let mode = opt("--mode").ok_or(usage)?;
    let input = PathBuf::from(opt("--input").ok_or(usage)?);
    // the pass limit of the Java reference: Cibcom.MAX_PASSES for the cibcom modes, LabValCopy's for the rest
    let max_passes = if mode.starts_with("cibcom-") { 10_000 } else { 1000 };
    let op = Options {
        reps: opt("--reps").map(|s| s.parse()).transpose()?.unwrap_or(5),
        passes: opt("--passes").map(|s| s.parse()).transpose()?.unwrap_or(11),
        tol: opt("--tol").map(|s| s.parse()).transpose()?,
        max_passes: opt("--max-passes").map(|s| s.parse()).transpose()?.unwrap_or(max_passes),
        dump: opt("--dump").map(PathBuf::from),
        dump_passes: opt("--dump-passes").map(PathBuf::from),
    };
    if op.reps == 0 {
        return Err("--reps must be at least 1".into());
    }
    Ok((mode, input, op))
}

fn run(wall: Instant) -> Res<i32> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let (mode, input, op) = parse(&a)?;

    let g = Gpu::new()?;
    let header = binary::read_header(&input)?;
    let needed = match mode.as_str() {
        "dense-jacobi" | "dense-gs-blocks" | "dense-jgs" => modes::dense::memory_needed(&header),
        "sparse-jgs" => sparse_jgs::memory_needed(&header),
        "cibcom-h" | "cibcom-x" => cibcom::memory_needed(&header),
        other => return Err(format!("unknown mode: {other}").into()),
    };
    g.check_memory(needed)?;
    // the cibcom modes do not use the capital matrix K: skip it (8 bytes per entry)
    let t_read = Instant::now();
    let eco = if mode.starts_with("cibcom-") { binary::read_without_k(&input)? } else { binary::read(&input)? };
    let read_ms = ms(t_read);
    let r = match mode.as_str() {
        "dense-jacobi" => dense_jacobi::run(&g, &eco, &op)?,
        "dense-gs-blocks" => dense_gs_blocks::run(&g, &eco, &op)?,
        "dense-jgs" => dense_jgs::run(&g, &eco, &op)?,
        "sparse-jgs" => sparse_jgs::run(&g, &eco, &op)?,
        "cibcom-h" => cibcom::run(&g, &eco, &op, cibcom::Quantity::H)?,
        "cibcom-x" => cibcom::run(&g, &eco, &op, cibcom::Quantity::X)?,
        _ => unreachable!(),
    };
    modes::write_output(&mode, &eco, &r, &op)?;
    let prepare = r.prepare_ms.map(|x| format!(" prepare_ms={x:.1}")).unwrap_or_default();
    eprintln!(
        "side=rust mode={mode} n={} context_ms={:.1} read_ms={read_ms:.1}{prepare} nvrtc_ms={:.1} upload_ms={:.1} download_ms={:.3} total_ms={:.1}",
        eco.r + 1,
        g.context_ms,
        r.nvrtc_ms,
        r.upload_ms,
        r.download_ms,
        ms(wall)
    );
    if !r.converged {
        eprintln!("side=rust mode={mode} not_converged=1 passes={}", r.passes);
        return Ok(3);
    }
    Ok(0)
}

#[cfg(test)]
mod tests {
    use super::parse;

    fn args(s: &str) -> Vec<String> {
        s.split_whitespace().map(String::from).collect()
    }

    #[test]
    fn cibcom_modes_allow_as_many_passes_as_cibcom_java() {
        // the Java reference (Cibcom.MAX_PASSES) stops at 10,000 passes; the jgs modes match LabValCopy (1000)
        assert_eq!(parse(&args("--mode cibcom-h --input e.bin")).unwrap().2.max_passes, 10_000);
        assert_eq!(parse(&args("--mode cibcom-x --input e.bin")).unwrap().2.max_passes, 10_000);
        assert_eq!(parse(&args("--mode dense-jgs --input e.bin")).unwrap().2.max_passes, 1000);
        assert_eq!(parse(&args("--mode cibcom-x --input e.bin --max-passes 40")).unwrap().2.max_passes, 40);
    }

    #[test]
    fn zero_repetitions_are_refused() {
        // no repetition means no pass: the output would be the zeroed buffers, reported as a result
        assert!(parse(&args("--mode dense-jacobi --input e.bin --reps 0")).is_err());
        assert!(parse(&args("--mode dense-jacobi --input e.bin --reps 1")).is_ok());
    }
}
