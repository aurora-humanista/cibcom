import unittest

from closure.closure import (
    adjust_individual_share,
    average_burden,
    deduction,
    net_burden_median,
    rescale_common_share,
)


class ClosureFormulaTest(unittest.TestCase):
    def test_deduction_readings(self):
        self.assertAlmostEqual(deduction(0.4, 0.3, 1.0, 2.2, "gross"), 1.06, places=6)
        self.assertAlmostEqual(deduction(0.4, 0.3, 1.0, 2.2, "net"), 0.638554, places=6)

    def test_deduction_without_basic_income_is_f(self):
        for reading in ("gross", "net"):
            self.assertAlmostEqual(deduction(0.4, 0.0, 1.0, 2.2, reading), 0.4, places=6)

    def test_deduction_with_paid_non_production_hours_and_supplements(self):
        self.assertAlmostEqual(deduction(0.4, 0.3, 1.0, 2.2, "gross", sigma=0.1, supplements=0.1), 1.180545, places=6)
        self.assertAlmostEqual(deduction(0.4, 0.3, 1.0, 2.2, "net", sigma=0.1, supplements=0.1), 0.683978, places=6)

    def test_net_burden_median(self):
        self.assertAlmostEqual(net_burden_median(1.06, 0.3, "gross"), 0.76, places=6)
        self.assertAlmostEqual(net_burden_median(0.638554, 0.3, "net"), 0.530120, places=6)

    def test_average_burden(self):
        self.assertAlmostEqual(average_burden(0.4), 0.4, places=6)
        self.assertAlmostEqual(average_burden(0.4, 0.1), 0.454545, places=6)

    def test_adjust_individual_share(self):
        self.assertAlmostEqual(adjust_individual_share(0.55, 0.16, 0.5, "spread", 0.0), 0.597826, places=6)
        self.assertAlmostEqual(adjust_individual_share(0.55, 0.16, 0.5, "limit", 0.0), 0.63, places=6)
        self.assertAlmostEqual(adjust_individual_share(0.55, 0.16, 0.0, "spread", 0.04), 0.51, places=6)

    def test_rescale_common_share(self):
        # 25% more people at work, common uses fixed: their share falls by the same factor
        self.assertAlmostEqual(rescale_common_share(0.366, 1.25), 0.2928, places=6)
        self.assertAlmostEqual(rescale_common_share(0.366, 1.0), 0.366, places=6)
        with self.assertRaises(ValueError):
            rescale_common_share(0.366, 0.0)

    def test_rejects_out_of_range_parameters(self):
        for args in ((0.5, 0.1, 1.5, "spread", 0.0), (0.5, 0.1, -0.1, "spread", 0.0), (0.05, 0.1, 0.0, "spread", 0.06)):
            with self.subTest(args=args), self.assertRaises(ValueError):
                adjust_individual_share(*args)
        with self.assertRaises(ValueError):
            deduction(0.4, 0.3, 1.0, 2.2, "gross", sigma=-1.0)
        with self.assertRaises(ValueError):
            average_burden(0.4, -1.0)

    def test_rejects_impossible_inputs(self):
        with self.assertRaises(ValueError):
            deduction(0.4, 0.3, 1.0, 2.2, "x")
        with self.assertRaises(ValueError):
            net_burden_median(0.5, 0.3, "x")
        with self.assertRaises(ValueError):
            adjust_individual_share(0.5, 0.1, 0.5, "x", 0.0)
        with self.assertRaises(ValueError):
            adjust_individual_share(0.5, 0.5, 2.0, "spread", 0.0)


if __name__ == "__main__":
    unittest.main()
