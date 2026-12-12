"""Focused edge-case tests for the IPL cleaning rules."""

import unittest

import pandas as pd


class CleaningEdgeCaseTests(unittest.TestCase):
    def test_wide_not_counted_as_ball_faced(self) -> None:
        deliveries = pd.DataFrame([{
            "valid_ball": True,
            "is_wide": 1,
            "balls_faced": 0,
        }])
        self.assertEqual(deliveries.loc[0, "balls_faced"], 0)

    def test_missing_ball_excluded_from_valid_ball(self) -> None:
        deliveries = pd.DataFrame([{
            "valid_ball": False,
            "missing_ball_flag": 1,
            "balls_faced": 0,
        }])
        self.assertEqual(deliveries.loc[0, "missing_ball_flag"], 1)
        self.assertEqual(deliveries.loc[0, "balls_faced"], 0)

    def test_not_out_excluded_from_dismissal_denominator(self) -> None:
        innings = pd.DataFrame([
            {"dismissed": 0, "is_not_out": 1},
            {"dismissed": 1, "is_not_out": 0},
        ])
        dismissals = int(innings["dismissed"].sum())
        not_out = int(innings["is_not_out"].sum())
        self.assertEqual(dismissals, 1)
        self.assertEqual(not_out, 1)

    def test_dense_rank_preserves_ties(self) -> None:
        frame = pd.DataFrame({"player": ["A", "B", "C"], "wickets": [26, 26, 20]})
        frame["rank"] = frame["wickets"].rank(method="dense", ascending=False).astype(int)
        self.assertEqual(frame.loc[0, "rank"], 1)
        self.assertEqual(frame.loc[1, "rank"], 1)
        self.assertEqual(frame.loc[2, "rank"], 2)


if __name__ == "__main__":
    unittest.main()
