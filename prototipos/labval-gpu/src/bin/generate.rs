//! generate --n N --density dense|sparse --seed S --out DIR [--csv]
//! Writes DIR/economy.bin (and, with --csv, the two CSV files in the LabVal.java format).

use labval_gpu::binary;
use labval_gpu::economy::{generate, Density};
use std::path::PathBuf;
use std::time::Instant;

fn main() {
    if let Err(e) = run() {
        eprintln!("generate: {e}");
        std::process::exit(1);
    }
}

fn run() -> Result<(), Box<dyn std::error::Error>> {
    let a: Vec<String> = std::env::args().skip(1).collect();
    let opt = |name: &str| -> Option<String> { a.iter().position(|x| x == name).and_then(|i| a.get(i + 1).cloned()) };
    let usage = "usage: generate --n N --density dense|sparse --seed S --out DIR [--csv]";
    let n: usize = opt("--n").ok_or(usage)?.parse()?;
    let d = match opt("--density").ok_or(usage)?.as_str() {
        "dense" => Density::Dense,
        "sparse" => Density::Sparse,
        other => return Err(format!("unknown density: {other}").into()),
    };
    let seed: u64 = opt("--seed").unwrap_or_else(|| "1".into()).parse()?;
    let out = PathBuf::from(opt("--out").ok_or(usage)?);
    let csv = a.iter().any(|x| x == "--csv");
    std::fs::create_dir_all(&out)?;

    let t = Instant::now();
    let table = generate(n, d, seed);
    binary::write(&table.eco, &out.join("economy.bin"))?;
    if csv {
        labval_gpu::csv_cockshott::write_csv(&table, &out)?;
    }
    eprintln!(
        "side=generate n={n} density={} r={} c={} nnz={} generate_ms={:.1}",
        if d == Density::Dense { "dense" } else { "sparse" },
        table.eco.r,
        table.eco.c,
        table.eco.nnz(),
        t.elapsed().as_secs_f64() * 1e3
    );
    Ok(())
}
