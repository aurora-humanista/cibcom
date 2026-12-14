"""Minimal OpenDocument spreadsheet (.ods) reader, standard library only.

The inputs are IBGE's official downloads. Python 3.12's expat parser neither fetches external
entities nor expands entity bombs, so the standard ElementTree parser is enough here.
"""
import os
import zipfile
import xml.etree.ElementTree as ET

_OFFICE = "{urn:oasis:names:tc:opendocument:xmlns:office:1.0}"
_TABLE = "{urn:oasis:names:tc:opendocument:xmlns:table:1.0}"
_TEXT = "{urn:oasis:names:tc:opendocument:xmlns:text:1.0}"
_CELLS = (_TABLE + "table-cell", _TABLE + "covered-table-cell")


def _cell_value(cell: ET.Element) -> str:
    value = cell.get(_OFFICE + "value")
    if value is not None:
        return value
    return " ".join("".join(p.itertext()) for p in cell.iter(_TEXT + "p"))


def _row_values(row: ET.Element) -> list[str]:
    """The row's cells, with repeats expanded only while a non-empty cell follows."""
    values: list[str] = []
    pending_empty = 0
    for cell in row:
        if cell.tag not in _CELLS:
            continue
        repeat = int(cell.get(_TABLE + "number-columns-repeated", "1"))
        value = _cell_value(cell)
        if value == "":
            pending_empty += repeat
            continue
        values.extend([""] * pending_empty)
        pending_empty = 0
        values.extend([value] * repeat)
    return values


def read_sheets(path: str | os.PathLike) -> dict[str, list[list[str]]]:
    """Sheet name -> rows of cell strings (office:value when present, else the cell text).

    Trailing empty cells of a row and trailing empty rows of a sheet are dropped, so the
    thousands of repeated empty cells that spreadsheet programs write cost nothing.
    """
    with zipfile.ZipFile(path) as z:
        root = ET.fromstring(z.read("content.xml"))
    sheets: dict[str, list[list[str]]] = {}
    for table in root.iter(_TABLE + "table"):
        rows: list[list[str]] = []
        pending_empty = 0
        for row in table.iter(_TABLE + "table-row"):
            repeat = int(row.get(_TABLE + "number-rows-repeated", "1"))
            values = _row_values(row)
            if not values:
                pending_empty += repeat
                continue
            rows.extend([] for _ in range(pending_empty))
            pending_empty = 0
            rows.extend(list(values) for _ in range(repeat))
        sheets[table.get(_TABLE + "name")] = rows
    return sheets
