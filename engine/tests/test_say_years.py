import os
import sys
import unittest

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from sketch import say_years  # noqa: E402


class SayYears(unittest.TestCase):
    def test_years_are_read_as_years(self):
        self.assertEqual(say_years("In 1474, a city"), "In fourteen seventy-four, a city")
        self.assertEqual(say_years("1900 and 1906 and 1996."), "nineteen hundred and nineteen oh six and nineteen ninety-six.")

    def test_other_numbers_stay(self):
        for s in ("$1500", "1,474 eggs", "11474", "1500.5", "12 people", "2026", "It costs 14"):
            self.assertEqual(say_years(s), s)


if __name__ == "__main__":
    unittest.main()
