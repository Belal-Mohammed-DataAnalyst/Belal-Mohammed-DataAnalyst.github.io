from __future__ import annotations

import argparse
import json
from io import BytesIO
from pathlib import Path
from urllib.request import urlopen
from zipfile import ZipFile

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd


DATASET_URL = (
    "https://archive.ics.uci.edu/static/public/275/"
    "bike+sharing+dataset.zip"
)
REQUIRED_COLUMNS = {
    "dteday",
    "hr",
    "workingday",
    "weathersit",
    "casual",
    "registered",
    "cnt",
}


def download_hourly_csv(raw_dir: Path) -> Path:
    raw_dir.mkdir(parents=True, exist_ok=True)
    target = raw_dir / "hour.csv"
    with urlopen(DATASET_URL, timeout=60) as response:
        archive_bytes = response.read()
    with ZipFile(BytesIO(archive_bytes)) as archive:
        member = next(
            (name for name in archive.namelist() if Path(name).name == "hour.csv"),
            None,
        )
        if member is None:
            raise ValueError("The UCI archive does not contain hour.csv.")
        target.write_bytes(archive.read(member))
    return target


def validate_hourly_data(hourly: pd.DataFrame) -> pd.DataFrame:
    missing = REQUIRED_COLUMNS - set(hourly.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if hourly.empty:
        raise ValueError("The hourly dataset is empty.")

    clean = hourly.copy()
    clean["dteday"] = pd.to_datetime(clean["dteday"], errors="raise")
    for column in ("hr", "workingday", "weathersit", "casual", "registered", "cnt"):
        clean[column] = pd.to_numeric(clean[column], errors="raise")

    if clean[["casual", "registered", "cnt"]].isna().any().any():
        raise ValueError("Ride-count columns contain missing values.")
    if (clean[["casual", "registered", "cnt"]] < 0).any().any():
        raise ValueError("Ride counts cannot be negative.")
    if not clean["hr"].between(0, 23).all():
        raise ValueError("Hour values must be between 0 and 23.")
    if not clean["cnt"].eq(clean["casual"] + clean["registered"]).all():
        raise ValueError("cnt must equal casual + registered for every row.")
    if clean.duplicated(["dteday", "hr"]).any():
        raise ValueError("Duplicate date/hour keys were found.")

    return clean


def summarize(hourly: pd.DataFrame) -> tuple[dict[str, object], pd.DataFrame]:
    clean = validate_hourly_data(hourly)
    hourly_demand = (
        clean.groupby("hr", as_index=False)
        .agg(
            total_rides=("cnt", "sum"),
            average_rides=("cnt", "mean"),
            casual_rides=("casual", "sum"),
            registered_rides=("registered", "sum"),
            observations=("cnt", "size"),
        )
        .sort_values("hr")
    )
    working_day_average = (
        clean.groupby("workingday")["cnt"].mean().round(2).to_dict()
    )
    weather_average = clean.groupby("weathersit")["cnt"].mean().round(2).to_dict()
    total_rides = int(clean["cnt"].sum())
    casual_rides = int(clean["casual"].sum())
    summary: dict[str, object] = {
        "record_count": int(len(clean)),
        "date_start": clean["dteday"].min().date().isoformat(),
        "date_end": clean["dteday"].max().date().isoformat(),
        "total_rides": total_rides,
        "average_rides_per_hour": round(float(clean["cnt"].mean()), 2),
        "peak_average_demand_hour": int(
            hourly_demand.loc[hourly_demand["average_rides"].idxmax(), "hr"]
        ),
        "casual_ride_share_pct": round(
            casual_rides / total_rides * 100, 2
        )
        if total_rides
        else 0.0,
        "average_rides_by_workingday_flag": {
            str(int(key)): float(value)
            for key, value in working_day_average.items()
        },
        "average_rides_by_weather_situation": {
            str(int(key)): float(value)
            for key, value in weather_average.items()
        },
    }
    return summary, hourly_demand


def write_artifacts(
    summary: dict[str, object],
    hourly_demand: pd.DataFrame,
    output_dir: Path,
) -> None:
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )
    hourly_demand.to_csv(output_dir / "hourly_demand.csv", index=False)

    figure, axis = plt.subplots(figsize=(10, 5), facecolor="#ffffff")
    axis.set_facecolor("#ffffff")
    axis.plot(
        hourly_demand["hr"],
        hourly_demand["average_rides"],
        marker="o",
        color="#d94644",
    )
    axis.set(
        title="Average bikeshare rides by hour",
        xlabel="Hour of day",
        ylabel="Average rides per recorded hour",
        xticks=range(0, 24, 2),
    )
    axis.grid(axis="y", alpha=0.25)
    figure.tight_layout()
    figure.savefig(output_dir / "hourly_demand.png", dpi=160, facecolor="#ffffff")
    plt.close(figure)


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--hourly-csv", type=Path)
    parser.add_argument("--download-uci", action="store_true")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "artifacts",
    )
    args = parser.parse_args()

    if args.download_uci == (args.hourly_csv is not None):
        parser.error("Provide exactly one of --hourly-csv or --download-uci.")

    input_path = (
        download_hourly_csv(Path(__file__).resolve().parent / "data" / "raw")
        if args.download_uci
        else args.hourly_csv
    )
    hourly = pd.read_csv(input_path)
    summary, hourly_demand = summarize(hourly)
    write_artifacts(summary, hourly_demand, args.output_dir)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
