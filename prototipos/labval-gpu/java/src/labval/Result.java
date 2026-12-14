package labval;

/** Output of a mode: finaloutputasval and finaloutputaspp of the last pass (zero-based, length C)
 *  — or H / x in the cibcom computation (pp null) — and the passes done. */
final class Result {
    double[] val, pp;
    int passes;
    boolean converged = true;

    Result(double[] val, double[] pp, int passes) {
        this.val = val;
        this.pp = pp;
        this.passes = passes;
    }
}
