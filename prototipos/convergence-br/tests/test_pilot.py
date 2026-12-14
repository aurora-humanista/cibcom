import unittest

from convbr.pilot import observe, reference, simulate, local_stability


class PilotTests(unittest.TestCase):
    def test_normalization_and_opportunity_cost_are_simultaneous(self):
        s = observe(100)
        self.assertEqual((s.q, s.other), (200, 2400))
        self.assertAlmostEqual(s.ratio, 0.9)
        self.assertAlmostEqual(s.ep, 1.5)
        self.assertAlmostEqual(s.eq, 2)
        self.assertAlmostEqual(s.ore_value, 1.5)
        self.assertAlmostEqual(s.ratio * (5400 + 400 * s.ore_value), 5400)

    def test_independent_stationary_point(self):
        p = reference()
        self.assertAlmostEqual(p, 96.520395, places=5)
        s = observe(p)
        self.assertAlmostEqual(s.gap, 0)
        self.assertAlmostEqual(s.ore_value, 1.925243, places=5)
        self.assertAlmostEqual(2070 / s.other, s.ratio)

    def test_step_size_can_change_verdict_with_identical_resources(self):
        for step, at in ((4, 16), (8, 21), (10, None)):
            with self.subTest(step=step):
                run = simulate(step)
                self.assertEqual(run.settled_at, at)
                self.assertEqual(len(run.states), 61)
                for s in run.states:
                    self.assertAlmostEqual(10 * (s.p + s.q) + s.other, 5400)
                    self.assertAlmostEqual(2 * s.p + s.q, 400)
                if at:
                    self.assertAlmostEqual(run.states[-1].p, reference(), places=6)
                else:
                    self.assertGreater(abs(run.states[-1].gap), abs(run.states[0].gap))
                    self.assertLess(run.states[-1].gap * run.states[-2].gap, 0)
        self.assertAlmostEqual(simulate(4).states[1].p, 98)

    def test_fixed_step_cycles_and_cannot_hide_under_a_stable_average(self):
        run = simulate(4, fixed=True)
        self.assertEqual([s.p for s in run.states[:5]], [100, 96, 100, 96, 100])
        self.assertIsNone(run.settled_at)
        self.assertEqual(run.status, "cycle")

    def test_local_slopes_match_both_one_sided_differences_and_gain_threshold(self):
        point = reference()
        tangent = local_stability()
        for h, slope in ((-1e-5, tangent.left), (1e-5, tangent.right)):
            self.assertAlmostEqual((observe(point + h).gap - observe(point).gap) / h, slope, places=6)
        self.assertAlmostEqual(tangent.critical_gain, 9.750688, places=5)
        self.assertLess(tangent.two_step(8), 1)
        self.assertGreater(tangent.two_step(10), 1)
        self.assertAlmostEqual(tangent.two_step(tangent.critical_gain), 1)
        self.assertIsNone(tangent.two_step(4))  # only one side crosses the root
        # The short horizon alone cannot distinguish a slow approach.
        self.assertIsNone(simulate(9).settled_at)
        self.assertIsNotNone(simulate(9, periods=240).settled_at)

    def test_short_or_invalid_runs_do_not_count_as_convergence(self):
        self.assertIsNone(simulate(4, periods=16).settled_at)
        self.assertEqual(simulate(12).status, "outside_domain")
        self.assertIsNone(simulate(12).settled_at)
        for p in (0, 200, 199):
            with self.assertRaises(ValueError):
                observe(p)
        with self.assertRaises(ValueError):
            simulate(0)
