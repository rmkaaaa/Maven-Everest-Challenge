import unittest
import pandas as pd
import numpy as np
import train as t

s = pd.read_csv("scores.csv", index_col=0)


class Checks(unittest.TestCase):
    def test_results(self):
        self.assertTrue(s.index.is_unique and not s.empty)
