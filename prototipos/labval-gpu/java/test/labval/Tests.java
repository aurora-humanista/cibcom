package labval;

import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.List;

/** Java-side tests, no framework. Usage: java -Ddata=<dir> -Droot=<project> -cp ... labval.Tests
 *  (scripts/java-tests.sh prepares the data and runs them). Exits with 1 if any test fails. */
public final class Tests {
    static Path data;
    static final List<String> failures = new ArrayList<>();

    static void check(boolean cond, String msg) {
        if (!cond) throw new AssertionError(msg);
    }

    static double maxRelDiff(double[] a, double[] b) {
        check(a.length == b.length, "lengths " + a.length + " x " + b.length);
        double m = 0;
        for (int i = 0; i < a.length; i++) {
            double d = Math.abs(a[i] - b[i]) / Math.max(Math.max(Math.abs(a[i]), Math.abs(b[i])), 1e-300);
            if (d > m) m = d;
        }
        return m;
    }

    static Path dir(String name) { return data.resolve(name); }

    /** The LabVal.main loop transcribed with his 1-based indices, on an iomatrix built from the
     *  Problem: checks the zero-based mapping done in LabValCopy. */
    static void gs_matches_one_based_transcription() throws Exception {
        Problem p = Problem.readBinary(dir("dense-512").resolve("economy.bin"));
        int lastcostrow = p.R + 1, exports = p.C;
        double[][] F = p.denseF(), K = p.denseK();
        double[][] io = new double[lastcostrow][exports + 1], st = new double[lastcostrow][exports + 1];
        for (int i = 0; i < p.R; i++)
            for (int j = 0; j < p.C; j++) { io[i + 1][j + 1] = F[i][j]; st[i + 1][j + 1] = K[i][j]; }
        double[] pricetoval = new double[exports + 1], pricetopp = new double[exports + 1];
        double[] fin = new double[exports + 1], finpp = new double[exports + 1];
        double epsilon = 0.1, profitrate = p.profitrate;
        for (int iter = 1; iter < 12; iter++) {
            double totprice = 0, totval = 0;
            for (int col = 1; col <= exports; col++) {
                double coltotal = p.lab[col - 1] + p.imp[col - 1] * pricetoval[exports];
                double colppt = p.lab[col - 1] + p.imp[col - 1] * pricetopp[exports];
                for (int row = 1; row < lastcostrow; row++) {
                    coltotal += (pricetoval[row] * io[row][col]);
                    colppt += (pricetoval[row] * (io[row][col] + profitrate * st[row][col]));
                }
                pricetoval[col] = coltotal / (p.out[col - 1] + epsilon);
                pricetopp[col] = colppt / (p.out[col - 1] + epsilon);
                fin[col] = coltotal;
                finpp[col] = colppt;
                totval += coltotal;
                totprice += p.out[col - 1];
            }
            if (iter < 11) for (int col = 1; col <= exports; col++) pricetoval[col] *= (totprice / totval);
        }
        Result r = LabValCopy.gs(p, 11, null);
        double[] ref = new double[p.C], refpp = new double[p.C];
        for (int j = 0; j < p.C; j++) { ref[j] = fin[j + 1]; refpp[j] = finpp[j + 1]; }
        check(r.passes == 11, "passes " + r.passes);
        check(maxRelDiff(ref, r.val) == 0.0, "val differs: " + maxRelDiff(ref, r.val));
        check(maxRelDiff(refpp, r.pp) == 0.0, "pp differs: " + maxRelDiff(refpp, r.pp));
    }

    static void binary_equals_csv() throws Exception {
        Path d = dir("dense-512");
        Problem b = Problem.readBinary(d.resolve("economy.bin"));
        Problem c = Problem.fromCsv(d.resolve("capital.csv"), d.resolve("input_output.csv"));
        check(b.R == c.R && b.C == c.C, "dimensions " + b.R + "x" + b.C + " vs " + c.R + "x" + c.C);
        check(b.profitrate == c.profitrate, "profitrate " + b.profitrate + " vs " + c.profitrate);
        check(maxRelDiff(b.lab, c.lab) == 0 && maxRelDiff(b.imp, c.imp) == 0
                && maxRelDiff(b.out, c.out) == 0 && maxRelDiff(b.y, c.y) == 0, "vectors differ");
        double[][] fb = b.denseF(), fc = c.denseF(), kb = b.denseK(), kc = c.denseK();
        for (int i = 0; i < b.R; i++) {
            check(maxRelDiff(fb[i], fc[i]) == 0, "F row " + i);
            check(maxRelDiff(kb[i], kc[i]) == 0, "K row " + i);
        }
    }

    static final class Recorder implements PerPass {
        final List<double[]> val = new ArrayList<>(), pp = new ArrayList<>();
        public void pass(int k, double[] v, double[] p) { val.add(v.clone()); pp.add(p.clone()); }
    }

    static void gsTransposed_equals_gs() throws Exception {
        Problem p = Problem.readBinary(dir("dense-512").resolve("economy.bin"));
        Recorder a = new Recorder(), b = new Recorder();
        LabValCopy.gs(p, 11, a);
        LabValCopy.gsTransposed(p, 11, b);
        check(a.val.size() == 11 && b.val.size() == 11, "11 passes");
        for (int k = 0; k < 11; k++) {
            check(maxRelDiff(a.val.get(k), b.val.get(k)) == 0, "val pass " + (k + 1));
            check(maxRelDiff(a.pp.get(k), b.pp.get(k)) == 0, "pp pass " + (k + 1));
        }
    }

    static void gsSparse_equals_dense_gs() throws Exception {
        for (String name : new String[]{"dense-512", "sparse-2048"}) {
            Problem p = Problem.readBinary(dir(name).resolve("economy.bin"));
            Result a = LabValCopy.gs(p, 11, null), b = LabValCopy.gsSparse(p, 11, null);
            check(maxRelDiff(a.val, b.val) <= 1e-12 && maxRelDiff(a.pp, b.pp) <= 1e-12,
                    name + ": " + maxRelDiff(a.val, b.val) + " / " + maxRelDiff(a.pp, b.pp));
        }
    }

    static void jgs_reaches_the_gs_point() throws Exception {
        Problem p = Problem.readBinary(dir("dense-512").resolve("economy.bin"));
        Result a = LabValCopy.gs(p, 200, null), b = LabValCopy.jgs(p, 50, 0, 0, null);
        check(b.passes == 50, "passes " + b.passes);
        check(maxRelDiff(a.val, b.val) <= 1e-12 && maxRelDiff(a.pp, b.pp) <= 1e-12,
                maxRelDiff(a.val, b.val) + " / " + maxRelDiff(a.pp, b.pp));
        Result c = LabValCopy.jgs(p, 0, 1e-13, 1000, null);
        check(c.converged && c.passes > 11 && c.passes < 1000, "tolerance: " + c.passes);
        check(maxRelDiff(a.val, c.val) <= 1e-12, "tolerance: " + maxRelDiff(a.val, c.val));
    }

    /** Jacobi by columns, written here, as the reference for jacobiRows. */
    static void jacobiRows_equals_simple_jacobi() throws Exception {
        Problem p = Problem.readBinary(dir("dense-512").resolve("economy.bin"));
        int R = p.R, C = p.C;
        double[][] F = p.denseF(), K = p.denseK();
        double[] v = new double[C], vpp = new double[C], ct = new double[C], cpp = new double[C];
        for (int iter = 1; iter <= 11; iter++) {
            double[] src = v.clone(), srcpp = vpp.clone();
            double totprice = 0, totval = 0;
            for (int j = 0; j < C; j++) {
                double a = p.lab[j] + p.imp[j] * src[C - 1], b = p.lab[j] + p.imp[j] * srcpp[C - 1];
                for (int i = 0; i < R; i++) { a += (src[i] * F[i][j]); b += (src[i] * (F[i][j] + p.profitrate * K[i][j])); }
                ct[j] = a; cpp[j] = b;
                v[j] = a / (p.out[j] + p.epsilon); vpp[j] = b / (p.out[j] + p.epsilon);
                totval += a; totprice += p.out[j];
            }
            if (iter < 11) for (int j = 0; j < C; j++) v[j] *= (totprice / totval);
        }
        Result r = LabValCopy.jacobiRows(p, 11, null);
        check(maxRelDiff(ct, r.val) <= 1e-14 && maxRelDiff(cpp, r.pp) <= 1e-14,
                maxRelDiff(ct, r.val) + " / " + maxRelDiff(cpp, r.pp));
    }

    static int runCompare(Path a, Path b, String max) throws Exception {
        Path script = Paths.get(System.getProperty("root", ".")).resolve("scripts").resolve("compare.py");
        Process pr = new ProcessBuilder("python", script.toString(), a.toString(), b.toString(), "--max", max)
                .redirectErrorStream(true).start();
        pr.getInputStream().readAllBytes();
        return pr.waitFor();
    }

    static void compare_max() throws Exception {
        Path a = java.nio.file.Files.createTempFile("cmp", ".txt"), b = java.nio.file.Files.createTempFile("cmp", ".txt");
        Output.dump(a, new double[]{1.0, 2.0, 3.0}, null);
        Output.dump(b, new double[]{1.0, 2.000002, 3.0}, null);
        check(runCompare(a, b, "1e-9") == 1, "--max 1e-9 should fail");
        check(runCompare(a, b, "1e-3") == 0, "--max 1e-3 should pass");
    }

    static void h_iterative_equals_direct() throws Exception {
        for (String name : new String[]{"dense-256", "sparse-256"}) {
            Problem p = Problem.readBinary(dir(name).resolve("economy.bin"));
            int[] it = new int[2];
            double[] h = Cibcom.embodiedHours(p, 1e-12, it), d = Cibcom.directH(p);
            check(it[1] == 1, name + ": did not converge");
            check(h.length == p.R, name + ": length " + h.length);
            check(maxRelDiff(h, d) <= 1e-9, name + ": " + maxRelDiff(h, d));
        }
    }

    static void x_iterative_equals_direct() throws Exception {
        for (String name : new String[]{"dense-256", "sparse-256"}) {
            Problem p = Problem.readBinary(dir(name).resolve("economy.bin"));
            int[] it = new int[2];
            double[] x = Cibcom.materialBalance(p, 1e-12, it), d = Cibcom.directX(p);
            check(it[1] == 1, name + ": did not converge");
            check(maxRelDiff(x, d) <= 1e-9, name + ": " + maxRelDiff(x, d));
        }
    }

    /** With ε = 1e-6 it stops after more than one pass, and the Algoritmos.md criterion holds on the last. */
    static void stops_by_the_rule() throws Exception {
        Problem p = Problem.readBinary(dir("sparse-256").resolve("economy.bin"));
        int[] a = new int[2], b = new int[2], c = new int[2];
        double[] h = Cibcom.embodiedHours(p, 1e-6, a);
        check(a[0] > 1 && a[1] == 1, "H: passes " + a[0]);
        double[] hBefore = Cibcom.embodiedHoursFixed(p, a[0] - 1);
        double m = 0;
        for (int j = 0; j < h.length; j++) m = Math.max(m, Math.abs(h[j] - hBefore[j]) / Math.max(1e-6, hBefore[j]));
        check(m < 1e-6, "H: criterion on the last pass " + m);
        Cibcom.materialBalance(p, 1e-6, b);
        Cibcom.materialBalance(p, 1e-12, c);
        check(b[0] > 1 && b[1] == 1 && c[0] > b[0], "x: passes " + b[0] + " and " + c[0]);
    }

    /** compare.py must not accept outputs with NaN or Inf (NaN > x is false and would pass with max=0). */
    static void compare_rejects_non_finite() throws Exception {
        Path a = java.nio.file.Files.createTempFile("cmp", ".txt");
        Output.dump(a, new double[]{1.0, 2.0, 3.0}, null);
        for (double bad : new double[]{Double.NaN, Double.POSITIVE_INFINITY}) {
            Path b = java.nio.file.Files.createTempFile("cmp", ".txt");
            Output.dump(b, new double[]{1.0, bad, 3.0}, null);
            check(runCompare(a, b, "1e-3") == 1, "compare.py accepted " + bad);
            check(runCompare(b, a, "1e-3") == 1, "compare.py accepted " + bad + " (on the other side)");
        }
    }

    /** The equation check accepts a converged H and x and rejects them with one entry off by 1e-6,
     *  and treats NaN as a failure. */
    static void residual_accepts_solutions_and_rejects_perturbed() throws Exception {
        for (String name : new String[]{"dense-256", "sparse-256"}) {
            Problem p = Problem.readBinary(dir(name).resolve("economy.bin"));
            int[] it = new int[2];
            double[] h = Cibcom.embodiedHours(p, 1e-12, it), x = Cibcom.materialBalance(p, 1e-12, it);
            double rh = Residual.maxRelH(p, h), rx = Residual.maxRelX(p, x);
            check(rh <= 1e-12, name + ": H residual " + rh);
            check(rx <= 1e-12, name + ": x residual " + rx);
            int k = p.R / 2;
            double[] h2 = h.clone(), x2 = x.clone();
            h2[k] *= 1 + 1e-6;
            x2[k] *= 1 + 1e-6;
            check(Residual.maxRelH(p, h2) > 1e-7, name + ": perturbed H accepted " + Residual.maxRelH(p, h2));
            check(Residual.maxRelX(p, x2) > 1e-7, name + ": perturbed x accepted " + Residual.maxRelX(p, x2));
            h2[k] = Double.NaN;
            check(!(Residual.maxRelH(p, h2) <= 1), name + ": NaN in H accepted");
        }
    }

    /** Block Gauss–Seidel on every core = his loop, pass by pass (E5 limit), whatever the thread count. */
    static void gsBlocksPar_matches_gs_on_every_pass() throws Exception {
        Problem p = Problem.readBinary(dir("dense-512").resolve("economy.bin"));
        Recorder a = new Recorder();
        LabValCopy.gs(p, 11, a);
        for (int t : new int[]{1, 3, 24}) {
            try (Parallel par = new Parallel(t)) {
                Recorder b = new Recorder();
                Result r = LabValCopy.gsBlocksPar(p, 11, par, b);
                check(r.passes == 11 && b.val.size() == 11, "t=" + t + ": passes " + r.passes);
                for (int k = 0; k < 11; k++) {
                    check(maxRelDiff(a.val.get(k), b.val.get(k)) <= 1e-11, "t=" + t + " val pass " + (k + 1) + ": " + maxRelDiff(a.val.get(k), b.val.get(k)));
                    check(maxRelDiff(a.pp.get(k), b.pp.get(k)) <= 1e-11, "t=" + t + " pp pass " + (k + 1) + ": " + maxRelDiff(a.pp.get(k), b.pp.get(k)));
                }
            }
        }
    }

    /** jgs on every core reaches the same point as jgs on one core; the thread count changes nothing. */
    static void jgsPar_matches_jgs() throws Exception {
        for (String name : new String[]{"dense-512", "sparse-2048"}) {
            Problem p = Problem.readBinary(dir(name).resolve("economy.bin"));
            Result a = LabValCopy.jgs(p, 0, 1e-13, 1000, null);
            Result first = null;
            for (int t : new int[]{1, 3, 24}) {
                try (Parallel par = new Parallel(t)) {
                    Result b = LabValCopy.jgsPar(p, 0, 1e-13, 1000, par, null);
                    check(b.converged && Math.abs(b.passes - a.passes) <= 1, name + " t=" + t + ": passes " + b.passes + " vs " + a.passes);
                    check(maxRelDiff(a.val, b.val) <= 1e-12 && maxRelDiff(a.pp, b.pp) <= 1e-12,
                            name + " t=" + t + ": " + maxRelDiff(a.val, b.val) + " / " + maxRelDiff(a.pp, b.pp));
                    if (first == null) first = b;
                    else check(maxRelDiff(first.val, b.val) == 0 && first.passes == b.passes, name + ": depends on the thread count (t=" + t + ")");
                }
            }
        }
    }

    /** cibcom on every core: H is the serial Jacobi bit for bit; x (Jacobi) reaches the serial
     *  Gauss–Seidel answer; neither depends on the thread count. */
    static void cibcomPar_matches_serial() throws Exception {
        for (String name : new String[]{"dense-256", "sparse-256"}) {
            Problem p = Problem.readBinary(dir(name).resolve("economy.bin"));
            int[] ia = new int[2], ib = new int[2];
            double[] h = Cibcom.embodiedHours(p, 1e-12, ia), x = Cibcom.materialBalance(p, 1e-12, ib);
            double[] x1 = null;
            for (int t : new int[]{1, 3, 24}) {
                try (Parallel par = new Parallel(t)) {
                    int[] ja = new int[2], jb = new int[2];
                    double[] hp = Cibcom.embodiedHoursPar(p, 1e-12, ja, par), xp = Cibcom.materialBalancePar(p, 1e-12, jb, par);
                    check(ja[1] == 1 && ja[0] == ia[0] && maxRelDiff(h, hp) == 0, name + " t=" + t + ": H differs (" + maxRelDiff(h, hp) + ")");
                    check(jb[1] == 1 && maxRelDiff(x, xp) <= 1e-9, name + " t=" + t + ": x " + maxRelDiff(x, xp));
                    if (x1 == null) x1 = xp;
                    else check(maxRelDiff(x1, xp) == 0, name + ": x depends on the thread count (t=" + t + ")");
                }
            }
        }
    }

    interface Test { void run() throws Exception; }

    static void run(String name, Test t) {
        try {
            t.run();
            System.out.println("ok     " + name);
        } catch (Throwable e) {
            failures.add(name);
            System.out.println("FAILED " + name + ": " + e);
        }
    }

    public static void main(String[] args) {
        data = Paths.get(System.getProperty("data", "data"));
        run("gs_matches_one_based_transcription", Tests::gs_matches_one_based_transcription);
        run("binary_equals_csv", Tests::binary_equals_csv);
        run("gsTransposed_equals_gs", Tests::gsTransposed_equals_gs);
        run("gsSparse_equals_dense_gs", Tests::gsSparse_equals_dense_gs);
        run("jgs_reaches_the_gs_point", Tests::jgs_reaches_the_gs_point);
        run("jacobiRows_equals_simple_jacobi", Tests::jacobiRows_equals_simple_jacobi);
        run("compare_max", Tests::compare_max);
        run("h_iterative_equals_direct", Tests::h_iterative_equals_direct);
        run("x_iterative_equals_direct", Tests::x_iterative_equals_direct);
        run("stops_by_the_rule", Tests::stops_by_the_rule);
        run("compare_rejects_non_finite", Tests::compare_rejects_non_finite);
        run("residual_accepts_solutions_and_rejects_perturbed", Tests::residual_accepts_solutions_and_rejects_perturbed);
        run("gsBlocksPar_matches_gs_on_every_pass", Tests::gsBlocksPar_matches_gs_on_every_pass);
        run("jgsPar_matches_jgs", Tests::jgsPar_matches_jgs);
        run("cibcomPar_matches_serial", Tests::cibcomPar_matches_serial);
        System.out.println(failures.isEmpty() ? "OK" : "FAILURES: " + failures);
        System.exit(failures.isEmpty() ? 0 : 1);
    }
}
