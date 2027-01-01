import unittest

import pandas as pd

from analyze import summarize, validate_hourly_data


def sample_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "dteday": ["2011-01-01", "2011-01-01", "2011-01-02"],
            "hr": [8, 9, 8],
            "workingday": [0, 0, 1],
            "weathersit": [1, 1, 2],
            "casual": [2, 1, 4],
            "registered": [8, 4, 6],
            "cnt": [10, 5, 10],
        }
    )


class BikeShareAnalysisTests(unittest.TestCase):
    def test_summary_and_hourly_aggregation(self) -> None:
        summary, hourly = summarize(sample_data())

        self.assertEqual(summary["record_count"], 3)
        self.assertEqual(summary["total_rides"], 25)
        self.assertEqual(summary["peak_average_demand_hour"], 8)
        self.assertEqual(summary["casual_ride_share_pct"], 28.0)
        self.assertEqual(hourly.loc[hourly["hr"] == 8, "total_rides"].item(), 20)

    def test_rejects_inconsistent_total(self) -> None:
        data = sample_data()
        data.loc[0, "cnt"] = 99

        with self.assertRaisesRegex(ValueError, "casual \\+ registered"):
            validate_hourly_data(data)

    def test_rejects_duplicate_date_hour_key(self) -> None:
        data = sample_data()
        data.loc[2, "dteday"] = "2011-01-01"

        with self.assertRaisesRegex(ValueError, "Duplicate"):
            validate_hourly_data(data)


if __name__ == "__main__":
    unittest.main()
