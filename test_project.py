import unittest
import pandas as pd
import numpy as np
import train as t

s = pd.read_csv("scores.csv", index_col=0)


class Checks(unittest.TestCase):
    def test_results(self):
        self.assertTrue(s.index.is_unique and not s.empty)

    def test_empty_keys(self):
        with self.assertRaises(ValueError):
            t.unique(pd.Series([], dtype=int))

    def test_duplicate_keys(self):
        with self.assertRaises(ValueError):
            t.unique(pd.Series([1, 1]))

    def test_missing_keys(self):
        with self.assertRaises(ValueError):
            t.unique(pd.Series([np.nan]))

    def test_infinite_values(self):
        with self.assertRaises(ValueError):
            t.finite(np.array([np.inf]))

    def test_coverage_file(self):
        self.assertTrue(not pd.read_csv("coverage.csv").empty)

    def test_valid_rates(self):
        self.assertTrue(s.iloc[:,-1].dropna().ge(0).all())

    def test_summit_code(self):
        self.assertTrue(t.peak()=="EVER")

    def test_trip_count(self):
        self.assertTrue(s.trips.sum()==2347)

    def test_success_count(self):
        self.assertTrue(s.successes.sum()==1490)

    def test_rate_bounds(self):
        self.assertTrue(s.rate.between(0,1).all())

    def test_rate_formula(self):
        self.assertTrue(np.allclose(s.rate,s.successes/s.trips))

    def test_season_totals(self):
        self.assertTrue(pd.read_csv("seasons.csv").trips.sum()==2347)

    def test_oxygen_groups(self):
        self.assertTrue(pd.read_csv("oxygen.csv").trips.sum()==2347)

    def test_distinct_trip_years(self):
        self.assertTrue(not t.expeditions().duplicated(["expid","year"]).any())

    def test_missing_rosters(self):
        self.assertTrue(pd.read_csv("coverage.csv").missing_rosters.sum()>0)

    def test_decade_ordering(self):
        self.assertTrue(s.index.is_monotonic_increasing)
