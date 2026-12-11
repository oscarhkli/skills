import unittest

from checkout import checkout


class CheckoutTest(unittest.TestCase):
    def test_checkout_applies_the_tier_discount_to_the_cart_total(self):
        self.assertEqual(checkout([(100, 2)], "silver"), {"total": 180})


if __name__ == "__main__":
    unittest.main()
