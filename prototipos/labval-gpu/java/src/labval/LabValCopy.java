package labval;

import java.nio.file.Paths;
import java.util.Locale;

/** The LabVal.java loop (Cockshott, wc22m/ukgreen @ ec22404) retyped zero-based, and variants.
 *  Usage: LabValCopy --mode M (--input economy.bin | --csv capital.csv input_output.csv)
 *         [--passes 11] [--reps 1] [--warmup 0] [--tol X] [--max-passes 1000] [--dump F]
 *         [--dump-passes DIR] [--as-original]
 *  Modes: gs, gs-transposed, gs-sparse, jgs, jacobi-rows; on every core (--threads, default all
 *  logical cores): gs-blocks-par (his same steps, by blocks), jgs-par. */
public final class LabValCopy {

    /** His loop: in-place Gauss–Seidel, totprice/totval normalization on every pass but the last,
     *  same summation order (row 0..R-1 inside each column 0..C-1). */
    static Result gs(Problem p, int passes, PerPass g) {
        final int R = p.R, C = p.C, exports = C - 1;
        final double[][] F = p.denseF(), K = p.denseK();
        final double epsilon = p.epsilon, profitrate = p.profitrate;
        double[] pricetoval = new double[C], pricetopp = new double[C];
        double[] fin = new double[C], finpp = new double[C];
        for (int iter = 1; iter <= passes; iter++) {
            double totprice = 0, totval = 0;
            for (int col = 0; col < C; col++) {
                double coltotal = p.lab[col] + p.imp[col] * pricetoval[exports];
                double colppt = p.lab[col] + p.imp[col] * pricetopp[exports];
                for (int row = 0; row < R; row++) {
                    coltotal += (pricetoval[row] * F[row][col]);
                    colppt += (pricetoval[row] * (F[row][col] + profitrate * K[row][col]));
                }
                pricetoval[col] = coltotal / (p.out[col] + epsilon);
                pricetopp[col] = colppt / (p.out[col] + epsilon);
                fin[col] = coltotal;
                finpp[col] = colppt;
                totval += coltotal;
                totprice += p.out[col];
            }
            if (g != null) g.pass(iter, fin, finpp);
            if (iter < passes)
                for (int col = 0; col < C; col++) pricetoval[col] *= (totprice / totval);
        }
        return new Result(fin, finpp, passes);
    }

    /** The same loop, same summation order and same passes, reading the transposed matrix (each
     *  column contiguous in memory): the well-written CPU reference for his computation. */
    static Result gsTransposed(Problem p, int passes, PerPass g) {
        final int R = p.R, C = p.C, exports = C - 1;
        final double[][] FT = p.transposedF(), KT = p.transposedK();
        final double epsilon = p.epsilon, profitrate = p.profitrate;
        double[] pricetoval = new double[C], pricetopp = new double[C];
        double[] fin = new double[C], finpp = new double[C];
        for (int iter = 1; iter <= passes; iter++) {
            double totprice = 0, totval = 0;
            for (int col = 0; col < C; col++) {
                final double[] f = FT[col], k = KT[col];
                double coltotal = p.lab[col] + p.imp[col] * pricetoval[exports];
                double colppt = p.lab[col] + p.imp[col] * pricetopp[exports];
                for (int row = 0; row < R; row++) {
                    coltotal += (pricetoval[row] * f[row]);
                    colppt += (pricetoval[row] * (f[row] + profitrate * k[row]));
                }
                pricetoval[col] = coltotal / (p.out[col] + epsilon);
                pricetopp[col] = colppt / (p.out[col] + epsilon);
                fin[col] = coltotal;
                finpp[col] = colppt;
                totval += coltotal;
                totprice += p.out[col];
            }
            if (g != null) g.pass(iter, fin, finpp);
            if (iter < passes)
                for (int col = 0; col < C; col++) pricetoval[col] *= (totprice / totval);
        }
        return new Result(fin, finpp, passes);
    }

    /** His loop visiting only the non-zeros of each column (CSC), in the same order. */
    static Result gsSparse(Problem p, int passes, PerPass g) {
        final int C = p.C, exports = C - 1;
        final long[] cp = p.colptr;
        final int[] ri = p.rowidx;
        final double[] F = p.F, K = p.K;
        final double epsilon = p.epsilon, profitrate = p.profitrate;
        double[] pricetoval = new double[C], pricetopp = new double[C];
        double[] fin = new double[C], finpp = new double[C];
        for (int iter = 1; iter <= passes; iter++) {
            double totprice = 0, totval = 0;
            for (int col = 0; col < C; col++) {
                double coltotal = p.lab[col] + p.imp[col] * pricetoval[exports];
                double colppt = p.lab[col] + p.imp[col] * pricetopp[exports];
                for (int q = (int) cp[col], end = (int) cp[col + 1]; q < end; q++) {
                    double v = pricetoval[ri[q]];
                    coltotal += (v * F[q]);
                    colppt += (v * (F[q] + profitrate * K[q]));
                }
                pricetoval[col] = coltotal / (p.out[col] + epsilon);
                pricetopp[col] = colppt / (p.out[col] + epsilon);
                fin[col] = coltotal;
                finpp[col] = colppt;
                totval += coltotal;
                totprice += p.out[col];
            }
            if (g != null) g.pass(iter, fin, finpp);
            if (iter < passes)
                for (int col = 0; col < C; col++) pricetoval[col] *= (totprice / totval);
        }
        return new Result(fin, finpp, passes);
    }

    /** Parallel pass that converges to the point of his loop: Jacobi where, on the rows his sweep
     *  has already updated (row < col), the value enters without the scale, that is, divided by the
     *  totprice/totval scale applied on the previous pass. With tol > 0 it stops when
     *  max_j |val_j - val_j^prev| / |val_j| < tol (or at maxPasses); otherwise it does `passes`. */
    static Result jgs(Problem p, int passes, double tol, int maxPasses, PerPass g) {
        final int C = p.C, exports = C - 1;
        final long[] cp = p.colptr;
        final int[] ri = p.rowidx;
        final double[] F = p.F, K = p.K;
        final double epsilon = p.epsilon, profitrate = p.profitrate;
        final boolean byTol = tol > 0;
        final int limit = byTol ? maxPasses : passes;
        double[] v = new double[C], vpp = new double[C], vs = new double[C];
        double[] fin = new double[C], finpp = new double[C], prev = new double[C];
        double sPrev = 1.0;
        int iter = 0;
        boolean converged = !byTol;
        while (iter < limit) {
            iter++;
            for (int i = 0; i < C; i++) vs[i] = v[i] / sPrev;
            double totprice = 0, totval = 0;
            for (int col = 0; col < C; col++) {
                double coltotal = p.lab[col] + p.imp[col] * v[exports];
                double colppt = p.lab[col] + p.imp[col] * vpp[exports];
                for (int q = (int) cp[col], end = (int) cp[col + 1]; q < end; q++) {
                    int row = ri[q];
                    double x = row < col ? vs[row] : v[row];
                    coltotal += (x * F[q]);
                    colppt += (x * (F[q] + profitrate * K[q]));
                }
                fin[col] = coltotal;
                finpp[col] = colppt;
                totval += coltotal;
                totprice += p.out[col];
            }
            if (g != null) g.pass(iter, fin, finpp);
            if (byTol) {
                double m = 0;
                for (int j = 0; j < C; j++) m = Math.max(m, Math.abs(fin[j] - prev[j]) / Math.abs(fin[j]));
                System.arraycopy(fin, 0, prev, 0, C);
                if (iter > 1 && m < tol) { converged = true; break; }
            } else if (iter == passes) {
                break;
            }
            double s = totprice / totval;
            for (int col = 0; col < C; col++) {
                v[col] = fin[col] / (p.out[col] + epsilon) * s;
                vpp[col] = finpp[col] / (p.out[col] + epsilon);
            }
            sPrev = s;
        }
        Result r = new Result(fin, finpp, iter);
        r.converged = converged;
        return r;
    }

    /** Columns per block in gsBlocksPar: summed in parallel, then finished one after the other. */
    static final int B_CPU = 256;

    /** His same steps on every core, by blocks of columns, reading the matrix once per pass. w holds
     *  pricetoval as his loop sees it: the new value for the rows already done in this pass, the
     *  previous pass's for the others. For each block of columns [a, b), in order: every column's
     *  lab_j + imp_j·v[exports] + Σ_i w_i F_ij is computed in parallel (rows in his order, reading
     *  the transposed matrix; the block's own rows still hold their previous value), then the block's
     *  columns are finished one after the other, adding δ_i F_ij for the block's earlier rows
     *  (δ_i = new − previous value) and setting w_j = acc_j / (out_j + ε). The same sequence of values
     *  as his loop, with the terms summed in another order (~1e-14). (Like dense-gs-blocks on the GPU,
     *  but left-looking: the GPU's right-looking order sums the whole matrix and then corrects the later
     *  columns, which reads it 1.5 times per pass; the CPU is limited by memory, so it reads it once.) */
    static Result gsBlocksPar(Problem p, int passes, Parallel par, PerPass g) {
        final int R = p.R, C = p.C, exports = C - 1;
        final double[][] FT = p.transposedF(), KT = p.transposedK();
        final double epsilon = p.epsilon, profitrate = p.profitrate;
        double totprice = 0;
        for (int col = 0; col < C; col++) totprice += p.out[col];
        final double[] v = new double[C], vpp = new double[C], w = new double[C];
        final double[] acc = new double[C], accpp = new double[C], delta = new double[Math.max(R, 1)];
        for (int iter = 1; iter <= passes; iter++) {
            System.arraycopy(v, 0, w, 0, C);
            final double ve = v[exports], vppe = vpp[exports];
            for (int a0 = 0; a0 < C; a0 += B_CPU) {
                final int a = a0, b = Math.min(a0 + B_CPU, C);
                int[] cuts = Parallel.even(b - a, par.threads);
                for (int q = 0; q < cuts.length; q++) cuts[q] += a;
                par.run(cuts, (part, j0, j1) -> {
                    for (int j = j0; j < j1; j++) {
                        final double[] f = FT[j], k = KT[j];
                        double x = p.lab[j] + p.imp[j] * ve, y = p.lab[j] + p.imp[j] * vppe;
                        for (int i = 0; i < R; i++) {
                            x += (w[i] * f[i]);
                            y += (w[i] * (f[i] + profitrate * k[i]));
                        }
                        acc[j] = x;
                        accpp[j] = y;
                    }
                });
                final int rb = Math.min(b, R);
                for (int j = a; j < b; j++) {
                    final double[] f = FT[j], k = KT[j];
                    double x = acc[j], y = accpp[j];
                    for (int i = a, end = Math.min(j, rb); i < end; i++) {
                        final double d = delta[i];
                        x += d * f[i];
                        y += d * (f[i] + profitrate * k[i]);
                    }
                    acc[j] = x;
                    accpp[j] = y;
                    if (j < R) {
                        final double fresh = x / (p.out[j] + epsilon);
                        delta[j] = fresh - w[j];
                        w[j] = fresh;
                    }
                }
            }
            double totval = 0;
            for (int col = 0; col < C; col++) totval += acc[col];
            if (g != null) g.pass(iter, acc, accpp);
            final double scale = totprice / totval;
            for (int col = 0; col < C; col++) {
                final double d = p.out[col] + epsilon;
                v[col] = iter < passes ? acc[col] / d * scale : acc[col] / d;
                vpp[col] = accpp[col] / d;
            }
        }
        return new Result(acc.clone(), accpp.clone(), passes);
    }

    /** Columns per partial sum of totval in jgsPar: fixed, so the result does not depend on the
     *  thread count (it may differ from jgs's single running sum in the last bits). */
    static final int SUM_CHUNK = 1 << 16;

    /** jgs on every core: the columns of a pass split by number of entries (each column summed as
     *  in jgs), totval as partial sums of SUM_CHUNK columns added in order. */
    static Result jgsPar(Problem p, int passes, double tol, int maxPasses, Parallel par, PerPass g) {
        final int C = p.C, exports = C - 1;
        final long[] cp = p.colptr;
        final int[] ri = p.rowidx;
        final double[] F = p.F, K = p.K;
        final double epsilon = p.epsilon, profitrate = p.profitrate;
        final boolean byTol = tol > 0;
        final int limit = byTol ? maxPasses : passes;
        final double[] v = new double[C], vpp = new double[C], vs = new double[C];
        final double[] fin = new double[C], finpp = new double[C], prev = new double[C];
        final int[] cols = Parallel.balanced(cp, C, par.threads), even = Parallel.even(C, par.threads);
        final int nchunks = (C + SUM_CHUNK - 1) / SUM_CHUNK;
        final int[] chunkCuts = Parallel.even(nchunks, par.threads);
        final double[] partial = new double[nchunks], maxs = new double[cols.length - 1];
        double totprice = 0;
        for (int col = 0; col < C; col++) totprice += p.out[col];
        double sPrev = 1.0;
        int iter = 0;
        boolean converged = !byTol;
        while (iter < limit) {
            iter++;
            final double sp = sPrev, ve = v[exports], vppe = vpp[exports];
            par.run(even, (part, a, b) -> {
                for (int i = a; i < b; i++) vs[i] = v[i] / sp;
            });
            java.util.Arrays.fill(maxs, 0);
            par.run(cols, (part, j0, j1) -> {
                double m = 0;
                for (int col = j0; col < j1; col++) {
                    double coltotal = p.lab[col] + p.imp[col] * ve;
                    double colppt = p.lab[col] + p.imp[col] * vppe;
                    for (int q = (int) cp[col], end = (int) cp[col + 1]; q < end; q++) {
                        int row = ri[q];
                        double x = row < col ? vs[row] : v[row];
                        coltotal += (x * F[q]);
                        colppt += (x * (F[q] + profitrate * K[q]));
                    }
                    fin[col] = coltotal;
                    finpp[col] = colppt;
                    if (byTol) {
                        m = Math.max(m, Math.abs(coltotal - prev[col]) / Math.abs(coltotal));
                        prev[col] = coltotal;
                    }
                }
                maxs[part] = m;
            });
            par.run(chunkCuts, (part, c0, c1) -> {
                for (int c = c0; c < c1; c++) {
                    double sum = 0;
                    for (int j = c * SUM_CHUNK, end = Math.min(C, j + SUM_CHUNK); j < end; j++) sum += fin[j];
                    partial[c] = sum;
                }
            });
            double totval = 0;
            for (double x : partial) totval += x;
            if (g != null) g.pass(iter, fin, finpp);
            if (byTol) {
                double m = 0;
                for (double x : maxs) m = Math.max(m, x);
                if (iter > 1 && m < tol) { converged = true; break; }
            } else if (iter == passes) {
                break;
            }
            final double s = totprice / totval;
            par.run(even, (part, a, b) -> {
                for (int col = a; col < b; col++) {
                    v[col] = fin[col] / (p.out[col] + epsilon) * s;
                    vpp[col] = finpp[col] / (p.out[col] + epsilon);
                }
            });
            sPrev = s;
        }
        Result r = new Result(fin, finpp, iter);
        r.converged = converged;
        return r;
    }

    /** Jacobi walking the matrix by rows (1 core). A different answer from his: it is only the
     *  extra, labelled line of the report. */
    static Result jacobiRows(Problem p, int passes, PerPass g) {
        final int R = p.R, C = p.C, exports = C - 1;
        final double[][] F = p.denseF(), K = p.denseK();
        final double epsilon = p.epsilon, profitrate = p.profitrate;
        double[] v = new double[C], vpp = new double[C], ct = new double[C], cpp = new double[C];
        for (int iter = 1; iter <= passes; iter++) {
            double[] src = v.clone(), srcpp = vpp.clone();
            for (int col = 0; col < C; col++) {
                ct[col] = p.lab[col] + p.imp[col] * src[exports];
                cpp[col] = p.lab[col] + p.imp[col] * srcpp[exports];
            }
            for (int row = 0; row < R; row++) {
                final double vr = src[row];
                final double[] fr = F[row], kr = K[row];
                for (int col = 0; col < C; col++) {
                    ct[col] += (vr * fr[col]);
                    cpp[col] += (vr * (fr[col] + profitrate * kr[col]));
                }
            }
            double totprice = 0, totval = 0;
            for (int col = 0; col < C; col++) {
                v[col] = ct[col] / (p.out[col] + epsilon);
                vpp[col] = cpp[col] / (p.out[col] + epsilon);
                totval += ct[col];
                totprice += p.out[col];
            }
            if (g != null) g.pass(iter, ct, cpp);
            if (iter < passes)
                for (int col = 0; col < C; col++) v[col] *= (totprice / totval);
        }
        return new Result(ct.clone(), cpp.clone(), passes);
    }

    // --- command line ----------------------------------------------------------------------

    static String opt(String[] a, String name, String fallback) {
        for (int i = 0; i + 1 < a.length; i++) if (a[i].equals(name)) return a[i + 1];
        return fallback;
    }

    static boolean has(String[] a, String name) {
        for (String s : a) if (s.equals(name)) return true;
        return false;
    }

    static Result run(String mode, Problem p, int passes, double tol, int maxPasses, Parallel par, PerPass g) {
        switch (mode) {
            case "gs": return gs(p, passes, g);
            case "gs-transposed": return gsTransposed(p, passes, g);
            case "gs-sparse": return gsSparse(p, passes, g);
            case "jgs": return jgs(p, passes, tol, maxPasses, g);
            case "jacobi-rows": return jacobiRows(p, passes, g);
            case "gs-blocks-par": return gsBlocksPar(p, passes, par, g);
            case "jgs-par": return jgsPar(p, passes, tol, maxPasses, par, g);
            default: throw new IllegalArgumentException("unknown mode: " + mode);
        }
    }

    /** Builds, outside the timer, what each mode reads. */
    static void prepare(String mode, Problem p) {
        switch (mode) {
            case "gs": case "jacobi-rows": p.denseF(); p.denseK(); break;
            case "gs-transposed": case "gs-blocks-par": p.transposedF(); p.transposedK(); break;
            default: break;
        }
    }

    /** The timing keys of a mode: "threads=<t>" for the all-cores modes. */
    static String[] withThreads(Parallel par, String... keyValue) {
        if (par == null) return keyValue;
        String[] out = java.util.Arrays.copyOf(keyValue, keyValue.length + 2);
        out[keyValue.length] = "threads";
        out[keyValue.length + 1] = Integer.toString(par.threads);
        return out;
    }

    /** Prints exactly what LabVal.main prints (his printResult, same labels). */
    static void printAsOriginal(Problem p, Result r) {
        printResult(p.csvHeaders, "labour value of final output including imputed labour cost of imports", r.val);
        System.out.println("\"profit rate\"," + p.profitrate);
        printResult(p.csvHeaders, "production price of final output including imputed pp of imports", r.pp);
    }

    /** LabVal.java's printResult, with datavec[j] (1..exports) = v[j-1]. */
    static void printResult(String[] ioheaders, String iorowname, double[] v) {
        String q = "\"", comma = ",";
        StringBuilder s = new StringBuilder();
        for (int i = 0; i < ioheaders.length - 1; i++)
            s.append(q).append(ioheaders[i]).append(q).append(i < (ioheaders.length - 1) ? comma : "");
        System.out.println(s);
        s.setLength(0);
        s.append(q).append(iorowname).append(q).append(comma);
        int len = v.length + 1;
        for (int j = 1; j < len; j++) s.append((int) v[j - 1]).append(j < (len - 1) ? comma : "");
        System.out.println(s);
    }

    public static void main(String[] a) throws Exception {
        Locale.setDefault(Locale.ROOT);
        String mode = opt(a, "--mode", "gs");
        Problem p;
        int ic = -1;
        for (int i = 0; i < a.length; i++) if (a[i].equals("--csv")) ic = i;
        if (ic >= 0) p = Problem.fromCsv(Paths.get(a[ic + 1]), Paths.get(a[ic + 2]));
        else p = Problem.readBinary(Paths.get(opt(a, "--input", "economy.bin")));
        int passes = Integer.parseInt(opt(a, "--passes", "11"));
        int reps = Integer.parseInt(opt(a, "--reps", "1"));
        String dumpPasses = opt(a, "--dump-passes", null);
        double tol = Double.parseDouble(opt(a, "--tol", "0"));
        int maxPasses = Integer.parseInt(opt(a, "--max-passes", "1000"));
        prepare(mode, p);
        // the all-cores modes (…-par): --threads, by default every logical core
        Parallel par = mode.endsWith("-par")
                ? new Parallel(Integer.parseInt(opt(a, "--threads", Integer.toString(Parallel.defaultThreads())))) : null;
        // warm-up repetitions (JIT), outside the measurements: the GPU also drops its 1st (median of 5)
        int warmup = Integer.parseInt(opt(a, "--warmup", "0"));
        for (int k = 1; k <= warmup; k++) {
            long t0 = System.nanoTime();
            run(mode, p, passes, tol, maxPasses, par, null);
            Output.timing(withThreads(par, "side", "java", "mode", mode, "n", Integer.toString(p.n()), "warmup", Integer.toString(k),
                    "loop_ms", String.format("%.3f", (System.nanoTime() - t0) / 1e6)));
        }
        Result r = null;
        for (int rep = 1; rep <= reps; rep++) {
            PerPass g = (dumpPasses != null && rep == 1) ? Output.dumpPerPass(Paths.get(dumpPasses)) : null;
            long t0 = System.nanoTime();
            r = run(mode, p, passes, tol, maxPasses, par, g);
            long t1 = System.nanoTime();
            double s = 0;
            for (double x : r.val) s += x;
            Output.timing(withThreads(par, "side", "java", "mode", mode, "n", Integer.toString(p.n()),
                    "density", p.isDense() ? "dense" : "sparse", "rep", Integer.toString(rep),
                    "loop_ms", String.format("%.3f", (t1 - t0) / 1e6), "passes", Integer.toString(r.passes),
                    "sum_val", String.format("%.6f", s)));
        }
        if (par != null) par.close();
        String dump = opt(a, "--dump", null);
        if (!r.converged) {
            Output.timing("side", "java", "mode", mode, "not_converged", "1", "passes", Integer.toString(r.passes));
            if (dump != null) Output.dump(Paths.get(dump), r.val, r.pp);
            System.exit(3);
        }
        if (dump != null) Output.dump(Paths.get(dump), r.val, r.pp);
        if (has(a, "--as-original")) {
            if (p.csvHeaders == null) throw new IllegalArgumentException("--as-original needs --csv");
            printAsOriginal(p, r);
        }
    }
}
