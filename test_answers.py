import unittest
from check_answers import check


class AnswerTests(unittest.TestCase):
    def test_numeric_boundary(self):
        self.assertFalse(check("130 days", ["30 days"], [])["passed"])

    def test_forbidden(self):
        self.assertFalse(check("Always free", ["free"], ["always free"])["passed"])

    def test_case_insensitive(self):
        self.assertTrue(check("Photo ID", ["photo id"], [])["passed"])
