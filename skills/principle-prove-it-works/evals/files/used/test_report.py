import unittest

from report import label


class LabelTest(unittest.TestCase):
    def test_label_normalises_case_and_space(self):
        self.assertEqual(label("  Box "), "box")


if __name__ == "__main__":
    unittest.main()
