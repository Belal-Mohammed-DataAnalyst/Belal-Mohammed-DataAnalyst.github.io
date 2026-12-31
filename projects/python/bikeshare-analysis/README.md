# Bikeshare Usage Analysis

**Business question:** How do hourly ride volumes vary by time of day, working-day status, and weather conditions?

## Dataset

The project uses the UCI Bike Sharing hourly dataset (17,379 observations from 2011–2012). It includes ride counts split between casual and registered users plus calendar and weather fields.

- Source: [UCI Bike Sharing Dataset](https://archive.ics.uci.edu/dataset/275/bike+sharing+dataset)
- Download: [UCI dataset ZIP](https://archive.ics.uci.edu/static/public/275/bike+sharing+dataset.zip)
- Raw data is downloaded locally and is not committed to this repository.

## Run

From this directory, install shared Python dependencies and run:

```powershell
python -m pip install -r ..\requirements.txt
python .\analyze.py --download-uci
```

Or provide a local `hour.csv`:

```powershell
python .\analyze.py --hourly-csv .\data\raw\hour.csv
```

The analysis validates the count identities and hourly keys, then writes an aggregate JSON summary, an hourly CSV, and a chart to `artifacts/`. The chart can be used as a portfolio image after results are reviewed.

## Interpretation

The project compares observed ridership by hour and operating conditions. These are descriptive associations, not causal estimates of weather or calendar effects.

