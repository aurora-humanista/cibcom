import unittest

import numpy as np

from convbr.shop import Inventory, clear, demand, feedback, signals, Flow, shop_update


class ShopTests(unittest.TestCase):
    def test_budget_is_joint_and_rescales_the_whole_basket(self):
        q = demand(np.ones(2), np.array([2.0, 1]), np.array([2.0, 3]), np.array([1.0, 0.5]), 10)
        self.assertAlmostEqual(q @ [4, 3], 10)
        np.testing.assert_allclose(q, [1, 2])

    def test_public_shop_interface_uses_only_counter_records(self):
        result = shop_update(
            price=[10, 10, 10, 10, 10],
            delivered=[70, 0, 1, 10, 10],
            withdrawn=[70, 0, 0, 0, 6],
            open_fraction=[0.5, 0, 0, 1, 0.5],
            switched=[0, 0, 0, 0, 2],
        )
        np.testing.assert_allclose(result.next_price, [11, 10, 10, 9, 10])
        np.testing.assert_allclose(result.estimated, [140, np.nan, np.nan, 0, 10], equal_nan=True)
        np.testing.assert_array_equal(result.interrupted, [False, True, True, False, False])
        np.testing.assert_allclose(result.cancelled, [700, 0, 0, 0, 60])
        with self.assertRaises(ValueError):
            shop_update(price=[1], delivered=[3], withdrawn=[1], open_fraction=[1.2])
        with self.assertRaises(ValueError):
            shop_update(price=[1], delivered=[3], withdrawn=[1], open_fraction=[0.5], switched=[2])

    def test_timing_imputes_demand_but_never_creates_certificates(self):
        # P sold out halfway through the day. Only one P was actually paid for.
        s = clear(np.array([2.0, 2]), np.array([1.0, 5]), np.array([11.7, 10.8]), (), 0)
        np.testing.assert_allclose(s.estimated, [2, 2])
        np.testing.assert_allclose(s.withdrawn, [1, 2])
        np.testing.assert_allclose(s.paid, [11.7, 21.6])
        self.assertAlmostEqual(s.unspent, 11.7)
        # With hourly bins the estimate cannot exceed the true first choice
        # and all-day stockouts have no observed rate.
        s = clear(np.array([3.0, 8.0]), np.array([1.1, 0]), np.ones(2), (), 0)
        self.assertAlmostEqual(s.estimated[0], 1.1 * 24 / 9)
        self.assertEqual(s.estimated[1], 0)

    def test_substitution_uses_only_unspent_budget_and_available_alternatives(self):
        s = clear(
            np.array([5.0, 1, 2, 1]), np.array([1.0, 3, 3, 12]), np.array([2.0, 1, 2, 3]), ([0, 1, 2],), 0.75
        )
        # Six certificates could move. Only four fit on the other shelves.
        np.testing.assert_allclose(s.withdrawn, [1, 3, 3, 1])
        np.testing.assert_allclose(s.first_unmet, [4, 0, 0, 0])
        self.assertAlmostEqual(s.switched, 4)
        self.assertAlmostEqual(s.unspent, 4)
        self.assertAlmostEqual(s.paid.sum() + s.unspent, 18)

    def test_fifo_expiration_and_indefinite_storage(self):
        inventory = Inventory(np.array([0.0, 0]), np.array([2, 0]))
        np.testing.assert_allclose(inventory.close(np.array([3.0, 6.0]), np.array([1.0, 0.0])), [0, 0])
        np.testing.assert_allclose(inventory.close(np.array([2.0, 0.0]), np.array([1.0, 0.0])), [1, 0])
        np.testing.assert_allclose(inventory.stock, [2, 6])
        np.testing.assert_allclose(inventory.close(np.zeros(2), np.zeros(2)), [2, 0])
        np.testing.assert_allclose(inventory.stock, [0, 6])

    def test_average_is_a_ratio_of_totals_not_a_mean_of_daily_prices(self):
        flow = Flow(2)
        for quantities, price in [([1.0, 4.0], [3.0, 1.0]), ([3.0, 0.0], [1.0, 2.0])]:
            p = np.array(price)
            flow.add(clear(np.array(quantities), np.ones(2) * 10, p, (), 0), p)
        np.testing.assert_allclose(flow.bid, [1.5, 1.0])
        ratio, signal = signals(flow.paid, flow.units, np.array([2.0, 1.0]))
        self.assertAlmostEqual(ratio, 10 / 12)
        np.testing.assert_allclose(signal, [0.9, 1.2])
        # Splitting the same good in two cannot change the aggregate ratio.
        r, _ = signals(np.array([3, 3, 4]), np.array([2, 2, 4]), np.array([2, 2, 1]))
        self.assertAlmostEqual(ratio, r)

    def test_uncharged_duals_and_missing_sales(self):
        ratio, signal = signals(
            np.array([11.7, 21.6, 20.7, 0]), np.array([1, 2, 24, 0]), np.array([13, 11.5, 1, 9])
        )
        self.assertAlmostEqual(ratio, 0.9)
        self.assertAlmostEqual(signal[0], 1)
        self.assertGreater(signal[1], 1)
        self.assertEqual(signal[-1], 1)
        with self.assertRaises(ValueError):
            signals(np.zeros(2), np.zeros(2), np.ones(2))

    def test_daily_step_is_limited_in_both_directions(self):
        price = np.array([7.3, 10.0, 4.0])
        updated = feedback(price, np.array([1.0, -1.0, 0.0]))
        np.testing.assert_allclose(updated, [8.03, 9, 4])
