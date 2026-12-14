import csv
import json
import tempfile
import unittest
from pathlib import Path

from tests import doccheck
from tests.doccheck import Corpus, doc_numbers, problems

ROOT = Path(__file__).resolve().parents[1]
HAVE_RESULTS = all((ROOT / p).exists() for p in doccheck.SMALL + doccheck.BIG)


class ExtractionTest(unittest.TestCase):
    def test_decimal_point_and_grouped_integers(self):
        text = "d is 0.644 at b = 0.3, with 8,640 runs and 204,450,049 people.\n```\nx = 9.99\n```\n"
        self.assertEqual(doc_numbers(text, decimal_comma=False), {"0.644", "0.3", "8640", "204450049"})

    def test_decimal_comma(self):
        # Portuguese: comma decimals, dot thousands; a number in the note about the dot is not a thousand
        text = "d = 0,644 (no arquivo, 0.644), 8.640 simulações, 1,5 vez. Fim 2,1."
        self.assertEqual(doc_numbers(text, decimal_comma=True), {"0.644", "8640", "1.5", "2.1"})

    def test_number_at_end_of_sentence_and_version_like_strings(self):
        self.assertEqual(doc_numbers("It ends at 2.1. Version 0.18.2 is pinned.", decimal_comma=False), {"2.1"})


class CorpusTest(unittest.TestCase):
    def test_csv_delimiters_are_not_thousands_separators(self):
        with tempfile.TemporaryDirectory() as d:
            root = Path(d)
            (root / "runs.csv").write_text(
                'type,days,minutes\nnormal,3636,0.0432\n"two, values",3,636\n', encoding="utf-8"
            )
            corpus = Corpus(root, [], ["runs.csv"])
            self.assertEqual(corpus.locate("3636"), ["runs.csv:2"])
            self.assertEqual(corpus.locate("636"), ["runs.csv:3"])
            self.assertEqual(corpus.locate("0.0432"), ["runs.csv:2"])


    def test_locations_and_problems(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "small.md").write_text("| baseline | 0.644 |\n| other | 0.5 |\n", encoding="utf-8")
            (tmp / "big.csv").write_text("a,0.6443\nb,0.9584\n", encoding="utf-8")
            corpus = Corpus(tmp, ["small.md"], ["big.csv"])
            # found in the small files first; the large ones only when the small ones lack it
            self.assertEqual(corpus.locate("0.644"), ["small.md:1"])
            self.assertEqual(corpus.locate("0.9584"), ["big.csv:2"])
            self.assertEqual(corpus.locate("0.7"), [])
            docs = {"A.md": {"0.644", "0.9584", "0.356"}}
            allowed = {"A.md": {"0.356": "1 − d, computed in the text"}}
            lock = {"0.644": ["small.md:1"], "0.9584": ["big.csv:2"]}
            self.assertEqual(problems(docs, allowed, corpus, lock), [])
            # a result changed under a number the documents quote: the lock catches it, even if the old
            # value still appears elsewhere by chance
            (tmp / "small.md").write_text("| baseline | 0.640 |\n| other | 0.644 |\n", encoding="utf-8")
            found = problems(docs, allowed, Corpus(tmp, ["small.md"], ["big.csv"]), lock)
            self.assertEqual(len(found), 1)
            self.assertIn("0.644", found[0])
            self.assertIn("small.md:1", found[0])
            # a number nowhere in the results, an exception no longer used, a number not in the lock
            docs2 = {"A.md": {"0.644", "0.7"}}
            found2 = problems(docs2, allowed, Corpus(tmp, ["small.md"], ["big.csv"]), {"0.644": ["small.md:2"]})
            self.assertTrue(any("0.7" in p and "not in the results" in p for p in found2))
            self.assertTrue(any("0.356" in p and "no longer" in p for p in found2))
            # a number the results hold but the record does not: it has not been checked yet
            found3 = problems({"A.md": {"0.640"}}, {}, Corpus(tmp, ["small.md"], ["big.csv"]), {})
            self.assertEqual(len(found3), 1)
            self.assertIn("--update", found3[0])

    def test_a_decimal_is_found_where_a_result_rounds_to_it(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            lines = ["| a | 0.0396 |", "| b | 1.39 |", "| c | 0.5 |", "| d | 0.0395 |"]
            (tmp / "r.md").write_text("".join(line + "\n" for line in lines), encoding="utf-8")
            corpus = Corpus(tmp, ["r.md"], [])
            self.assertEqual(corpus.locate("0.04"), ["r.md:1", "r.md:4"])  # rounded half up
            self.assertEqual(corpus.locate("0.03"), [])  # 0.0396 cut short, not rounded
            self.assertEqual(corpus.locate("1.4"), ["r.md:2"])
            self.assertEqual(corpus.locate("1.3"), [])
            self.assertEqual(corpus.locate("0.0396"), ["r.md:1"])
            self.assertEqual(corpus.locate("0.5"), ["r.md:3"])
            self.assertEqual(corpus.locate("0.50"), [])  # more digits than the result has

    def test_derived_numbers(self):
        with tempfile.TemporaryDirectory() as tmp:
            tmp = Path(tmp)
            (tmp / "small.md").write_text("| plan short | 0.0971 |\n", encoding="utf-8")
            corpus = Corpus(tmp, ["small.md"], [])
            docs = {"A.md": {"9.7"}}
            ok = {"A.md": {"9.7": "100 * 0.0971"}}
            # the result it is computed from is checked and recorded like a quoted number
            self.assertEqual(problems(docs, {}, corpus, {"0.0971": ["small.md:1"]}, ok), [])
            self.assertEqual(problems(docs, {}, corpus, {}, ok)[0][:23], "A.md: 0.0971 is not in ")
            wrong = problems(docs, {}, corpus, {"0.0981": []}, {"A.md": {"9.7": "100 * 0.0981"}})
            self.assertTrue(any("does not follow" in p for p in wrong))
            self.assertTrue(any("0.0981 is not in the results" in p for p in wrong))
        # decimal arithmetic, rounded half up: 98.55 gives 98.6, which binary floating point would miss
        self.assertTrue(doccheck.follows("98.6", "100 * 0.9855"))
        self.assertTrue(doccheck.follows("101.9", "101,945,076 / 1000000"))
        self.assertEqual(doccheck.evaluate("101,945,076 / 1000000")[1], {"101945076"})
        with self.assertRaises(ValueError):
            doccheck.evaluate("__import__('os')")

    def test_parity(self):
        # a number changed in one guide only, even to a value the results also hold
        self.assertEqual(doccheck.parity({"9.5", "0.644"}, {"9.5", "0.644"} | set(doccheck.EN_ONLY)), [])
        found = doccheck.parity({"9.6", "0.644"}, {"9.5", "0.644"})
        self.assertEqual(found, ["GUIA.md quotes 9.6 and GUIDE.md does not", "GUIDE.md quotes 9.5 and GUIA.md does not"])


@unittest.skipUnless(HAVE_RESULTS, "run scripts/run.py")
class DocsTest(unittest.TestCase):
    def test_documents_match_the_results(self):
        found = doccheck.check(ROOT)
        self.assertEqual(found, [], "\n".join(found))

    def test_run_counts(self):
        # Counts for all single-good experiments and the stock-exposure subset.
        with open(ROOT / "results/runs.csv", encoding="utf-8", newline="") as f:
            rows = list(csv.DictReader(f))
        with open(ROOT / "results/proposed_sensitivity.csv", encoding="utf-8", newline="") as f:
            sensitivity = sum(1 for _ in csv.DictReader(f))
        with open(ROOT / "results/classes.csv", encoding="utf-8", newline="") as f:
            classes = list(csv.DictReader(f))
        counts = {"8640": len(rows), "1728": sum(r["variant"] == "timed" for r in rows), "2048": sensitivity,
                  "4864": len(classes)}
        self.assertEqual(sum(r["group"] == "classes" for r in classes), 4608)  # the class grid (also 4,608)
        for number, count in counts.items():
            self.assertEqual(int(number), count)
            self.assertIn(number, doccheck.ALLOWED["RESULTS.md"])

    def test_lock_file_is_current(self):
        lock = json.loads((ROOT / doccheck.LOCK).read_text(encoding="utf-8"))
        self.assertEqual(set(lock["numbers"]), doccheck.locked_numbers(ROOT))


if __name__ == "__main__":
    unittest.main()
