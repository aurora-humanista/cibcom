package labval;

import java.io.IOException;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.channels.FileChannel;
import java.nio.file.Path;
import java.nio.file.StandardOpenOption;
import planning.CockshottReader;

/** The arrays the LabVal loop uses, zero-based (see README.md, Formats):
 *  R summed rows, C visited columns, matrices in compressed sparse columns (CSC). */
public final class Problem {
    int R, C;
    double profitrate, epsilon, e;
    double[] lab, imp, out, y;
    long[] colptr;
    int[] rowidx;
    double[] F, K;
    /** CSV headers as his reader returns them (only when read from CSV; for --as-original). */
    String[] csvHeaders;
    /** Derived data of the cibcom computation (Cibcom.derive), computed once. */
    Cibcom.Derived cibcomCache;
    private double[][] fDense, kDense, fT, kT;

    int n() { return R + 1; }
    long nnz() { return rowidx.length; }
    boolean isDense() { return nnz() == (long) R * C; }

    /** F as [row][column], R × C, like his iomatrix (computed once). */
    double[][] denseF() { if (fDense == null) fDense = dense(F); return fDense; }
    double[][] denseK() { if (kDense == null) kDense = dense(K); return kDense; }

    /** F transposed, [column][row], C × R: the same matrix read sequentially by his loop. */
    double[][] transposedF() { if (fT == null) fT = transposed(F); return fT; }
    double[][] transposedK() { if (kT == null) kT = transposed(K); return kT; }

    private double[][] transposed(double[] v) {
        double[][] m = new double[C][R];
        for (int j = 0; j < C; j++)
            for (long p = colptr[j]; p < colptr[j + 1]; p++) m[j][rowidx[(int) p]] = v[(int) p];
        return m;
    }

    private double[][] dense(double[] v) {
        double[][] m = new double[R][C];
        for (int j = 0; j < C; j++)
            for (long p = colptr[j]; p < colptr[j + 1]; p++) m[rowidx[(int) p]][j] = v[(int) p];
        return m;
    }

    // --- economy.bin ----------------------------------------------------------------------

    private static final int CHUNK = 1 << 24;

    private static ByteBuffer read(FileChannel ch, long bytes) throws IOException {
        ByteBuffer b = ByteBuffer.allocate((int) bytes).order(ByteOrder.LITTLE_ENDIAN);
        while (b.hasRemaining()) if (ch.read(b) < 0) throw new IOException("economy.bin is truncated");
        b.flip();
        return b;
    }

    private static double[] readDoubles(FileChannel ch, long n) throws IOException {
        double[] v = new double[Math.toIntExact(n)];
        for (int i = 0; i < v.length; i += CHUNK) {
            int m = Math.min(CHUNK, v.length - i);
            read(ch, 8L * m).asDoubleBuffer().get(v, i, m);
        }
        return v;
    }

    private static long[] readLongs(FileChannel ch, long n) throws IOException {
        long[] v = new long[Math.toIntExact(n)];
        for (int i = 0; i < v.length; i += CHUNK) {
            int m = Math.min(CHUNK, v.length - i);
            read(ch, 8L * m).asLongBuffer().get(v, i, m);
        }
        return v;
    }

    private static int[] readInts(FileChannel ch, long n) throws IOException {
        int[] v = new int[Math.toIntExact(n)];
        for (int i = 0; i < v.length; i += CHUNK) {
            int m = Math.min(CHUNK, v.length - i);
            read(ch, 4L * m).asIntBuffer().get(v, i, m);
        }
        return v;
    }

    static Problem readBinary(Path file) throws IOException {
        return readBinary(file, true);
    }

    /** With withK = false the capital matrix K (the last block, 8 bytes per entry) is not read and
     *  K is left empty (for the cibcom computations, which do not use it); the file size is checked
     *  up front, since the end of the file is then never read. */
    static Problem readBinary(Path file, boolean withK) throws IOException {
        try (FileChannel ch = FileChannel.open(file, StandardOpenOption.READ)) {
            ByteBuffer h = read(ch, 4 + 4 + 4 + 4 + 8 + 8 * 3);
            byte[] magic = new byte[4];
            h.get(magic);
            int version = h.getInt();
            if (!new String(magic, "US-ASCII").equals("LVB1") || version != 1)
                throw new IOException(file + " is not an economy.bin (LVB1 v1)");
            Problem p = new Problem();
            p.R = h.getInt();
            p.C = h.getInt();
            long nnz = h.getLong();
            long expected = 4 + 4 + 4 + 4 + 8 + 3 * 8 + 8L * (3L * p.C + p.R) + 8L * (p.C + 1L) + 20L * nnz;
            if (ch.size() != expected)
                throw new IOException(file + " has " + ch.size() + " bytes, expected " + expected);
            p.profitrate = h.getDouble();
            p.epsilon = h.getDouble();
            p.e = h.getDouble();
            p.lab = readDoubles(ch, p.C);
            p.imp = readDoubles(ch, p.C);
            p.out = readDoubles(ch, p.C);
            p.y = readDoubles(ch, p.R);
            p.colptr = readLongs(ch, p.C + 1L);
            p.rowidx = readInts(ch, nnz);
            p.F = readDoubles(ch, nnz);
            p.K = withK ? readDoubles(ch, nnz) : new double[0];
            return p;
        }
    }

    // --- CSV through Cockshott's reader ----------------------------------------------------

    /** Reads the two CSV files with his csvfilereader; the economy is dense (every entry).
     *  e = 2.0 (it is not in the CSV; only the cibcom computation uses it). */
    static Problem fromCsv(Path capital, Path io) {
        CockshottReader l = new CockshottReader(capital.toString(), io.toString());
        Problem p = new Problem();
        p.R = l.lastcostrow - 1;
        p.C = l.exports;
        p.epsilon = 0.1;
        p.e = 2.0;
        p.profitrate = l.iomatrix[l.surplusrow][l.totaldemand] / l.stockdata[l.totcaprow][l.totaldemand];
        p.lab = new double[p.C];
        p.imp = new double[p.C];
        p.out = new double[p.C];
        for (int j = 0; j < p.C; j++) {
            p.lab[j] = l.iomatrix[l.labrow][j + 1];
            p.imp[j] = l.iomatrix[l.imports][j + 1];
            p.out[j] = l.iomatrix[l.finaloutput][j + 1];
        }
        // y (only the cibcom computation uses it) = total demand − intermediate demand, per product;
        // in the synthetic economy this is exactly the sum of the 5 final-demand columns (integers)
        p.y = new double[p.R];
        int tid = l.column("Total Intermediate Demand");
        if (tid >= 0)
            for (int i = 0; i < p.R; i++) p.y[i] = l.iomatrix[i + 1][l.totaldemand] - l.iomatrix[i + 1][tid];
        long nnz = (long) p.R * p.C;
        p.colptr = new long[p.C + 1];
        p.rowidx = new int[Math.toIntExact(nnz)];
        p.F = new double[p.rowidx.length];
        p.K = new double[p.rowidx.length];
        int q = 0;
        for (int j = 0; j < p.C; j++) {
            p.colptr[j] = q;
            for (int i = 0; i < p.R; i++, q++) {
                p.rowidx[q] = i;
                p.F[q] = l.iomatrix[i + 1][j + 1];
                p.K[q] = l.stockdata[i + 1][j + 1];
            }
        }
        p.colptr[p.C] = q;
        p.csvHeaders = l.ioheaders;
        return p;
    }
}
