package labval;

import java.nio.file.Paths;
import java.util.Locale;

/** The cibcom computations (Algoritmos.md §1 and §2), as written there, sparse, 1 core, on the
 *  product × industry block R × R of the economy: a_ij = F_ij / out_j,
 *  l_j = lab_j / out_j + imp_j / out_j / e (imports as "export labour"), y_i.
 *  On every core (--threads, default all logical cores): h-par (the same Jacobi passes) and x-par
 *  (Jacobi, as on the GPU).
 *  Usage: Cibcom --quantity h|x|h-par|x-par|direct-h|direct-x --input F [--eps 1e-6] [--reps 3] [--warmup 0]
 *         [--dump F] */
public final class Cibcom {
    static final int MAX_PASSES = 10_000;

    /** Derived from the economy: A in CSC (columns j < R) and in CSR, l and y. */
    static final class Derived {
        int R;
        long[] cp, rp;
        int[] ri, ci;
        double[] a, ar, l, y;
    }

    static Derived derive(Problem p) {
        if (p.cibcomCache != null) return p.cibcomCache;
        Derived d = new Derived();
        int R = d.R = p.R;
        d.cp = new long[R + 1];
        long nnz = p.colptr[R];
        d.ri = new int[Math.toIntExact(nnz)];
        d.a = new double[d.ri.length];
        int[] perRow = new int[R];
        for (int j = 0; j < R; j++) {
            d.cp[j] = p.colptr[j];
            for (long q = p.colptr[j]; q < p.colptr[j + 1]; q++) {
                d.ri[(int) q] = p.rowidx[(int) q];
                d.a[(int) q] = p.F[(int) q] / p.out[j];
                perRow[p.rowidx[(int) q]]++;
            }
        }
        d.cp[R] = nnz;
        d.rp = new long[R + 1];
        for (int i = 0; i < R; i++) d.rp[i + 1] = d.rp[i] + perRow[i];
        d.ci = new int[d.ri.length];
        d.ar = new double[d.ri.length];
        long[] pos = d.rp.clone();
        for (int j = 0; j < R; j++)
            for (long q = d.cp[j]; q < d.cp[j + 1]; q++) {
                int i = d.ri[(int) q];
                int t = (int) pos[i]++;
                d.ci[t] = j;
                d.ar[t] = d.a[(int) q];
            }
        d.l = new double[R];
        for (int j = 0; j < R; j++) d.l[j] = p.lab[j] / p.out[j] + p.imp[j] / p.out[j] / p.e;
        d.y = p.y.clone();
        p.cibcomCache = d;
        return d;
    }

    /** One pass of §2: N_j = l_j + Σ_i H_i a_ij (non-zeros of column j). */
    private static void passH(Derived d, double[] H, double[] N) {
        for (int j = 0; j < d.R; j++) {
            double s = d.l[j];
            for (int q = (int) d.cp[j], end = (int) d.cp[j + 1]; q < end; q++) s += H[d.ri[q]] * d.a[q];
            N[j] = s;
        }
    }

    /** §2, Jacobi: H ← l; repeat until max_j |H_j^new − H_j| / max(ε, H_j) < ε.
     *  passesOut[0] = passes; passesOut[1] (if present) = 1 if it converged. */
    static double[] embodiedHours(Problem p, double eps, int[] passesOut) {
        Derived d = derive(p);
        double[] H = d.l.clone(), N = new double[d.R];
        int k = 0;
        boolean conv = false;
        while (k < MAX_PASSES) {
            k++;
            passH(d, H, N);
            double m = 0;
            for (int j = 0; j < d.R; j++) m = Math.max(m, Math.abs(N[j] - H[j]) / Math.max(eps, H[j]));
            double[] t = H; H = N; N = t;
            if (m < eps) { conv = true; break; }
        }
        passesOut[0] = k;
        if (passesOut.length > 1) passesOut[1] = conv ? 1 : 0;
        return H;
    }

    /** H after exactly k passes of §2 (k = 0 returns l). */
    static double[] embodiedHoursFixed(Problem p, int k) {
        Derived d = derive(p);
        double[] H = d.l.clone(), N = new double[d.R];
        for (int i = 0; i < k; i++) { passH(d, H, N); double[] t = H; H = N; N = t; }
        return H;
    }

    /** §1, Gauss–Seidel: x ← y; sweep i = 1..R using the x_j already updated; repeat until
     *  max_i |x_i − x_i^previous| / max(1, x_i) < ε. */
    static double[] materialBalance(Problem p, double eps, int[] passesOut) {
        Derived d = derive(p);
        double[] x = d.y.clone();
        int k = 0;
        boolean conv = false;
        while (k < MAX_PASSES) {
            k++;
            double m = 0;
            for (int i = 0; i < d.R; i++) {
                double s = d.y[i];
                for (int q = (int) d.rp[i], end = (int) d.rp[i + 1]; q < end; q++) s += d.ar[q] * x[d.ci[q]];
                m = Math.max(m, Math.abs(s - x[i]) / Math.max(1.0, s));
                x[i] = s;
            }
            if (m < eps) { conv = true; break; }
        }
        passesOut[0] = k;
        if (passesOut.length > 1) passesOut[1] = conv ? 1 : 0;
        return x;
    }

    /** §2 on every core: the same Jacobi passes as embodiedHours, the columns split by number of
     *  entries; every N_j is computed exactly as there, so the result is the same, bit for bit. */
    static double[] embodiedHoursPar(Problem p, double eps, int[] passesOut, Parallel par) {
        Derived d = derive(p);
        final int R = d.R;
        double[] H = d.l.clone(), N = new double[R];
        final int[] cuts = Parallel.balanced(d.cp, R, par.threads);
        final double[] maxs = new double[cuts.length - 1];
        int k = 0;
        boolean conv = false;
        while (k < MAX_PASSES) {
            k++;
            final double[] old = H, fresh = N;
            java.util.Arrays.fill(maxs, 0);
            par.run(cuts, (part, j0, j1) -> {
                double m = 0;
                for (int j = j0; j < j1; j++) {
                    double s = d.l[j];
                    for (int q = (int) d.cp[j], end = (int) d.cp[j + 1]; q < end; q++) s += old[d.ri[q]] * d.a[q];
                    fresh[j] = s;
                    m = Math.max(m, Math.abs(s - old[j]) / Math.max(eps, old[j]));
                }
                maxs[part] = m;
            });
            double m = 0;
            for (double x : maxs) m = Math.max(m, x);
            H = fresh;
            N = old;
            if (m < eps) { conv = true; break; }
        }
        passesOut[0] = k;
        if (passesOut.length > 1) passesOut[1] = conv ? 1 : 0;
        return H;
    }

    /** §1 on every core, in Jacobi (as on the GPU; the Gauss–Seidel of Algoritmos.md is sequential):
     *  x ← y; x_i ← y_i + Σ_j a_ij x_j for every row at once, the rows split by number of entries;
     *  stops when max_i |x_i − x_i^previous| / max(1, x_i) < ε. */
    static double[] materialBalancePar(Problem p, double eps, int[] passesOut, Parallel par) {
        Derived d = derive(p);
        final int R = d.R;
        double[] x = d.y.clone(), nx = new double[R];
        final int[] cuts = Parallel.balanced(d.rp, R, par.threads);
        final double[] maxs = new double[cuts.length - 1];
        int k = 0;
        boolean conv = false;
        while (k < MAX_PASSES) {
            k++;
            final double[] old = x, fresh = nx;
            java.util.Arrays.fill(maxs, 0);
            par.run(cuts, (part, i0, i1) -> {
                double m = 0;
                for (int i = i0; i < i1; i++) {
                    double s = d.y[i];
                    for (int q = (int) d.rp[i], end = (int) d.rp[i + 1]; q < end; q++) s += d.ar[q] * old[d.ci[q]];
                    fresh[i] = s;
                    m = Math.max(m, Math.abs(s - old[i]) / Math.max(1.0, s));
                }
                maxs[part] = m;
            });
            double m = 0;
            for (double v : maxs) m = Math.max(m, v);
            x = fresh;
            nx = old;
            if (m < eps) { conv = true; break; }
        }
        passesOut[0] = k;
        if (passesOut.length > 1) passesOut[1] = conv ? 1 : 0;
        return x;
    }

    /** Solves M z = b by Gaussian elimination with partial pivoting (M is destroyed). */
    private static double[] solve(double[][] M, double[] b) {
        int n = b.length;
        double[] z = b.clone();
        for (int k = 0; k < n; k++) {
            int piv = k;
            for (int i = k + 1; i < n; i++) if (Math.abs(M[i][k]) > Math.abs(M[piv][k])) piv = i;
            double[] tr = M[k]; M[k] = M[piv]; M[piv] = tr;
            double tz = z[k]; z[k] = z[piv]; z[piv] = tz;
            double[] mk = M[k];
            for (int i = k + 1; i < n; i++) {
                double[] mi = M[i];
                double f = mi[k] / mk[k];
                if (f == 0) continue;
                for (int j = k; j < n; j++) mi[j] -= f * mk[j];
                z[i] -= f * z[k];
            }
        }
        for (int k = n - 1; k >= 0; k--) {
            double s = z[k];
            for (int j = k + 1; j < n; j++) s -= M[k][j] * z[j];
            z[k] = s / M[k][k];
        }
        return z;
    }

    /** H = l (I − A)⁻¹, solving (I − A)ᵀ Hᵀ = lᵀ densely. */
    static double[] directH(Problem p) {
        Derived d = derive(p);
        double[][] M = new double[d.R][d.R];
        for (int j = 0; j < d.R; j++) {
            M[j][j] = 1.0;
            for (long q = d.cp[j]; q < d.cp[j + 1]; q++) M[j][d.ri[(int) q]] -= d.a[(int) q];
        }
        return solve(M, d.l);
    }

    /** x = (I − A)⁻¹ y, densely. */
    static double[] directX(Problem p) {
        Derived d = derive(p);
        double[][] M = new double[d.R][d.R];
        for (int j = 0; j < d.R; j++) {
            M[j][j] += 1.0;
            for (long q = d.cp[j]; q < d.cp[j + 1]; q++) M[d.ri[(int) q]][j] -= d.a[(int) q];
        }
        return solve(M, d.y);
    }

    public static void main(String[] a) throws Exception {
        Locale.setDefault(Locale.ROOT);
        String quantity = LabValCopy.opt(a, "--quantity", "h");
        // the cibcom computations do not use the capital matrix K
        Problem p = Problem.readBinary(Paths.get(LabValCopy.opt(a, "--input", "economy.bin")), false);
        double eps = Double.parseDouble(LabValCopy.opt(a, "--eps", "1e-6"));
        int reps = Integer.parseInt(LabValCopy.opt(a, "--reps", "1"));
        derive(p);
        double[] r = null;
        int[] it = new int[2];
        // the all-cores quantities (…-par): --threads, by default every logical core
        Parallel par = quantity.endsWith("-par")
                ? new Parallel(Integer.parseInt(LabValCopy.opt(a, "--threads", Integer.toString(Parallel.defaultThreads())))) : null;
        // warm-up repetitions (JIT), outside the measurements, as in LabValCopy
        int warmup = Integer.parseInt(LabValCopy.opt(a, "--warmup", "0"));
        String mode = "cibcom-" + quantity;
        for (int rep = 1 - warmup; rep <= reps; rep++) {
            long t0 = System.nanoTime();
            switch (quantity) {
                case "h": r = embodiedHours(p, eps, it); break;
                case "x": r = materialBalance(p, eps, it); break;
                case "h-par": r = embodiedHoursPar(p, eps, it, par); break;
                case "x-par": r = materialBalancePar(p, eps, it, par); break;
                case "direct-h": r = directH(p); it[0] = 0; it[1] = 1; break;
                case "direct-x": r = directX(p); it[0] = 0; it[1] = 1; break;
                default: throw new IllegalArgumentException("unknown quantity: " + quantity);
            }
            long t1 = System.nanoTime();
            double s = 0;
            for (double x : r) s += x;
            if (rep < 1) {
                Output.timing(LabValCopy.withThreads(par, "side", "java", "mode", mode, "n", Integer.toString(p.n()),
                        "warmup", Integer.toString(rep + warmup), "loop_ms", String.format("%.3f", (t1 - t0) / 1e6)));
                continue;
            }
            Output.timing(LabValCopy.withThreads(par, "side", "java", "mode", mode, "n", Integer.toString(p.n()),
                    "density", p.isDense() ? "dense" : "sparse", "rep", Integer.toString(rep),
                    "loop_ms", String.format("%.3f", (t1 - t0) / 1e6), "passes", Integer.toString(it[0]),
                    "eps", Double.toString(eps), "sum_val", String.format("%.6f", s)));
        }
        if (par != null) par.close();
        String dump = LabValCopy.opt(a, "--dump", null);
        if (dump != null) Output.dump(Paths.get(dump), r, null);
        if (it[1] != 1) {
            Output.timing("side", "java", "mode", mode, "not_converged", "1");
            System.exit(3);
        }
    }
}
