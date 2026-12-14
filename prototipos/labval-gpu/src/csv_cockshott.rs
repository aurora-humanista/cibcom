//! Writes the economy as the two CSV files LabVal.java reads (`capital.csv` and
//! `input_output.csv`), with the labels and layout of the UK table, plain `\n` and no quotes.

use crate::economy::Table;
use std::fs::File;
use std::io::{self, BufWriter, Write};
use std::path::Path;

pub const NPISH: &str = "Activities Of Membership Organisations NPISH";
const FINAL_COLUMNS: [&str; 8] = [
    "Total Intermediate Demand",
    "Households",
    "Central Government",
    "Gross Fixed Capital Formation",
    "Exports Of Goods",
    "Exports Of Services",
    "Total Exports",
    "Total Demand For Products At Basic Prices",
];

/// Label of product (and industry) i, zero-based; the last one is NPISH.
fn label(i: usize, n: usize) -> String {
    if i + 1 == n {
        NPISH.to_string()
    } else {
        format!("P{:0w$}", i + 1, w = n.to_string().len())
    }
}

/// Writes an integer stored as f64, without decimals.
fn num(w: &mut impl Write, x: f64) -> io::Result<()> {
    debug_assert!(x.fract() == 0.0 && x >= 0.0);
    write!(w, ",{}", x as u64)
}

/// One row: label, the C columns and the Total Demand column (intermediate + final demand).
fn row(w: &mut impl Write, lbl: &str, v: &[f64], n: usize) -> io::Result<()> {
    w.write_all(lbl.as_bytes())?;
    for &x in v {
        num(w, x)?;
    }
    num(w, v[n] + v[n + 1..=n + 5].iter().sum::<f64>())?;
    w.write_all(b"\n")
}

fn header(w: &mut impl Write, first: &str, n: usize) -> io::Result<()> {
    w.write_all(first.as_bytes())?;
    for j in 0..n {
        write!(w, ",{}", label(j, n))?;
    }
    for c in FINAL_COLUMNS {
        write!(w, ",{c}")?;
    }
    w.write_all(b"\n")
}

pub fn write_csv(t: &Table, dir: &Path) -> io::Result<()> {
    let (e, n) = (&t.eco, t.n);
    let (f, k) = (e.dense_f(), e.dense_k());
    let c = e.c;

    let mut io = BufWriter::new(File::create(dir.join("input_output.csv"))?);
    header(&mut io, "Product", n)?;
    for i in 0..e.r {
        row(&mut io, &label(i, n), &f[i * c..(i + 1) * c], n)?;
    }
    row(&mut io, NPISH, &t.npish_row_io, n)?;
    let rest: [(&str, &Vec<f64>); 7] = [
        ("Total Consumption", &t.total_consumption),
        ("Imports Of Goods And Services", &e.imp),
        ("Taxes Less Subsidies On Products", &t.product_taxes),
        ("Taxes Less Subsidies On Production", &t.production_taxes),
        ("Compensation Of Employees", &e.lab),
        ("Gross Operating Surplus", &t.surplus),
        ("Total Output", &e.out),
    ];
    for (lbl, v) in rest {
        row(&mut io, lbl, v, n)?;
    }
    io.flush()?;

    let mut cap = BufWriter::new(File::create(dir.join("capital.csv"))?);
    header(&mut cap, "PRODUCT", n)?;
    let mut total = vec![0.0f64; c];
    for i in 0..e.r {
        let v = &k[i * c..(i + 1) * c];
        row(&mut cap, &label(i, n), v, n)?;
        total.iter_mut().zip(v).for_each(|(t, x)| *t += x);
    }
    row(&mut cap, NPISH, &t.npish_row_cap, n)?;
    total.iter_mut().zip(&t.npish_row_cap).for_each(|(t, x)| *t += x);
    row(&mut cap, "TOTAL", &total, n)?;
    cap.flush()
}

#[cfg(test)]
mod tests {
    use super::*;
    use crate::economy::{generate, Density};

    fn tmp(name: &str) -> std::path::PathBuf {
        let d = std::env::temp_dir().join(format!("labval-csv-{}-{name}", std::process::id()));
        std::fs::create_dir_all(&d).unwrap();
        d
    }

    fn lines(p: &Path) -> Vec<Vec<String>> {
        std::fs::read_to_string(p)
            .unwrap()
            .lines()
            .map(|l| l.split(',').map(|s| s.to_string()).collect())
            .collect()
    }

    fn find(labels: &[String], target: &str) -> usize {
        labels
            .iter()
            .position(|s| s.trim().eq_ignore_ascii_case(target))
            .unwrap_or_else(|| panic!("missing label: {target}"))
    }

    #[test]
    fn no_cr_comma_or_quotes_in_labels() {
        let t = generate(129, Density::Dense, 1);
        let d = tmp("bytes");
        write_csv(&t, &d).unwrap();
        for f in ["capital.csv", "input_output.csv"] {
            let b = std::fs::read(d.join(f)).unwrap();
            assert!(!b.contains(&b'\r'), "{f} has \\r");
            assert!(!b.contains(&b'"'), "{f} has quotes");
            let ls = lines(&d.join(f));
            let width = ls[0].len();
            assert_eq!(width, t.eco.c + 2, "{f}: header columns");
            for (i, l) in ls.iter().enumerate() {
                assert_eq!(l.len(), width, "{f}: row {i} has {} fields", l.len());
            }
        }
    }

    #[test]
    fn indices_labval_looks_for() {
        let t = generate(129, Density::Sparse, 1);
        let (n, c) = (t.n, t.eco.c);
        let d = tmp("indices");
        write_csv(&t, &d).unwrap();
        let io = lines(&d.join("input_output.csv"));
        let hdr = &io[0];
        let lbl: Vec<String> = io.iter().map(|l| l[0].clone()).collect();
        assert_eq!(find(&lbl, "Activities Of Membership Organisations NPISH"), n);
        let labrow = find(&lbl, "Compensation of employees");
        assert!(lbl[labrow - 3].trim().eq_ignore_ascii_case("Imports Of Goods And Services"));
        find(&lbl, "Total Output");
        find(&lbl, "Gross operating surplus");
        assert_eq!(find(hdr, "Total Exports"), c);
        assert_eq!(find(hdr, "Total Demand for Products at Basic Prices"), c + 1);
        let cap = lines(&d.join("capital.csv"));
        assert_eq!(cap[0].len() - 1, c + 1, "capital: data columns");
        let lblc: Vec<String> = cap.iter().map(|l| l[0].clone()).collect();
        assert_eq!(find(&lblc, "TOTAL"), n + 1);
    }

    #[test]
    fn matches_binary() {
        let t = generate(200, Density::Sparse, 4);
        let e = &t.eco;
        let d = tmp("matches");
        write_csv(&t, &d).unwrap();
        let num = |s: &String| s.trim().parse::<f64>().unwrap();
        let io = lines(&d.join("input_output.csv"));
        let cap = lines(&d.join("capital.csv"));
        let (f, k) = (e.dense_f(), e.dense_k());
        for i in 0..e.r {
            for j in 0..e.c {
                assert_eq!(num(&io[i + 1][j + 1]), f[i * e.c + j], "F[{i}][{j}]");
                assert_eq!(num(&cap[i + 1][j + 1]), k[i * e.c + j], "K[{i}][{j}]");
            }
        }
        let lbl: Vec<String> = io.iter().map(|l| l[0].clone()).collect();
        let (lab, imp, out) = (
            find(&lbl, "Compensation of employees"),
            find(&lbl, "Imports Of Goods And Services"),
            find(&lbl, "Total Output"),
        );
        for j in 0..e.c {
            assert_eq!(num(&io[lab][j + 1]), e.lab[j]);
            assert_eq!(num(&io[imp][j + 1]), e.imp[j]);
            assert_eq!(num(&io[out][j + 1]), e.out[j]);
        }
        // profitrate as LabVal computes it: surplus / capital TOTAL, in the Total Demand column
        let gos = find(&lbl, "Gross operating surplus");
        let lblc: Vec<String> = cap.iter().map(|l| l[0].clone()).collect();
        let tot = find(&lblc, "TOTAL");
        assert_eq!(num(&io[gos][e.c + 1]) / num(&cap[tot][e.c + 1]), e.profitrate);
    }
}
