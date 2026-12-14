package labval;

import java.io.BufferedReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.Locale;

/** Checks a solution against the equation it must satisfy, in one pass over the matrix, without
 *  iterating and independently of Cibcom (a_ij = F_ij / out_j and l_j = lab_j / out_j +
 *  imp_j / out_j / e are computed here from the definitions in Algoritmos.md):
 *    H (§2): max_j |l_j + Σ_i H_i a_ij − H_j| / |H_j|
 *    x (§1): max_i |y_i + Σ_j a_ij x_j − x_i| / max(1, |x_i|)
 *  For an iterate that stopped with tolerance ε the residual is about ε times the last change,
 *  so a converged solution gives ≤ ε. Any NaN or Inf gives +Inf.
 *  Usage: Residual --quantity h|x --input economy.bin --values dump.txt --max L
 *  Prints "side=java mode=residual-h n=… max_rel_residual=…" on stderr; exits with 1 above L. */
public final class Residual {

    static double maxRelH(Problem p, double[] H) {
        final int R = p.R;
        if (H.length != R) throw new IllegalArgumentException("H has " + H.length + " values, expected " + R);
        double m = 0;
        for (int j = 0; j < R; j++) {
            final double out = p.out[j];
            double s = p.lab[j] / out + p.imp[j] / out / p.e;
            for (int q = (int) p.colptr[j], end = (int) p.colptr[j + 1]; q < end; q++)
                s += H[p.rowidx[q]] * (p.F[q] / out);
            double r = Math.abs(s - H[j]) / Math.abs(H[j]);
            if (!(r < Double.POSITIVE_INFINITY)) return Double.POSITIVE_INFINITY;
            m = Math.max(m, r);
        }
        return m;
    }

    static double maxRelX(Problem p, double[] x) {
        final int R = p.R;
        if (x.length != R) throw new IllegalArgumentException("x has " + x.length + " values, expected " + R);
        double[] ax = new double[R];
        for (int j = 0; j < R; j++) {
            final double out = p.out[j], xj = x[j];
            for (int q = (int) p.colptr[j], end = (int) p.colptr[j + 1]; q < end; q++)
                ax[p.rowidx[q]] += (p.F[q] / out) * xj;
        }
        double m = 0;
        for (int i = 0; i < R; i++) {
            double r = Math.abs(p.y[i] + ax[i] - x[i]) / Math.max(1.0, Math.abs(x[i]));
            if (!(r < Double.POSITIVE_INFINITY)) return Double.POSITIVE_INFINITY;
            m = Math.max(m, r);
        }
        return m;
    }

    /** A dump (one number per line; empty lines ignored). */
    static double[] readValues(Path f, int expected) throws Exception {
        double[] v = new double[expected];
        int k = 0;
        try (BufferedReader r = Files.newBufferedReader(f, StandardCharsets.UTF_8)) {
            for (String line; (line = r.readLine()) != null; ) {
                line = line.strip();
                if (line.isEmpty()) continue;
                if (k == expected) throw new IllegalArgumentException(f + " has more than " + expected + " values");
                v[k++] = Double.parseDouble(line);
            }
        }
        if (k != expected) throw new IllegalArgumentException(f + " has " + k + " values, expected " + expected);
        return v;
    }

    public static void main(String[] a) throws Exception {
        Locale.setDefault(Locale.ROOT);
        String quantity = LabValCopy.opt(a, "--quantity", "h");
        Problem p = Problem.readBinary(Paths.get(LabValCopy.opt(a, "--input", "economy.bin")));
        double max = Double.parseDouble(LabValCopy.opt(a, "--max", "1e-9"));
        double[] v = readValues(Paths.get(LabValCopy.opt(a, "--values", "values.txt")), p.R);
        long t0 = System.nanoTime();
        double m;
        switch (quantity) {
            case "h": m = maxRelH(p, v); break;
            case "x": m = maxRelX(p, v); break;
            default: throw new IllegalArgumentException("unknown quantity: " + quantity);
        }
        Output.timing("side", "java", "mode", "residual-" + quantity, "n", Integer.toString(p.n()),
                "max_rel_residual", String.format("%.3e", m), "limit", Double.toString(max),
                "check_ms", String.format("%.1f", (System.nanoTime() - t0) / 1e6));
        System.exit(m <= max ? 0 : 1);
    }
}
