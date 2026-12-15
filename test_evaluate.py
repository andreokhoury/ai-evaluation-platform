import unittest
from evaluate import ROOT, load, report, exact_p, passes


class ReleaseTests(unittest.TestCase):
    def test_grounding_veto(self):
        self.assertEqual(passes([5, 0], 4), 0)
        self.assertEqual(passes([4, 1], 4), 1)

    def test_exact(self):
        self.assertEqual(exact_p(0, 0), 1)
        self.assertEqual(exact_p(4, 0), .125)
        self.assertEqual(exact_p(7, 2), exact_p(2, 7))

    def test_snapshot(self):
        result = report(list(load(ROOT/'pairs.csv')), 4)
        self.assertEqual(result['decision'], 'HOLD')
        self.assertEqual(result['overall']['wins'], 51)
        self.assertEqual(result['overall']['losses'], 27)
        self.assertEqual(result['intents']['Policy lookup']['losses'], 15)

    def test_empty(self):
        with self.assertRaises(ValueError):
            report([], 4)
