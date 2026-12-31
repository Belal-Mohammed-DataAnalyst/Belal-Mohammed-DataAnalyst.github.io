import unittest

import pandas as pd

from analyze import prepare_appointments, rate_table


def sample_data() -> pd.DataFrame:
    return pd.DataFrame(
        {
            "AppointmentID": [1, 2, 3],
            "ScheduledDay": [
                "2016-04-29T18:38:08Z",
                "2016-04-29T18:38:08Z",
                "2016-05-02T09:00:00Z",
            ],
            "AppointmentDay": [
                "2016-04-29T00:00:00Z",
                "2016-05-06T00:00:00Z",
                "2016-05-01T00:00:00Z",
            ],
            "Age": [25, 40, 60],
            "SMS_received": [0, 1, 1],
            "No-show": ["No", "Yes", "No"],
        }
    )


class AppointmentAnalysisTests(unittest.TestCase):
    def test_preparation_excludes_negative_lead_time(self) -> None:
        prepared, quality = prepare_appointments(sample_data())

        self.assertEqual(quality["input_rows"], 3)
        self.assertEqual(quality["negative_lead_time_rows_excluded"], 1)
        self.assertEqual(len(prepared), 2)
        self.assertEqual(prepared["lead_days"].tolist(), [0, 7])
        self.assertEqual(prepared["no_show"].tolist(), [False, True])

    def test_rate_table_reports_aggregate_denominator(self) -> None:
        prepared, _ = prepare_appointments(sample_data())
        by_sms = rate_table(prepared, "sms_received").set_index("sms_received")

        self.assertEqual(by_sms.loc[False, "appointments"], 1)
        self.assertEqual(by_sms.loc[True, "no_shows"], 1)
        self.assertEqual(by_sms.loc[True, "no_show_rate"], 1.0)

    def test_rejects_duplicate_appointment_ids(self) -> None:
        data = sample_data()
        data.loc[2, "AppointmentID"] = 1

        with self.assertRaisesRegex(ValueError, "duplicate appointment IDs"):
            prepare_appointments(data)

    def test_rejects_unknown_outcome_label(self) -> None:
        data = sample_data()
        data.loc[0, "No-show"] = "Unknown"

        with self.assertRaisesRegex(ValueError, "only Yes/No"):
            prepare_appointments(data)


if __name__ == "__main__":
    unittest.main()
