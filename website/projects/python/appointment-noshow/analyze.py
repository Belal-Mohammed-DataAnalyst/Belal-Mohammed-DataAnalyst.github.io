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
import numpy as np
import pandas as pd


REQUIRED_COLUMNS = {
    "AppointmentID",
    "ScheduledDay",
    "AppointmentDay",
    "Age",
    "SMS_received",
    "No-show",
}
KAGGLE_DATASET_URL = (
    "https://www.kaggle.com/api/v1/datasets/download/"
    "joniarroba/noshowappointments"
)


def download_dataset(raw_dir: Path) -> Path:
    raw_dir.mkdir(parents=True, exist_ok=True)
    target = raw_dir / "KaggleV2-May-2016.csv"
    with urlopen(KAGGLE_DATASET_URL, timeout=60) as response:
        archive_bytes = response.read()
    with ZipFile(BytesIO(archive_bytes)) as archive:
        member = next(
            (
                name
                for name in archive.namelist()
                if Path(name).name == target.name
            ),
            None,
        )
        if member is None:
            raise ValueError("The Kaggle archive does not contain the expected CSV.")
        target.write_bytes(archive.read(member))
    return target


def prepare_appointments(raw: pd.DataFrame) -> tuple[pd.DataFrame, dict[str, int]]:
    missing = REQUIRED_COLUMNS - set(raw.columns)
    if missing:
        raise ValueError(f"Missing required columns: {', '.join(sorted(missing))}")
    if raw.empty:
        raise ValueError("The appointment dataset is empty.")

    clean = raw.copy()
    if clean["AppointmentID"].isna().any():
        raise ValueError("AppointmentID contains missing values.")
    duplicate_count = int(clean["AppointmentID"].duplicated().sum())
    if duplicate_count:
        raise ValueError(f"Found {duplicate_count} duplicate appointment IDs.")

    outcome = clean["No-show"].astype("string").str.strip().str.lower()
    invalid_outcomes = ~outcome.isin({"yes", "no"})
    if invalid_outcomes.any():
        raise ValueError("No-show must contain only Yes/No values.")
    clean["no_show"] = outcome.eq("yes")

    clean["Age"] = pd.to_numeric(clean["Age"], errors="coerce")
    clean["SMS_received"] = pd.to_numeric(
        clean["SMS_received"], errors="coerce"
    )
    if clean["Age"].isna().any() or clean["SMS_received"].isna().any():
        raise ValueError("Age and SMS_received must be populated numeric fields.")
    if not clean["SMS_received"].isin({0, 1}).all():
        raise ValueError("SMS_received must contain only 0/1 values.")

    scheduled = pd.to_datetime(clean["ScheduledDay"], errors="coerce", utc=True)
    appointment = pd.to_datetime(
        clean["AppointmentDay"], errors="coerce", utc=True
    )
    if scheduled.isna().any() or appointment.isna().any():
        raise ValueError("ScheduledDay or AppointmentDay contains an invalid date.")
    clean["scheduled_date"] = scheduled.dt.tz_convert(None).dt.normalize()
    clean["appointment_date"] = appointment.dt.tz_convert(None).dt.normalize()
    clean["lead_days"] = (
        clean["appointment_date"] - clean["scheduled_date"]
    ).dt.days

    invalid_age = clean["Age"] < 0
    negative_lead = clean["lead_days"] < 0
    quality = {
        "input_rows": int(len(clean)),
        "negative_age_rows_excluded": int(invalid_age.sum()),
        "negative_lead_time_rows_excluded": int(negative_lead.sum()),
    }
    clean = clean.loc[~invalid_age & ~negative_lead].copy()
    if clean.empty:
        raise ValueError("No valid appointment rows remain after quality checks.")

    clean["sms_received"] = clean["SMS_received"].astype(bool)
    clean["lead_time_band"] = pd.cut(
        clean["lead_days"],
        bins=[-1, 0, 2, 7, 14, 30, np.inf],
        labels=["Same day", "1-2 days", "3-7 days", "8-14 days", "15-30 days", "31+ days"],
        right=True,
    )
    clean["age_band"] = pd.cut(
        clean["Age"],
        bins=[0, 18, 30, 45, 60, 75, np.inf],
        labels=["0-17", "18-29", "30-44", "45-59", "60-74", "75+"],
        right=False,
    )
    clean["weekday"] = clean["appointment_date"].dt.day_name()
    return clean, quality


def rate_table(data: pd.DataFrame, group_column: str) -> pd.DataFrame:
    return (
        data.groupby(group_column, observed=True, dropna=False)["no_show"]
        .agg(appointments="size", no_shows="sum", no_show_rate="mean")
        .reset_index()
        .sort_values(group_column)
    )


def build_summary(
    data: pd.DataFrame, quality: dict[str, int]
) -> dict[str, object]:
    return {
        **quality,
        "valid_rows": int(len(data)),
        "no_show_count": int(data["no_show"].sum()),
        "no_show_rate_pct": round(float(data["no_show"].mean() * 100), 2),
        "unique_appointment_dates": int(data["appointment_date"].nunique()),
    }


def write_artifacts(
    data: pd.DataFrame, quality: dict[str, int], output_dir: Path
) -> dict[str, object]:
    output_dir.mkdir(parents=True, exist_ok=True)
    summary = build_summary(data, quality)
    (output_dir / "summary.json").write_text(
        json.dumps(summary, indent=2) + "\n",
        encoding="utf-8",
    )

    rate_table(data, "lead_time_band").to_csv(
        output_dir / "no_show_by_lead_time.csv", index=False
    )
    rate_table(data, "sms_received").to_csv(
        output_dir / "no_show_by_sms.csv", index=False
    )
    rate_table(data, "weekday").to_csv(
        output_dir / "no_show_by_weekday.csv", index=False
    )

    chart_data = rate_table(data, "lead_time_band").dropna(
        subset=["lead_time_band"]
    )
    figure, axis = plt.subplots(figsize=(10, 5), facecolor="#ffffff")
    axis.set_facecolor("#ffffff")
    axis.bar(
        chart_data["lead_time_band"].astype(str),
        chart_data["no_show_rate"] * 100,
        color="#d94644",
    )
    axis.set(
        title="Observed appointment no-show rate by scheduling lead time",
        xlabel="Days between scheduling and appointment",
        ylabel="No-show rate (%)",
    )
    axis.tick_params(axis="x", rotation=20)
    axis.grid(axis="y", alpha=0.25)
    figure.tight_layout()
    figure.savefig(
        output_dir / "no_show_by_lead_time.png", dpi=160, facecolor="#ffffff"
    )
    plt.close(figure)
    return summary


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--input", type=Path)
    parser.add_argument("--download-kaggle", action="store_true")
    parser.add_argument(
        "--output-dir",
        type=Path,
        default=Path(__file__).resolve().parent / "artifacts",
    )
    args = parser.parse_args()

    if args.download_kaggle == (args.input is not None):
        parser.error("Provide exactly one of --input or --download-kaggle.")
    input_path = (
        download_dataset(Path(__file__).resolve().parent / "data" / "raw")
        if args.download_kaggle
        else args.input
    )
    raw = pd.read_csv(input_path)
    prepared, quality = prepare_appointments(raw)
    summary = write_artifacts(prepared, quality, args.output_dir)
    print(json.dumps(summary, indent=2))


if __name__ == "__main__":
    main()
