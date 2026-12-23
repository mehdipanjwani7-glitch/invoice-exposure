"""Guard the link between analyses without combining their denominators."""

import unittest
from collections import Counter
from links import join


class LinkedViews(unittest.TestCase):
    def test_matching_records(self):
        links = join()
        self.assertEqual(len(links), 5264)
        self.assertEqual(Counter(Counter(links.values()).values()), {2: 2596, 1: 72})

    def test_cases(self):
        links = join()
        for rid in ("105997", "112571"):
            self.assertEqual(links[rid], "00496634")
        self.assertNotIn("116557", links)
