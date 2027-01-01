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
python -m pip install pandas numpy matplotlib
python .\analyze.py --download-uci
```

Or provide a local `hour.csv`:

```powershell
python .\analyze.py --hourly-csv .\data\raw\hour.csv
```

Run the focused tests with `python -m unittest discover -p "test_*.py"`.

The analysis validates the count identities and hourly keys, then writes an aggregate JSON summary, an hourly CSV, and a chart to `artifacts/`. The chart can be used as a portfolio image after results are reviewed.

## Initial findings

Running the analysis on the full UCI hourly file produced 17,379 observations and 3,292,679 rides. The highest average hourly demand was at 17:00; 18.83% of rides were from casual users. Average hourly rides were 193.21 on working days and 181.41 on non-working days in this dataset.

![Average bikeshare rides by hour](artifacts/hourly_demand.png)

## Interpretation

The project compares observed ridership by hour and operating conditions, including weather categories in `summary.json`. These are descriptive associations, not causal estimates of weather or calendar effects.

