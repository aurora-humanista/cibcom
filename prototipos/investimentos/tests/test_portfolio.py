import unittest

from ferrovia.portfolio import EXAMPLE, Project, portfolios, select


class PortfolioTests(unittest.TestCase):
    def test_compare_whole_subsets_not_individual_positions(self):
        options = portfolios(EXAMPLE, (10,))
        self.assertEqual([o.names for o in options], ["BC", "A", "B", "C", ""])
        self.assertEqual(options[0].net, 140)
        self.assertEqual(select(EXAMPLE, (10,), require="A").net, 90)
        self.assertEqual(select(EXAMPLE, (10,), exclude="B").net, 90)
        self.assertLess(select(EXAMPLE, (10,), exclude="C").net, 140)
        self.assertEqual(select(EXAMPLE, (11,)).names, "AB")
        self.assertEqual(select(EXAMPLE, (4,)).names, "")

    def test_cannot_borrow_slots_from_tomorrow(self):
        projects = (Project("A", (4, 0), 120), Project("B", (4, 0), 100), Project("C", (0, 3), 80))
        self.assertEqual(select(projects, (4, 4)).names, "AC")
        self.assertEqual(select(projects, (3, 5)).names, "C")
        self.assertEqual(select((Project("D", (1,), -1),), (2,)).names, "")
        with self.assertRaises(ValueError):
            select(projects, (3, 5), require="A")

    def test_check_inputs(self):
        for jobs, capacity in [
            (EXAMPLE, (-1,)),
            (EXAMPLE, (10, 3)),
            (EXAMPLE + EXAMPLE, (10,)),
            ((Project("D", (-1,), 22),), (10,)),
        ]:
            with self.assertRaises(ValueError):
                portfolios(jobs, capacity)
