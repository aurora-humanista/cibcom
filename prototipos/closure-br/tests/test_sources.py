import io
import json
import tempfile
import unittest
import zipfile
from pathlib import Path

from closure.sources import validate_payload, write_atomic


def ods_bytes() -> bytes:
    buf = io.BytesIO()
    with zipfile.ZipFile(buf, "w") as z:
        z.writestr("mimetype", "application/vnd.oasis.opendocument.spreadsheet")
        z.writestr("content.xml", "<x/>")
    return buf.getvalue()


class SourcesTest(unittest.TestCase):
    def test_validate_payload(self):
        validate_payload("mip", ods_bytes())
        sidra = lambda *v: json.dumps([{"V": "Valor"}] + [{"V": x} for x in v]).encode()
        validate_payload("population", sidra("204450049"))
        validate_payload("employed", sidra("1", "2", "3", "4"))
        for key, payload in (("mip", b"truncated"), ("tru", ods_bytes()[:20]),
                             ("population", b'{"error": "x"}'), ("employed", sidra()),
                             ("population", sidra("1", "2")), ("employed", sidra("1", "2", "3"))):
            with self.subTest(key=key), self.assertRaises(ValueError):
                validate_payload(key, payload)
        buf = io.BytesIO()
        with zipfile.ZipFile(buf, "w") as z:
            z.writestr("mimetype", "application/zip")  # a zip, but not a spreadsheet
        with self.assertRaises(ValueError):
            validate_payload("mip", buf.getvalue())

    def test_write_atomic(self):
        with tempfile.TemporaryDirectory() as tmp:
            target = Path(tmp) / "f.json"
            write_atomic(target, b"[1]")
            self.assertEqual(target.read_bytes(), b"[1]")
            self.assertEqual(sorted(p.name for p in Path(tmp).iterdir()), ["f.json"])  # no temp file left


if __name__ == "__main__":
    unittest.main()
