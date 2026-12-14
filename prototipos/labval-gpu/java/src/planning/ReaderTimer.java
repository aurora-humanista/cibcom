package planning;

/** OUR code: times only the reading of the two CSV files by Cockshott's csvfilereader (the same
 *  reading LabVal.main does), to separate reading from the loop in the time of the original.
 *  Usage: ReaderTimer capital.csv input_output.csv  →  stderr "side=original mode=read n=… read_ms=…" */
public final class ReaderTimer {
    public static void main(String[] a) {
        long t0 = System.nanoTime();
        CockshottReader l = new CockshottReader(a[0], a[1]);
        long t1 = System.nanoTime();
        System.err.println("side=original mode=read n=" + l.lastcostrow
                + " read_ms=" + String.format(java.util.Locale.ROOT, "%.1f", (t1 - t0) / 1e6));
    }
}
