import unittest

import numpy as np

from convbr.brazil import Base
from convbr.pilot import reference
from convbr.planner import Limits, Technology
from convbr.scenarios import Spec
from convbr.simulation import simulate, transfer


class TransferTests(unittest.TestCase):
    def test_joint_lp_plus_repricing_finds_the_independent_pq_root(self):
        tech = Technology([0, 1, 2], [10, 10, 1], [[2, 1, 0]])
        limits = Limits(5400, [400], [300, 500, 5500])
        current = np.array([100.0, 200.0, 2400.0])
        bid = np.array([1170.0, 2160.0, 2070.0]) / current
        values = tech.values(bid, limits, np.ones(3))
        np.testing.assert_allclose(values.target, [1, 398, 1410])
        y = transfer(current, values.target, bid, np.ones(3), 1)
        self.assertAlmostEqual(y[0], reference(), places=8)
        self.assertAlmostEqual(y[1], 400 - 2 * reference(), places=8)
        self.assertAlmostEqual(y @ [10, 10, 1], 5400)
        self.assertGreater(y @ bid, current @ bid)
        half = transfer(current, values.target, bid, np.ones(3), 0.5)
        np.testing.assert_allclose(half, (current + y) / 2)
        # A common conversion from certificates to hours changes neither
        # the priority nor the length of the transfer.
        np.testing.assert_allclose(transfer(current, values.target, bid / 0.9, np.ones(3), 1), y)

    def test_slack_or_tied_direction_and_aggressive_gain(self):
        x = np.array([1.0, 1.0])
        alternative = np.array([0.5, 1.5])
        np.testing.assert_allclose(transfer(x, alternative, np.ones(2), np.ones(2), 1), x)
        more = np.array([1.4, 1.6])
        np.testing.assert_allclose(transfer(x, more, np.ones(2), np.ones(2), 2), more)

    def test_every_transfer_respects_limits_during_a_change_of_technology(self):
        b = Base.load()
        r = simulate(b, Spec(rule="transfer", horizon=1080, replan=90, noise=0.025))
        self.assertLess(r.audit(), 1e-6)
        for p in r.periods:
            if p.review:
                np.testing.assert_allclose(p.plan.output, p.requested, atol=1e-6)
