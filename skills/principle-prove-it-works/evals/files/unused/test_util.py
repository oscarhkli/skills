import unittest

from util import helper, keep


class UtilTest(unittest.TestCase):
    def test_helper_strips_and_lowercases(self):
        self.assertEqual(helper("  Box "), "box")

    def test_keep_uppercases(self):
        self.assertEqual(keep("box"), "BOX")


if __name__ == "__main__":
    unittest.main()
