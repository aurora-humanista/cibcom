package labval;

import java.util.ArrayList;
import java.util.List;
import java.util.concurrent.ExecutionException;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.Future;

/** A fixed pool of worker threads for the all-cores CPU modes, and the contiguous ranges they work on.
 *  Every range is computed by one thread with the same arithmetic as the single-core code, so a
 *  result only depends on how ranges are combined, never on which thread ran them. */
final class Parallel implements AutoCloseable {
    final int threads;
    private final ExecutorService pool;

    Parallel(int threads) {
        this.threads = Math.max(1, threads);
        this.pool = Executors.newFixedThreadPool(this.threads, r -> {
            Thread t = new Thread(r, "labval-worker");
            t.setDaemon(true);
            return t;
        });
    }

    /** Every logical core. */
    static int defaultThreads() {
        return Runtime.getRuntime().availableProcessors();
    }

    interface Range {
        void run(int part, int from, int to);
    }

    /** Runs task(part, cuts[part], cuts[part + 1]) for every non-empty part, in parallel, and waits. */
    void run(int[] cuts, Range task) {
        int parts = cuts.length - 1;
        if (parts == 1) {
            task.run(0, cuts[0], cuts[1]);
            return;
        }
        List<Future<?>> fs = new ArrayList<>(parts);
        for (int k = 0; k < parts; k++) {
            final int part = k, a = cuts[k], b = cuts[k + 1];
            if (b > a) fs.add(pool.submit(() -> task.run(part, a, b)));
        }
        try {
            for (Future<?> f : fs) f.get();
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
            throw new IllegalStateException(e);
        } catch (ExecutionException e) {
            throw new IllegalStateException(e.getCause());
        }
    }

    /** Cuts 0..n into `parts` ranges of the same length (some may be empty). */
    static int[] even(int n, int parts) {
        parts = Math.max(1, parts);
        int[] c = new int[parts + 1];
        for (int k = 0; k <= parts; k++) c[k] = (int) ((long) n * k / parts);
        return c;
    }

    /** Cuts the items 0..m into `parts` ranges of about the same weight; prefix[k] is the total weight
     *  of the items before k (prefix.length > m, as a CSC colptr or a CSR rowptr). */
    static int[] balanced(long[] prefix, int m, int parts) {
        parts = Math.max(1, parts);
        int[] c = new int[parts + 1];
        long lo = prefix[0], hi = prefix[m];
        int j = 0;
        for (int k = 1; k < parts; k++) {
            long target = lo + (hi - lo) * k / parts;
            while (j < m && prefix[j] < target) j++;
            c[k] = j;
        }
        c[parts] = m;
        return c;
    }

    @Override
    public void close() {
        pool.shutdownNow();
    }
}
