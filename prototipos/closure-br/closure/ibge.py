"""Loaders for IBGE's 2015 input-output matrix (MIP), the 2015 supply and use tables (TRU) and
two SIDRA series (population, employed persons).

Columns are located by their header text, never by position, so a renamed or missing header
fails loudly instead of shifting the data.
"""
import json
import os
import re
import xml.etree.ElementTree as ET
import zipfile
from dataclasses import dataclass

import numpy as np

from closure.ods import read_sheets
from closure.sources import DATA_FILES  # noqa: F401  (re-exported for callers)

FINAL_USES = ("exports", "government", "npish", "households", "gfcf", "inventories")
FINAL_USE_HEADERS = {
    "exports": "Exportação de bens e serviços",
    "government": "Consumo do governo",
    "npish": "Consumo das ISFLSF",
    "households": "Consumo das famílias",
    "gfcf": "Formação bruta de capital fixo",
    "inventories": "Variação de estoque",
}
HEADER_ROW = 3  # 0-based row holding the column headers in every MIP and TRU sheet used here
_PRODUCT = re.compile(r"^\d{5}$")
_ACTIVITY = re.compile(r"^\d{4}$")
# The TRU has 68 activities; the MIP merges these two into 4580 (trade).
_MERGED = {"4580": ("4500", "4680")}


@dataclass(frozen=True)
class Mip:
    products: list[tuple[str, str]]
    activities: list[tuple[str, str]]
    Bn: np.ndarray
    Bm: np.ndarray
    D: np.ndarray
    A: np.ndarray
    leontief: np.ndarray
    production: np.ndarray
    final_dom: dict[str, np.ndarray]
    final_imp: dict[str, np.ndarray]


def find_column(header: list[str], label: str) -> int:
    """Index of the first header cell equal to `label` or starting with `label` and a space."""
    for i, cell in enumerate(header):
        text = cell.strip()
        if text == label or text.startswith(label + " "):
            return i
    raise ValueError(f"missing column '{label}'")


def _number(cell: str, where: str) -> float:
    text = cell.strip()
    if text in ("", "-"):
        return 0.0
    try:
        return float(text)
    except ValueError:
        raise ValueError(f"not a number at {where}: {cell!r}") from None


def _keyed_rows(rows: list[list[str]], pattern: re.Pattern) -> dict[str, list[str]]:
    return {row[0].strip(): row for row in rows if row and pattern.match(row[0].strip())}


def _block(rows, sheet, row_keys, col_keys, row_pattern) -> np.ndarray:
    """Matrix of the cells at (row with code r, column whose header starts with code c)."""
    header = rows[HEADER_ROW]
    keyed = _keyed_rows(rows, row_pattern)
    cols = [find_column(header, c) for c in col_keys]
    out = np.zeros((len(row_keys), len(col_keys)))
    for i, r in enumerate(row_keys):
        if r not in keyed:
            raise ValueError(f"sheet {sheet}: missing row '{r}'")
        row = keyed[r]
        for j, c in enumerate(cols):
            out[i, j] = _number(row[c] if c < len(row) else "", f"sheet {sheet}, row {r}, column {c}")
    return out


def _column(rows, sheet, row_keys, label) -> np.ndarray:
    return _block(rows, sheet, row_keys, [label], _PRODUCT)[:, 0]


def _sheets(path: str | os.PathLike) -> dict[str, list[list[str]]]:
    """read_sheets, with any failure to open or parse the file reported with its name."""
    try:
        return read_sheets(path)
    except (OSError, zipfile.BadZipFile, KeyError, ET.ParseError) as e:
        raise ValueError(f"{path}: not a readable IBGE spreadsheet ({e}); delete it and run scripts/fetch.py") from e


def load_mip(path: str | os.PathLike) -> Mip:
    s = _sheets(path)
    products = [(code, row[1].strip()) for code, row in _keyed_rows(s["03"], _PRODUCT).items()]
    activities = [(code, row[1].strip()) for code, row in _keyed_rows(s["14"], _ACTIVITY).items()]
    p = [code for code, _ in products]
    a = [code for code, _ in activities]
    return Mip(
        products=products,
        activities=activities,
        Bn=_block(s["11"], "11", p, a, _PRODUCT),
        Bm=_block(s["12"], "12", p, a, _PRODUCT),
        D=_block(s["13"], "13", a, p, _ACTIVITY),
        A=_block(s["14"], "14", a, a, _ACTIVITY),
        leontief=_block(s["15"], "15", a, a, _ACTIVITY),
        production=_column(s["03"], "03", p, "Valor da produção"),
        final_dom={k: _column(s["03"], "03", p, h) for k, h in FINAL_USE_HEADERS.items()},
        final_imp={k: _column(s["04"], "04", p, h) for k, h in FINAL_USE_HEADERS.items()},
    )


def load_tru_va(path: str | os.PathLike, activity_codes: list[str]) -> tuple[np.ndarray, np.ndarray]:
    """(output, occupations) per activity, in the order of `activity_codes`, from sheet VA."""
    sheets = _sheets(path)
    if "VA" not in sheets:
        raise ValueError(f"{path}: no sheet VA")
    rows = sheets["VA"]
    header = rows[HEADER_ROW]

    def series(label: str) -> np.ndarray:
        matches = [row for row in rows if row and row[0].strip().startswith(label)]
        if not matches:
            raise ValueError(f"sheet VA: missing row '{label}'")
        row = matches[0]

        def value(code: str) -> float:
            if code in _MERGED:
                return sum(value(part) for part in _MERGED[code])
            c = find_column(header, code)
            return _number(row[c] if c < len(row) else "", f"sheet VA, row {label}, activity {code}")

        return np.array([value(code) for code in activity_codes])

    return series("Valor da produção"), series("Fator trabalho")


def _sidra_values(path: str | os.PathLike, count: int) -> list[float]:
    """The `count` values of a SIDRA table (one per period or series asked for)."""
    try:
        with open(path, encoding="utf-8") as f:
            data = json.load(f)
        values = [float(r["V"]) for r in data[1:]]  # the first element is the header
    except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
        raise ValueError(f"{path}: not a SIDRA table ({e}); delete it and run scripts/fetch.py") from e
    if len(values) != count:
        raise ValueError(f"{path}: SIDRA table with {len(values)} values, expected {count}; delete it and run "
                         "scripts/fetch.py")
    return values


def load_population(path: str | os.PathLike) -> float:
    (value,) = _sidra_values(path, 1)
    return value


def load_employed(path: str | os.PathLike) -> float:
    """Mean of the four 2015 quarters, in persons (SIDRA gives thousands)."""
    values = _sidra_values(path, 4)
    return sum(values) / 4 * 1000
