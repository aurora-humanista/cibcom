import csv
import tempfile
import unittest
from pathlib import Path

from closure.closure import adjust_individual_share
from closure.report import B_VALUES, BASELINE, _closure_md, evaluate, load_inputs, run, scenarios
from closure.sources import DATA_FILES

DATA = Path(__file__).resolve().parents[1] / "data"
HAVE_DATA = all((DATA / name).exists() for name in DATA_FILES.values())


class ScenarioTest(unittest.TestCase):
    def test_scenarios(self):
        s = scenarios()
        self.assertEqual(len(s), 24)
        self.assertEqual(s[0], ("baseline", BASELINE))
        self.assertIsNone(BASELINE["employment_ne"])  # 2015 employment
        changes = {name: {k for k in BASELINE if params[k] != BASELINE[k]} for name, params in s}
        favourable = {"phi", "mode", "reserve", "mu"}
        self.assertEqual(changes["all favourable combined"], favourable | {"ne_basis"})
        for ne in ("2.0", "1.8", "1.6"):
            self.assertEqual(changes[f"employment N/E {ne}"], {"employment_ne"})
        for ne in ("1.8", "1.6"):
            self.assertEqual(changes[f"all favourable, employment N/E {ne}"], favourable | {"employment_ne"})
        for name, changed in changes.items():
            if name == "baseline" or "favourable" in name or name.startswith("employment"):
                continue
            # one change each; the "limit" replacement scenarios also switch the mode
            self.assertTrue(len(changed) == 1 or changed == {"phi", "mode"}, f"{name}: {changed}")

    def test_caption_states_the_employment_it_was_computed_with(self):
        rows = [{"scenario": "baseline", "b": b, "reading": reading, "d": 0.5, "f": 0.4, "net_burden_median": 0.1,
                 "average_burden": 0.4} for b in B_VALUES for reading in ("gross", "net")]
        md = _closure_md(rows, n_over_e=2.5)
        self.assertIn("(2.500 residents per employed person)", md)
        self.assertNotIn("2.235", md)

    def test_evaluate_rejects_out_of_range_scenarios(self):
        # checked before the data is touched, so no inputs are needed
        for change in ({"reserve": -0.1}, {"reserve": 1.0}, {"mu": 0.0}, {"employment_ne": 0.0}):
            with self.subTest(change=change), self.assertRaises(ValueError):
                evaluate(None, "bad", {**BASELINE, **change})

    def test_run_without_data_fails_clearly(self):
        with tempfile.TemporaryDirectory() as empty, tempfile.TemporaryDirectory() as out:
            with self.assertRaises(FileNotFoundError) as cm:
                run(Path(empty), Path(out))
        self.assertIn("scripts/fetch.py", str(cm.exception))


@unittest.skipUnless(HAVE_DATA, "run scripts/fetch.py")
class RunTest(unittest.TestCase):
    def test_hours_for_display(self):
        with tempfile.TemporaryDirectory() as out:
            run(DATA, Path(out), hours_per_year=2000.0)
            text = (Path(out) / "structure.md").read_text(encoding="utf-8")
            self.assertIn("million hours", text)
            self.assertIn("2,000 hours per occupation-year", text)

    def test_run_writes_tables(self):
        with tempfile.TemporaryDirectory() as out:
            out = Path(out)
            run(DATA, out)
            for name in ("structure.md", "closure.md", "closure.csv"):
                self.assertTrue((out / name).exists(), name)
            with open(out / "closure.csv", encoding="utf-8", newline="") as f:
                rows = list(csv.DictReader(f))
            self.assertEqual(len(rows), 24 * 7 * 2)
            # more people at work: common uses take a smaller share, so f and d fall
            f_of = {r["scenario"]: float(r["f"]) for r in rows if float(r["b"]) == 0.0}
            self.assertLess(f_of["employment N/E 1.6"], f_of["employment N/E 1.8"])
            self.assertLess(f_of["employment N/E 1.8"], f_of["employment N/E 2.0"])
            self.assertLess(f_of["employment N/E 2.0"], f_of["baseline"])
            base0 = [r for r in rows if r["scenario"] == "baseline" and float(r["b"]) == 0.0]
            self.assertEqual(len(base0), 2)
            for r in base0:
                self.assertAlmostEqual(float(r["d"]), float(r["f"]), places=6)
            for r in rows:
                self.assertEqual(r["valid"], str(0 <= float(r["d"]) < 1))
            md = (out / "closure.md").read_text(encoding="utf-8")
            self.assertIn("net burden, median worker (gross)", md)
            self.assertIn("μ·N/E", md)
            self.assertNotIn("million hours", (out / "structure.md").read_text(encoding="utf-8"))
            # every table row has as many cells as its header
            for table in md.split("\n\n"):
                lines = [line for line in table.splitlines() if line.startswith("|")]
                self.assertEqual(len({line.count("|") for line in lines}), min(len(lines), 1), table[:80])
            # the sensitivity tables show the median worker's net burden under both readings
            section = md.split("## Sensitivity at b = 0.3")[1]
            cells = [c.strip() for c in next(l for l in section.splitlines() if l.startswith("| baseline |")).split("|")]
            gross = next(r for r in rows if r["scenario"] == "baseline" and r["b"] == "0.300000" and r["reading"] == "gross")
            self.assertEqual(cells[4], f"{float(gross['net_burden_median']):.3f}")
            # replacement is a share of gross fixed capital formation, not of investment with inventories
            sp = load_inputs(DATA).splits["base"]
            rep = next(r for r in rows if r["scenario"] == "replacement 0.5 spread" and float(r["b"]) == 0.0)
            expected = 1.0 - adjust_individual_share(sp.c, sp.i_fixed, 0.5, "spread", 0.0) + BASELINE["reserve"]
            self.assertAlmostEqual(float(rep["f"]), expected, places=6)
            self.assertIn("lower bound", md)
            self.assertIn("upper estimate", md)  # the caption says what lowers d, too


if __name__ == "__main__":
    unittest.main()
