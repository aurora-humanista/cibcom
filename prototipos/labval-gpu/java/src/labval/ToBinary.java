package labval;

import java.io.BufferedOutputStream;
import java.io.IOException;
import java.io.OutputStream;
import java.nio.ByteBuffer;
import java.nio.ByteOrder;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;

/** Reads the two CSV files through Cockshott's reader (Problem.fromCsv) and writes economy.bin
 *  (LVB1 v1), so the GPU can run on a table that only exists as CSV (e.g. the aligned UK table).
 *  Usage: ToBinary capital.csv input_output.csv economy.bin */
public final class ToBinary {
    static void flush(OutputStream o, ByteBuffer b) throws IOException {
        o.write(b.array(), 0, b.position());
        b.clear();
    }

    public static void main(String[] a) throws IOException {
        Problem p = Problem.fromCsv(Paths.get(a[0]), Paths.get(a[1]));
        try (OutputStream o = new BufferedOutputStream(Files.newOutputStream(Path.of(a[2])), 1 << 22)) {
            ByteBuffer b = ByteBuffer.allocate(1 << 16).order(ByteOrder.LITTLE_ENDIAN);
            b.put(new byte[]{'L', 'V', 'B', '1'}).putInt(1).putInt(p.R).putInt(p.C).putLong(p.nnz());
            b.putDouble(p.profitrate).putDouble(p.epsilon).putDouble(p.e);
            flush(o, b);
            for (double[] v : new double[][]{p.lab, p.imp, p.out, p.y, p.F, p.K}) {
                if (v == p.F) {
                    for (long x : p.colptr) { if (b.remaining() < 8) flush(o, b); b.putLong(x); }
                    for (int x : p.rowidx) { if (b.remaining() < 4) flush(o, b); b.putInt(x); }
                }
                for (double x : v) { if (b.remaining() < 8) flush(o, b); b.putDouble(x); }
            }
            flush(o, b);
        }
        Output.timing("side", "java", "mode", "to-binary", "n", Integer.toString(p.n()), "r", Integer.toString(p.R),
                "c", Integer.toString(p.C), "nnz", Long.toString(p.nnz()));
    }
}
