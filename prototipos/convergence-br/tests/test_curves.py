import unittest

import numpy as np

from convbr.planner import Technology, Limits
from convbr.brazil import Base
from convbr.scenarios import Spec
from convbr.simulation import simulate, transfer


class CurveTests(unittest.TestCase):
    def test_joint_solution_follows_two_independent_isoelastic_exchanges(self):
        # A and B share only input 0. C and D share only input 1.
        # Isoelasticity 1 means the two budgets are split in the ratio of bids.
        t = Technology([0, 1, 2, 3], [1] * 4, [[1, 1, 0, 0], [0, 0, 1, 1]])
        limits = Limits(5, [2, 2], np.array([2.0] * 4))
        x = np.ones(4)
        bid = np.array([1.5, 1.0, 3.0, 1.0])
        y = t.rebalance(x, bid, np.ones(4), limits, np.full(4, 0.1))
        np.testing.assert_allclose(y, [1.2, 0.8, 1.5, 0.5], atol=0.025)
        self.assertLessEqual(t.minimum(y, limits).work, 4.000001)
        estimated = np.dot(bid, np.log(y))
        corner = t.values(bid, limits, np.full(4, 0.1)).target
        single = transfer(x, corner, bid, np.ones(4), 1)
        self.assertGreater(estimated, bid @ np.log(single))

    def test_current_optimum_is_not_destabilized_by_the_segment_grid(self):
        t = Technology([0, 1], [1, 2], [[1, 1]])
        x = np.array([0.677, 1.075])
        caps = Limits(x @ [1, 2], [3], np.full(2, 1.5))
        y = t.rebalance(x, np.array([1.0, 2]), np.array([0.5, 1.5]), caps, np.full(2, 0.2))
        np.testing.assert_allclose(y, x, atol=1e-7)

    def test_full_run_checks_physical_constraints_despite_elasticity_error(self):
        b = Base.load()
        r = simulate(b, Spec(rule="curves", replan=60, horizon=660, elasticity_error=2, lag_scale=2))
        self.assertLess(r.audit(), 1e-6)
        for period in r.periods:
            if period.review:
                np.testing.assert_allclose(period.plan.output, period.requested, atol=1e-6)
