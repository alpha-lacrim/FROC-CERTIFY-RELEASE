import unittest

from verify import rates


class CountTests(unittest.TestCase):
    def test_denominators(self):
        self.assertEqual(rates(3, 4, 2, 8), (0.75, 0.25))

    def test_zero_hits(self):
        self.assertEqual(rates(0, 3, 0, 1), (0, 0))

    def test_invalid_or_undefined(self):
        for args in [(0, 0, 0, 1), (1, 1, 0, 0), (2, 1, 0, 1),
                     (1, 1, -1, 1), (True, 1, 1, 1)]:
            with self.subTest(args=args), self.assertRaises(ValueError):
                rates(*args)
