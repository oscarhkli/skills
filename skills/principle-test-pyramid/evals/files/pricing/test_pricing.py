import unittest

from pricing import discount


class DiscountTest(unittest.TestCase):
    def test_silver_takes_ten_percent(self):
        self.assertEqual(discount(200, "silver"), 180)


if __name__ == "__main__":
    unittest.main()
