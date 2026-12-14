"""ALIGNED copies of the 2015 UK table (wc22m/ukgreen, iouk/), aligned by name.

The capital matrix has neither the "Owner-occupiers' housing" sector (no row, no column) nor the
"PublicSector" final-demand column; LabVal.java indexes the capital matrix with the input-output
positions and looks for the rows "Compensation of employees" and "Total Output", which in the CSV
are called "labour" and "Output". This script removes the sector's row and column and the
PublicSector column from the input-output table, renames the two rows, copies the capital matrix
unchanged and checks that the product rows and the columns of both files end up with the same
names, in the same order.

Usage: python scripts/align_uk.py <source iouk dir> <destination dir>
Exits with 1 if the names do not align (and then the table is not usable: record why).
"""
import csv
import sys
from pathlib import Path

SECTOR = "OWNER-OCCUPIERS' HOUSING"
COLUMN = "PUBLICSECTOR"
RENAME = {"LABOUR": "Compensation of employees", "OUTPUT": "Total Output"}
NPISH = "ACTIVITIES OF MEMBERSHIP ORGANISATIONS NPISH"


def read(p):
    with open(p, encoding="latin-1", newline="") as fh:
        return [l for l in csv.reader(fh)]


def write(p, rows):
    with open(p, "w", encoding="latin-1", newline="") as fh:
        csv.writer(fh, lineterminator="\n").writerows(rows)


def norm(s):
    return s.strip().upper()


def main():
    source, dest = Path(sys.argv[1]), Path(sys.argv[2])
    dest.mkdir(parents=True, exist_ok=True)
    io = read(source / "domesticiot.csv")
    cap = read(source / "fullcapitalstockmatrix2015.csv")

    header = [norm(h) for h in io[0]]
    drop = {header.index(SECTOR), header.index(COLUMN)}
    io = [l for l in io if norm(l[0]) != SECTOR]
    io = [[x for j, x in enumerate(l) if j not in drop] for l in io]
    for l in io:
        if norm(l[0]) in RENAME:
            l[0] = RENAME[norm(l[0])]

    problems = []
    ci, cc = [norm(h) for h in io[0]], [norm(h) for h in cap[0]]
    if len(ci) != len(cc):
        problems.append(f"columns: {len(ci)} in input-output x {len(cc)} in capital")
    problems += [f"column {j}: {a!r} x {b!r}" for j, (a, b) in enumerate(zip(ci[1:], cc[1:]), 1) if a != b]
    ri, rc = [norm(l[0]) for l in io], [norm(l[0]) for l in cap]
    li, lc = ri.index(NPISH), rc.index(NPISH)
    if li != lc:
        problems.append(f"NPISH on row {li} of input-output and {lc} of capital")
    problems += [f"row {i}: {a!r} x {b!r}" for i, (a, b) in enumerate(zip(ri[1:li + 1], rc[1:lc + 1]), 1) if a != b]

    write(dest / "input_output.csv", io)
    write(dest / "capital.csv", cap)
    (dest / "README.txt").write_text(
        "ALIGNED COPIES, not the original data (wc22m/ukgreen @ ec22404, iouk/).\n"
        f"input_output.csv = domesticiot.csv without the {SECTOR!r} row and column and without the {COLUMN!r} column,\n"
        "with 'labour' -> 'Compensation of employees' and 'Output' -> 'Total Output'.\n"
        "capital.csv = fullcapitalstockmatrix2015.csv unchanged (LF line endings).\n", encoding="utf-8")
    if problems:
        print("DID NOT ALIGN:\n  " + "\n  ".join(problems[:20]))
        sys.exit(1)
    print(f"aligned: {len(ci) - 1} data columns, NPISH on row {li} (R = {li - 1})")


if __name__ == "__main__":
    main()
