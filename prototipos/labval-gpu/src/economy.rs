//! Synthetic economy in the layout of the LabVal.java loop, and the deterministic generator.
//!
//! Zero-based indices with the semantics of his loop (see README.md, Formats):
//! `r` = rows that are summed (products 1..n-1 of the CSV), `c` = columns visited (1..exports).

#[derive(Clone, Copy, Debug, PartialEq, Eq)]
pub enum Density {
    Dense,
    Sparse,
}

/// Exactly the arrays the LabVal loop uses; matrices in compressed sparse columns (CSC).
#[derive(Clone, Debug, PartialEq)]
pub struct Economy {
    pub r: usize,
    pub c: usize,
    pub profitrate: f64,
    pub epsilon: f64,
    pub e: f64,
    pub lab: Vec<f64>,
    pub imp: Vec<f64>,
    pub out: Vec<f64>,
    pub y: Vec<f64>,
    pub colptr: Vec<u64>,
    pub rowidx: Vec<u32>,
    pub f: Vec<f64>,
    pub k: Vec<f64>,
}

/// The economy plus what only the CSV needs (the NPISH row, which his loop does not sum, and the
/// tax, total-consumption and surplus rows).
#[derive(Clone, Debug, PartialEq)]
pub struct Table {
    pub eco: Economy,
    pub n: usize,
    pub npish_row_io: Vec<f64>,
    pub npish_row_cap: Vec<f64>,
    pub total_consumption: Vec<f64>,
    pub product_taxes: Vec<f64>,
    pub production_taxes: Vec<f64>,
    pub surplus: Vec<f64>,
}

/// SplitMix64: small, fast and deterministic.
struct Rng(u64);

impl Rng {
    fn next(&mut self) -> u64 {
        self.0 = self.0.wrapping_add(0x9E37_79B9_7F4A_7C15);
        let mut z = self.0;
        z = (z ^ (z >> 30)).wrapping_mul(0xBF58_476D_1CE4_E5B9);
        z = (z ^ (z >> 27)).wrapping_mul(0x94D0_49BB_1331_11EB);
        z ^ (z >> 31)
    }
    /// Uniform integer in [lo, hi], inclusive, returned as f64.
    fn between(&mut self, lo: u64, hi: u64) -> f64 {
        (lo + self.next() % (hi - lo + 1)) as f64
    }
    /// Uniform real in (0, 1].
    fn open_unit(&mut self) -> f64 {
        1.0 - (self.next() >> 11) as f64 / (1u64 << 53) as f64
    }
}

fn floor(x: f64) -> u64 {
    x.floor() as u64
}

/// Generates the economy with the layout of the UK table (rules in README.md, Synthetic economies).
/// Columns: industries 0..n, `Total Intermediate Demand` = n, final demand n+1..=n+5
/// (the last two are exports), `Total Exports` = n+6 = c-1.
pub fn generate(n: usize, d: Density, seed: u64) -> Table {
    assert!(n >= 2, "n must be >= 2");
    let r = n - 1;
    let c = n + 7;
    let (tid, te) = (n, n + 6);
    let mut g = Rng(seed);
    let p = match d {
        Density::Dense => 1.0,
        Density::Sparse => (((n as f64).log2() + 5.0) / n as f64).min(1.0),
    };

    let mut colptr = Vec::with_capacity(c + 1);
    colptr.push(0u64);
    let (mut rowidx, mut f, mut k) = (Vec::new(), Vec::new(), Vec::new());
    let z = || vec![0.0f64; c];
    let (mut npish_io, mut npish_cap, mut tc, mut imp) = (z(), z(), z(), z());
    let (mut tp, mut tpr, mut comp, mut gos, mut out) = (z(), z(), z(), z(), z());
    // per-row sums (all n products) over the industries, for the intermediate-demand column
    let (mut sum_f, mut sum_k) = (vec![0.0f64; n], vec![0.0f64; n]);

    let entry = |i: usize, j: usize, fv: f64, kv: f64,
                 rowidx: &mut Vec<u32>, f: &mut Vec<f64>, k: &mut Vec<f64>,
                 npish_io: &mut Vec<f64>, npish_cap: &mut Vec<f64>| {
        if i < r {
            rowidx.push(i as u32);
            f.push(fv);
            k.push(kv);
        } else {
            npish_io[j] = fv;
            npish_cap[j] = kv;
        }
    };

    // industries
    for j in 0..n {
        let mut i = 0usize;
        loop {
            if p < 1.0 {
                let skip = (g.open_unit().ln() / (1.0 - p).ln()).floor() as usize;
                i = match i.checked_add(skip) {
                    Some(v) => v,
                    None => break,
                };
            }
            if i >= n {
                break;
            }
            let fv = if p < 1.0 { g.between(1, 999) } else { g.between(0, 999) };
            let kv = if fv > 0.0 { g.between(0, 2999) } else { 0.0 };
            entry(i, j, fv, kv, &mut rowidx, &mut f, &mut k, &mut npish_io, &mut npish_cap);
            sum_f[i] += fv;
            sum_k[i] += kv;
            tc[j] += fv;
            i += 1;
        }
        let t = tc[j];
        imp[j] = g.between(0, floor(0.2 * t));
        tp[j] = g.between(0, floor(0.05 * t));
        tpr[j] = g.between(0, floor(0.02 * t));
        comp[j] = g.between(floor(0.3 * t), floor(t)) + 1.0;
        gos[j] = g.between(0, floor(0.5 * t));
        out[j] = t + imp[j] + tp[j] + tpr[j] + comp[j] + gos[j];
        colptr.push(rowidx.len() as u64);
    }

    // Total Intermediate Demand: sum of the industries, row by row
    for i in 0..n {
        entry(i, tid, sum_f[i], sum_k[i], &mut rowidx, &mut f, &mut k, &mut npish_io, &mut npish_cap);
    }
    for v in [&mut tc, &mut imp, &mut tp, &mut tpr, &mut comp, &mut gos, &mut out] {
        v[tid] = v[..n].iter().sum();
    }
    colptr.push(rowidx.len() as u64);

    // final demand: 5 full columns, no capital, no labour, no surplus
    let mut y = vec![0.0f64; r];
    let (mut exp_goods, mut exp_services) = (vec![0.0f64; n], vec![0.0f64; n]);
    for j in n + 1..=n + 5 {
        for i in 0..n {
            let v = g.between(1, 4999);
            entry(i, j, v, 0.0, &mut rowidx, &mut f, &mut k, &mut npish_io, &mut npish_cap);
            if i < r {
                y[i] += v;
            }
            if j == n + 4 {
                exp_goods[i] = v;
            }
            if j == n + 5 {
                exp_services[i] = v;
            }
            tc[j] += v;
        }
        imp[j] = g.between(0, floor(0.1 * tc[j]));
        tp[j] = g.between(0, floor(0.05 * tc[j]));
        out[j] = tc[j] + imp[j] + tp[j];
        colptr.push(rowidx.len() as u64);
    }

    // Total Exports: sum of the two export columns
    for i in 0..n {
        entry(i, te, exp_goods[i] + exp_services[i], 0.0, &mut rowidx, &mut f, &mut k, &mut npish_io, &mut npish_cap);
    }
    for v in [&mut tc, &mut imp, &mut tp, &mut tpr, &mut comp, &mut gos, &mut out] {
        v[te] = v[n + 4] + v[n + 5];
    }
    colptr.push(rowidx.len() as u64);

    // profitrate as LabVal computes it: surplus in the Total Demand column / capital TOTAL in the
    // same column. Total Demand = intermediate + final demand; only the intermediate column has
    // surplus and capital.
    let total_surplus = gos[tid];
    let total_capital: f64 = sum_k.iter().sum();
    let profitrate = total_surplus / total_capital;

    let eco = Economy { r, c, profitrate, epsilon: 0.1, e: 2.0, lab: comp, imp, out, y, colptr, rowidx, f, k };
    Table {
        eco,
        n,
        npish_row_io: npish_io,
        npish_row_cap: npish_cap,
        total_consumption: tc,
        product_taxes: tp,
        production_taxes: tpr,
        surplus: gos,
    }
}

impl Economy {
    fn dense(&self, v: &[f64]) -> Vec<f64> {
        let mut m = vec![0.0f64; self.r * self.c];
        for j in 0..self.c {
            for p in self.colptr[j] as usize..self.colptr[j + 1] as usize {
                m[self.rowidx[p] as usize * self.c + j] = v[p];
            }
        }
        m
    }
    /// F as R × C, row-major (`[row * c + column]`), like his iomatrix.
    pub fn dense_f(&self) -> Vec<f64> {
        self.dense(&self.f)
    }
    /// K as R × C, row-major, like his stockdata.
    pub fn dense_k(&self) -> Vec<f64> {
        self.dense(&self.k)
    }
    pub fn nnz(&self) -> usize {
        self.rowidx.len()
    }
}

#[cfg(test)]
mod tests {
    use super::*;

    #[test]
    fn dimensions() {
        let t = generate(512, Density::Dense, 7);
        assert_eq!(t.n, 512);
        assert_eq!(t.eco.r, 511);
        assert_eq!(t.eco.c, 519);
        assert_eq!(t.eco.y.len(), 511);
        assert_eq!(t.eco.lab.len(), 519);
        assert_eq!(t.eco.colptr.len(), 520);
        assert_eq!(t.eco.epsilon, 0.1);
        assert_eq!(t.eco.e, 2.0);
    }

    #[test]
    fn productive() {
        for d in [Density::Dense, Density::Sparse] {
            let eco = generate(512, d, 7).eco;
            for j in 0..eco.c {
                let (a, b) = (eco.colptr[j] as usize, eco.colptr[j + 1] as usize);
                let sum: f64 = eco.f[a..b].iter().sum();
                assert!(eco.out[j] >= 1.0, "out[{j}] = {}", eco.out[j]);
                assert!(sum < eco.out[j], "column {j}: sum {sum} >= out {}", eco.out[j]);
            }
        }
    }

    #[test]
    fn sparse_density() {
        let n = 10_000;
        let eco = generate(n, Density::Sparse, 1).eco;
        let expected = (n as f64).log2() + 5.0;
        let total: u64 = (0..n).map(|j| eco.colptr[j + 1] - eco.colptr[j]).sum();
        let mean = total as f64 / n as f64;
        assert!((mean - expected).abs() <= 0.15 * expected, "mean {mean}, expected {expected}");
    }

    #[test]
    fn final_demand_is_full() {
        let n = 10_000;
        let eco = generate(n, Density::Sparse, 1).eco;
        for j in n..=n + 6 {
            assert_eq!(eco.colptr[j + 1] - eco.colptr[j], eco.r as u64, "column {j}");
        }
    }

    #[test]
    fn increasing_rows_and_full_dense() {
        let eco = generate(256, Density::Dense, 3).eco;
        assert_eq!(eco.nnz(), eco.r * eco.c);
        let f = eco.dense_f();
        for j in 0..eco.c {
            let (a, b) = (eco.colptr[j] as usize, eco.colptr[j + 1] as usize);
            for p in a..b {
                if p > a {
                    assert!(eco.rowidx[p] > eco.rowidx[p - 1]);
                }
                assert_eq!(f[eco.rowidx[p] as usize * eco.c + j], eco.f[p]);
            }
        }
    }
}
