import tempfile
import unittest
import xml.etree.ElementTree as ET
from pathlib import Path

from eqcost.charts import draw_all

SVG = "{http://www.w3.org/2000/svg}"


class ChartsTest(unittest.TestCase):
    def test_draw_all(self):
        with tempfile.TemporaryDirectory() as tmp:
            paths = draw_all(Path(tmp))
            self.assertEqual(len(paths), 6)
            for p in paths:
                root = ET.parse(p).getroot()
                self.assertEqual(root.get("role"), "img", p.name)
                self.assertIsNotNone(root.find(SVG + "title"), p.name)
            by_name = {p.name: p.read_text(encoding="utf-8") for p in paths}
            for chart in ("shortage", "slow-loop", "fast-loop"):
                self.assertNotEqual(by_name[f"{chart}-light.svg"], by_name[f"{chart}-dark.svg"])
            # the slow-loop chart is an idealised run and must say so on its face
            self.assertIn("no lag, ample stock", by_name["slow-loop-light.svg"])
            # The shortage chart compares timing against other observation methods.
            self.assertIn("time in stock", by_name["shortage-light.svg"])
            # and its description states the unmet share it computed, not a claim typed in the code
            desc = ET.parse(Path(tmp) / "shortage-light.svg").getroot().find(SVG + "desc").text
            self.assertRegex(desc, r"at most \d+\.\d% of demand goes unmet over the three years \(\d+\.\d% during")


if __name__ == "__main__":
    unittest.main()
