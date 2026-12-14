package labval;

/** Receives, at the end of each pass k (1..passes), the coltotal and colppt of that pass. */
interface PerPass {
    void pass(int k, double[] val, double[] pp);
}
