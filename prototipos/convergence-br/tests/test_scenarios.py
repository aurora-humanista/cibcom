import unittest
from dataclasses import replace

import numpy as np

from convbr.brazil import Base
from convbr.scenarios import Spec, Reserve, events, environment, groups


class ReserveTests(unittest.TestCase):
    def test_draw_depends_on_use_and_protects_a_floor(self):
        r = Reserve(days=10)
        self.assertEqual(r.balance, 1000)
        # 800 transferable units over 160 days. Only 3 of 5 are needed.
        slot = r.offer(75, 40, shortage_left=160)
        self.assertEqual(slot.limit, 80)
        move = r.commit(slot, 78)
        self.assertEqual((move.draw, move.refill, r.balance), (120, 0, 880))
        slot = r.offer(75, 120, shortage_left=120)
        move = r.commit(slot, slot.limit)
        self.assertAlmostEqual(move.draw, 680)
        self.assertAlmostEqual(r.balance, 200)
        self.assertAlmostEqual(r.offer(75, 30, shortage_left=30).limit, 75)

    def test_refill_competes_with_current_production(self):
        r = Reserve(days=10)
        r.commit(r.offer(75, 160, shortage_left=160), 80)
        slot = r.offer(105, 20, refill_left=100)
        self.assertAlmostEqual(slot.limit, 97)
        with self.assertRaises(ValueError):
            r.commit(slot, 98)
        m = r.commit(slot, 97)
        self.assertAlmostEqual(m.refill, 160)
        self.assertAlmostEqual(r.balance, 360)
        r.commit(r.offer(105, 80, refill_left=80), 97)
        self.assertAlmostEqual(r.balance, 1000)
        self.assertEqual(r.offer(105, 20).limit, 105)

    def test_numerical_dust_cannot_create_a_draw_from_empty_stock(self):
        r = Reserve(0)
        move = r.commit(r.offer(78, 180), 78 + 1e-12)
        self.assertEqual((move.draw, move.balance), (0, 0))

    def test_no_reserve_and_no_unnecessary_release(self):
        for days in [0, 10]:
            r = Reserve(days)
            before = r.balance
            self.assertEqual(r.commit(r.offer(80, 70, shortage_left=90), 75).draw, 0)
            self.assertEqual(r.balance, before)
        self.assertEqual(Reserve(0).offer(78, 60, shortage_left=180).limit, 78)


class ScenarioTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.base = Base.load()

    def test_nonregular_events_split_dispatch_but_do_not_claim_a_replan(self):
        s = Spec(scenario="combined", replan=365, horizon=730)
        self.assertEqual(events(s), [0, 180, 270, 360, 365, 480, 730])
        self.assertEqual(events(replace(s, horizon=200)), [0, 180, 200])
        self.assertEqual(events(replace(s, scenario="steady")), [0, 365, 730])

    def test_shocks_on_orders_are_separate_from_losses_in_transit(self):
        b = self.base
        s = Spec(scenario="combined")
        car, meat = b.codes.index("29911"), b.codes.index("10911")
        env = environment(b, s, 180)
        self.assertEqual((env.ore, env.water, env.caps[car]), (78, 93, 0.8))
        self.assertEqual(env.level[car], 1.2)
        self.assertEqual(env.level[meat], 0.8)
        self.assertEqual(env.loss_factor[meat], 0.7)
        self.assertFalse(env.alternative)
        self.assertTrue(environment(b, s, 270).alternative)
        self.assertEqual(environment(b, s, 360).ore, 105)
        self.assertEqual(environment(b, replace(s, scenario="innovation"), 540).ore, 78)
        self.assertEqual(environment(b, replace(s, scenario="scarcity"), 540).shortage_left, 0)

    def test_switching_groups_are_disjoint_and_nontrivial(self):
        indices = groups(self.base.codes)
        self.assertTrue(all(len(i) >= 2 for i in indices))
        self.assertEqual(np.unique(np.concatenate(indices)).size, sum(map(len, indices)))

    def test_invalid_settings_rejected(self):
        for key, value in (
            ("rule", "bad"),
            ("replan", 0),
            ("substitution", 1.2),
            ("gain", 0),
            ("lag_scale", -1),
            ("noise", -1),
            ("elasticity_error", 0),
            ("floor", 0.9),
            ("budget", "unknown"),
        ):
            with self.subTest(key=key), self.assertRaises(ValueError):
                Spec(**{key: value})
