import unittest

from text import slugify


class SlugifyTest(unittest.TestCase):
    def test_single_space_becomes_a_dash(self):
        self.assertEqual(slugify("Hello World"), "hello-world")


if __name__ == "__main__":
    unittest.main()
