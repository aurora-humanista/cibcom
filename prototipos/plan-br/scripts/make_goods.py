"""Writes goods.csv, the illustrative table of product classes and elasticities, from the division rule.

Usage: python scripts/make_goods.py   (needs closure-br's data/; the table is committed, run it only to
rebuild it from the rule)
"""
import csv
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))

from planbr.data import DATA_DIR, GOODS_TABLE, load_economy  # noqa: E402

# IBGE division -> (product class, demand elasticity): illustrative values, not data
RULE = [((1, 3), "perishable_slow", 0.5), ((10, 11), "perishable", 0.5), ((12, 21), "semidurable", 1.0),
        ((22, 33), "durable", 1.5)]


def classify(code: str) -> tuple[str, float]:
    division = int(code[:2])
    for (lo, hi), product_class, elasticity in RULE:
        if lo <= division <= hi:
            return product_class, elasticity
    raise ValueError(f"no class for division {division} (product {code})")


def main() -> int:
    econ = load_economy(DATA_DIR)
    with open(GOODS_TABLE, "w", encoding="utf-8", newline="\n") as f:
        f.write("# Illustrative values, not data: product class and demand elasticity of each good, from the "
                "IBGE division (scripts/make_goods.py). Edit freely; the results change with them.\n")
        w = csv.writer(f, lineterminator="\n")
        w.writerow(["code", "name", "product_class", "elasticity"])
        for code, name in zip(econ.codes, econ.names):
            product_class, elasticity = classify(code)
            w.writerow([code, name, product_class, elasticity])
    print(f"wrote {GOODS_TABLE} ({len(econ.codes)} goods)")
    return 0


if __name__ == "__main__":
    sys.exit(main())
