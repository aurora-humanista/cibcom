package planning;

import java.util.Arrays;
import java.util.Vector;

/** OUR code, in his package: reads the two CSV files with Cockshott's csvfilereader (unchanged)
 *  and finds the rows and columns exactly as LabVal.main does. */
public final class CockshottReader {
    public final String[] ioheaders;
    public final double[][] iomatrix, stockdata;
    public final int totaldemand, exports, lastcostrow, labrow, imports, finaloutput, totcaprow, surplusrow;

    public CockshottReader(String capital, String io) {
        csvfilereader r0 = new csvfilereader(capital), r1 = new csvfilereader(io);
        pcsv c0 = r0.parsecsvfile(), c1 = r1.parsecsvfile();
        if (c0 == null || c1 == null) throw new IllegalArgumentException("could not read " + capital + " or " + io);
        Vector<String> stockrows = new Vector<>(Arrays.asList(r0.getrowheaders(c0)));
        stockdata = r0.getdatamatrix(c0);
        ioheaders = r1.getcolheaders(c1);
        Vector<String> ioheadersv = new Vector<>(Arrays.asList(ioheaders));
        iomatrix = r1.getdatamatrix(c1);
        Vector<String> ionv = new Vector<>(Arrays.asList(r1.getrowheaders(c1)));
        totaldemand = ioheadersv.indexOf("Total Demand for Products at Basic Prices".toUpperCase());
        exports = ioheadersv.indexOf("Total Exports".toUpperCase());
        lastcostrow = ionv.indexOf("Activities Of Membership Organisations NPISH".toUpperCase());
        labrow = ionv.indexOf("Compensation of employees".toUpperCase());
        imports = labrow - 3;
        finaloutput = ionv.indexOf("Total Output".toUpperCase());
        totcaprow = stockrows.indexOf("TOTAL");
        surplusrow = ionv.indexOf("Gross operating surplus".toUpperCase());
    }

    /** Index of a column by its label (upper case, as his reader stores it). */
    public int column(String label) {
        return Arrays.asList(ioheaders).indexOf(label.toUpperCase());
    }
}
