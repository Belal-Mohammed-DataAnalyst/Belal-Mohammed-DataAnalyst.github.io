# Medical Appointment No-Show Analysis

**Business question:** How does the observed no-show rate vary with appointment lead time, age band, weekday, and SMS reminder status?

## Dataset

Download `KaggleV2-May-2016.csv` from [Medical Appointment No Shows on Kaggle](https://www.kaggle.com/datasets/joniarroba/noshowappointments) and place it at `data/raw/KaggleV2-May-2016.csv`. The dataset is not redistributed here; check the source page's current terms before reusing it.

The analysis publishes only aggregate counts and rates. It excludes patient and appointment identifiers from report outputs. SMS and lead-time differences are observational and must not be presented as causal effects.

## Run

```powershell
python -m pip install -r ..\requirements.txt
python .\analyze.py --input .\data\raw\KaggleV2-May-2016.csv
```

The script validates required fields, duplicate appointment IDs, dates, ages, and outcome labels. It writes aggregate tables and a chart under `artifacts/`.

## Limitations

This is a historical, single-city dataset. It cannot establish why an individual missed an appointment, and it should not be used to make decisions about individual patients.

