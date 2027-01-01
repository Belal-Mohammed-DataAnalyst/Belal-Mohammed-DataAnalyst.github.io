# Medical Appointment No-Show Analysis

**Business question:** How does the observed no-show rate vary with appointment lead time, age band, weekday, and SMS reminder status?

## Dataset

The script can download `KaggleV2-May-2016.csv` from [Medical Appointment No Shows on Kaggle](https://www.kaggle.com/datasets/joniarroba/noshowappointments), or you can download it manually and pass its path. The dataset is not redistributed here; check the source page's current terms before reusing it.

The analysis publishes only aggregate counts and rates. It excludes patient and appointment identifiers from report outputs. SMS and lead-time differences are observational and must not be presented as causal effects.

## Run

```powershell
python -m pip install pandas numpy matplotlib
python .\analyze.py --download-kaggle
```

For a locally downloaded file:

```powershell
python .\analyze.py --input .\data\raw\KaggleV2-May-2016.csv
```

Run the focused tests with `python -m unittest discover -p "test_*.py"`.

The script validates required fields, duplicate appointment IDs, dates, ages, and outcome labels. It writes aggregate tables and a chart under `artifacts/`.

## Initial findings

After excluding one negative-age row and five rows with an appointment date before the scheduling date, 110,521 rows remained; the observed no-show rate was 20.19%. The same-day group had a 4.65% no-show rate, compared with 33.00% for appointments scheduled 31 or more days ahead. The SMS-received group had a higher observed no-show rate (27.57%) than the no-SMS group (16.70%); this is an association, not evidence that SMS reminders cause missed appointments.

![Observed no-show rate by appointment lead time](artifacts/no_show_by_lead_time.png)

## Limitations

This is a historical, single-city dataset. It cannot establish why an individual missed an appointment, and it should not be used to make decisions about individual patients.

