import unittest
from math import fsum

from ferrovia.model import Case, Policy, Move, outcomes
from ferrovia.review import simulate
from ferrovia.account import account, register, initiative, Receipt, disposition


class AccountTests(unittest.TestCase):
    def test_sensible_action_can_lose_and_a_costly_override_can_get_lucky(self):
        plan = Policy(Case())
        lost = account(plan, True, False)
        self.assertLess(lost.net, 0)
        self.assertAlmostEqual(lost.gap, 0)
        self.assertAlmostEqual(lost.net, lost.planned + lost.news)
        act = account(plan, False, True)
        override = account(plan, False, True, {1: Move("line")})
        self.assertGreater(override.net, act.net)
        self.assertGreater(override.gap, 30)
        self.assertAlmostEqual(override.net, override.planned + override.news - override.gap)
        self.assertEqual(override.trace.log[1].recommended, Move("protect"))
        self.assertEqual(lost.trace.steps[2].move, Move("remove"))

    def test_reconcile_all_branches_and_identify_extra_cost(self):
        plan = Policy(Case())
        for overrides in (None, {1: Move("line")}, {1: Move("spur", True)}):
            sums = []
            for s, h, p in outcomes(plan.case):
                a = account(plan, s, h, overrides, {0: 15})
                self.assertEqual(a.extra, 15)
                self.assertAlmostEqual(a.net, a.planned - a.gap + a.news - a.extra)
                sums.append(p * a.news)
            self.assertAlmostEqual(fsum(sums), 0)
        for errors in ({0: 600}, {-1: 15}, {2: float("nan")}, {3: -3}):
            with self.assertRaises(ValueError):
                account(plan, True, True, extra_hours=errors)

    def test_overrides_cannot_bypass_limits_or_date(self):
        for extra in ({1: Move("line", True)}, {0: Move("spur")}, {99: Move("wait")}):
            with self.assertRaises(ValueError):
                simulate(Policy(Case()), False, True, extra)

    def test_innovation_has_a_cost_and_may_not_be_worth_testing(self):
        base = initiative(Case(low=8))
        new = initiative(Case(low=20))
        self.assertAlmostEqual(base.option, 0)
        self.assertAlmostEqual(base.trial_net, -6)
        self.assertGreater(new.option, 20)
        self.assertAlmostEqual(new.trial_net, 0.5 * new.option - 6)
        self.assertAlmostEqual(initiative(Case(low=20), chance=0).trial_net, -6)
        for kw in (dict(chance=1.5), dict(cost=-7)):
            with self.assertRaises(ValueError):
                initiative(Case(), **kw)

    def test_verification_waits_for_external_confirmation(self):
        nomination = Receipt(100, 100)
        self.assertTrue(register(Case(), nomination))
        self.assertFalse(register(Case(), Receipt(8, 8)))
        for r in (Receipt(None, 100), Receipt(8, 100), Receipt(45, 45)):
            self.assertIsNone(register(Case(), r))
        plan = Policy(Case())
        surprise = account(plan, True, False)
        self.assertEqual(disposition(surprise, Receipt(8, 8)), "publish")
        self.assertEqual(disposition(surprise, Receipt(8, 100)), "verify")
        self.assertEqual(disposition(surprise, nomination), "verify")
        costly = account(plan, False, True, {1: Move("line")})
        self.assertEqual(disposition(costly, nomination), "explain")
        self.assertEqual(disposition(costly, nomination, confirmed=2), "review")
        self.assertEqual(disposition(account(plan, True, True, extra_hours={1: 4}), nomination), "reconcile")
