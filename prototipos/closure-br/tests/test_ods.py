import tempfile
import time
import unittest
import zipfile
from pathlib import Path

from closure.ods import read_sheets

HEAD = (
    '<?xml version="1.0" encoding="UTF-8"?>'
    '<office:document-content'
    ' xmlns:office="urn:oasis:names:tc:opendocument:xmlns:office:1.0"'
    ' xmlns:table="urn:oasis:names:tc:opendocument:xmlns:table:1.0"'
    ' xmlns:text="urn:oasis:names:tc:opendocument:xmlns:text:1.0"'
    ' office:version="1.2"><office:body><office:spreadsheet>'
)
TAIL = "</office:spreadsheet></office:body></office:document-content>"


def make_ods(directory: Path, rows_xml: str, sheet: str = "S1") -> Path:
    """Writes a minimal .ods file with one sheet holding the given table rows."""
    path = directory / "t.ods"
    content = f'{HEAD}<table:table table:name="{sheet}">{rows_xml}</table:table>{TAIL}'
    with zipfile.ZipFile(path, "w") as z:
        z.writestr("mimetype", "application/vnd.oasis.opendocument.spreadsheet")
        z.writestr("content.xml", content.encode("utf-8"))
    return path


def text_cell(s: str) -> str:
    return f'<table:table-cell office:value-type="string"><text:p>{s}</text:p></table:table-cell>'


class ReadSheetsTest(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name)

    def tearDown(self):
        self.tmp.cleanup()

    def test_reads_values_and_text(self):
        rows = (
            "<table:table-row>"
            + text_cell("Código")
            + '<table:table-cell office:value-type="float" office:value="1.5"><text:p>1,5</text:p></table:table-cell>'
            + "</table:table-row><table:table-row>"
            + text_cell("x")
            + "<table:table-cell/>"
            + text_cell("y")
            + "</table:table-row>"
        )
        self.assertEqual(read_sheets(make_ods(self.dir, rows)), {"S1": [["Código", "1.5"], ["x", "", "y"]]})

    def test_expands_repeats_and_trims(self):
        rows = (
            "<table:table-row>"
            + text_cell("a")
            + '<table:table-cell table:number-columns-repeated="16384"/>'
            + "</table:table-row><table:table-row>"
            + '<table:table-cell table:number-columns-repeated="3" office:value-type="string"><text:p>b</text:p></table:table-cell>'
            + '</table:table-row><table:table-row table:number-rows-repeated="1000">'
            + '<table:table-cell table:number-columns-repeated="16384"/>'
            + "</table:table-row>"
        )
        path = make_ods(self.dir, rows)
        start = time.perf_counter()
        sheets = read_sheets(path)
        self.assertLess(time.perf_counter() - start, 1.0)
        self.assertEqual(sheets, {"S1": [["a"], ["b", "b", "b"]]})

    def test_accented_text_survives(self):
        rows = "<table:table-row>" + text_cell("Saúde pública") + "</table:table-row>"
        self.assertEqual(read_sheets(make_ods(self.dir, rows))["S1"][0][0], "Saúde pública")


if __name__ == "__main__":
    unittest.main()
