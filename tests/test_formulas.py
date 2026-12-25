import unittest

import base
import formulas as F


class Formulas(unittest.TestCase):
    def test_examples_in_the_constitution(self):
        self.assertAlmostEqual(F.new_followers(100_000, .05, .20), 1000)
        self.assertAlmostEqual(F.people_needed(100_000, .05, .20), 10_000_000)
        self.assertAlmostEqual(F.people_needed(100_000, .05, .40), 5_000_000)
        self.assertEqual(F.max_ad_cost(50_000, 20_000), 30_000)
        self.assertAlmostEqual(F.fair(3, 2), 1.57, 2)
        self.assertAlmostEqual(F.fair(3, 20), 2.6, 1)
        self.assertEqual(F.priority(5, 3, 2), 7.5)
        self.assertEqual(F.priority(4, 4, 4), 4)
        self.assertEqual(F.min_weekly_ad_budget(1000), 50_000)
        self.assertAlmostEqual(F.app_payers(100_000, .02, .30, .40, .10), 24)
        self.assertAlmostEqual(F.app_payers(100_000, .02, .30, .80, .10), 48)

    def test_empty_and_edges(self):
        self.assertIsNone(F.strength(100, []))
        self.assertIsNone(F.tired([]))
        self.assertIsNone(F.sending(3, 0))
        self.assertEqual(F.strength(200, [1] * 10 + [100] * 20), 2)
        self.assertTrue(F.catch_trend(5, 24))
        self.assertFalse(F.catch_trend(12, 24))
