import unittest
from dataclasses import replace

import numpy as np

from convbr.metrics import Diagnostic, diagnose, summarize, verdict, annual_gap
from convbr.brazil import Base
from convbr.scenarios import Spec
from convbr.simulation import simulate


class VerdictTests(unittest.TestCase):
    def test_quiet_plan_can_still_be_dominated_or_accumulating_stock(self):
        rows = [Diagnostic(t, 0.001, 0.001, 0.001, 0.001, True) for t in range(10, 80, 10)]
        self.assertEqual(verdict(rows), ("settled", 10))
        self.assertEqual(verdict(rows[:3]), ("short", None))
        for field, value, status in [
            ("step", 0.052, "moving"),
            ("gap", 0.011, "quiet_gap"),
            ("inventory", 0.015, "inventory"),
            ("shop", 0.06, "shop"),
            ("observed", False, "unobserved"),
        ]:
            changed = list(rows)
            changed[-4] = replace(rows[-4], **{field: value})
            self.assertEqual(verdict(changed), (status, None))
            changed.append(replace(rows[-1], day=80))
            self.assertEqual(verdict(changed), ("settled", 50))

    def test_any_large_move_in_the_last_four_prevents_a_quiet_label(self):
        rows = [Diagnostic(t, 0.001, 0.001, 0.001, 0.04, True) for t in range(4)]
        rows[0] = replace(rows[0], step=0.20)
        self.assertEqual(verdict(rows), ("moving", None))

    def test_annual_gap_nets_days_before_taking_absolute_value_and_excludes_partial_year(self):
        base = Base.load()
        v = np.zeros(731)
        v[0], v[1], v[365], v[-1] = 5, -4, -2, 300
        self.assertAlmostEqual(annual_gap(base, v), 2 * base.pstar.sum() / (1000 * base.occupations))
        self.assertIsNone(annual_gap(base, v[:364]))

    def test_only_complete_regular_reviews_after_shocks_and_deliveries_count(self):
        b = Base.load()
        r = simulate(b, Spec(rule="curves", horizon=1100, replan=180))
        self.assertEqual([o.day for o in diagnose(r)], [720, 900])
        self.assertEqual(summarize(r)["status"], "short")

    def test_balanced_reference_has_no_gaps_or_inventory_drift(self):
        b = Base.load()
        r = simulate(b, Spec(scenario="steady", horizon=1260, replan=180))
        m = summarize(r)
        self.assertEqual(m["status"], "settled")
        self.assertEqual(m["settled_day"], 180)
        self.assertAlmostEqual(m["consumed"], 1)
        self.assertAlmostEqual(m["work_end"], 1)
        for field in (
            "first_unmet",
            "unspent",
            "spoiled",
            "end_gap",
            "certificate_gap_year",
            "late_inventory",
        ):
            self.assertAlmostEqual(m[field], 0, places=8)

    def test_an_infeasible_ledger_cannot_be_published(self):
        b = Base.load()
        r = simulate(b, Spec(horizon=60))
        r.day.unspent[-1] += 0.01
        with self.assertRaises(ValueError):
            summarize(r)
