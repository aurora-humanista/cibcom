"""Compares two dump files (one number per line).

Usage: python compare.py a.txt b.txt [--max TOL]
Prints how many values, the largest relative difference and where it happens. Exits with 1 if: the
sizes differ; any value on either side is not finite (NaN or Inf); any non-empty line is not a
number; or, with --max, the largest difference exceeds TOL.
"""
import argparse
import math
import sys


def nums(path):
    out, bad = [], 0
    with open(path, encoding="utf-8", errors="replace") as fh:
        for line in fh:
            line = line.strip().lstrip("﻿")
            if not line:
                continue
            try:
                out.append(float(line))
            except ValueError:
                bad += 1
    return out, bad


ap = argparse.ArgumentParser()
ap.add_argument("a")
ap.add_argument("b")
ap.add_argument("--max", type=float, default=None)
args = ap.parse_args()
(a, ba), (b, bb) = nums(args.a), nums(args.b)
if ba or bb:
    print(f"lines that are not numbers: {ba} x {bb}")
    sys.exit(1)
if len(a) != len(b):
    print(f"different sizes: {len(a)} x {len(b)}")
    sys.exit(1)
non_finite = [i for i, (x, y) in enumerate(zip(a, b)) if not (math.isfinite(x) and math.isfinite(y))]
if non_finite:
    i = non_finite[0]
    print(f"non-finite values: {len(non_finite)} (the first at index {i}: {a[i]!r} x {b[i]!r})")
    sys.exit(1)
worst, at = 0.0, -1
for i, (x, y) in enumerate(zip(a, b)):
    rel = abs(x - y) / max(abs(x), abs(y), 1e-300)
    if rel > worst:
        worst, at = rel, i
print(f"values={len(a)} max_rel_diff={worst:.3e} at_index={at}"
      + (f" ({a[at]!r} x {b[at]!r})" if at >= 0 else ""))
if args.max is not None and worst > args.max:
    sys.exit(1)
