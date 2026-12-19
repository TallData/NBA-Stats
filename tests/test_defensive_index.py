import unittest

import numpy as np
import pandas as pd

from scripts.defensive_index import WEIGHTS, percentile, shot_rates


class DefenseTest(unittest.TestCase):
    def test_tied_rates(self):
        self.assertEqual(percentile(pd.Series([1, 1, 2])).tolist(), [25, 25, 100])

    def test_rim_not_counted_twice(self):
        # Ten shots per game, including five at the rim. Entire FG gap is at rim.
        shots = pd.DataFrame(dict(gp=[20], shots_defended=[10], rim_attempts_defended=[5],
                                  normal_fg_pct=[.5], opp_fg_pct=[.45],
                                  rim_normal_fg_pct=[.6], rim_fg_pct_allowed=[.5]))
        out = shot_rates(shots)
        self.assertAlmostEqual(out.suppression.iloc[0], 0)
        self.assertAlmostEqual(out.rim.iloc[0], .05)
        self.assertTrue(shot_rates(shots.assign(rim_attempts_defended=0)).empty)

    def test_snapshot(self):
        data = pd.read_csv("outputs/defense/ratings.csv")
        self.assertEqual(len(data), 1252)
        self.assertFalse(data.duplicated(["season", "player_id"]).any())
        np.testing.assert_allclose(data.tdi, data[list(WEIGHTS)].dot(pd.Series(WEIGHTS)), atol=1e-5)
        validation = pd.read_csv("outputs/defense/validation.csv")
        scored = validation[validation.variant == "tdi"]
        self.assertTrue(scored.same_year_rho.isna().all())
        self.assertEqual(scored.returning.sum(), 1120)
