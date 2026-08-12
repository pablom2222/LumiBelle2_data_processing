"""
aggregate.py
Reads/writes per-channel aggregate CSVs (aggregated_ch{channel}.csv) and
per-day CSVs - append, duplicate-date checks, summaries, and cleanup.
"""

import pandas as pd
from pathlib import Path

def _get_aggregate_path(aggregate_dir, channel):
    return Path(aggregate_dir) / f"aggregated_ch{channel}.csv"

def save_daily(df_tagged, date_str, daily_dir, save=True):
    path = daily_dir / f"{date_str}.csv"

    if not save:
        return
    print(f"   Saving {date_str} daily CSV...")
    if path.exists():
        print(f"   {date_str} daily CSV already exists")
        return

    df_tagged.to_csv(path)
    print(f"   Saved daily CSV to: {path}")

def aggregate_contains_date(date_str, aggregate_dir, channel):

    path = _get_aggregate_path(aggregate_dir, channel)

    if not path.exists():
        return False

    df = pd.read_csv(
        path,
        usecols=["source_date"],
        low_memory=False
    )
    return date_str in df["source_date"].values

def append_to_aggregate(df_tagged, date_str, aggregate_dir, channel):
    path = _get_aggregate_path(aggregate_dir, channel)

    if aggregate_contains_date(date_str, aggregate_dir, channel):
        print(f"   {date_str} already in aggregate")
        return

    if path.exists():
        existing = pd.read_csv(path, index_col="timestamp", parse_dates=True, low_memory=False)
        existing.index = pd.to_datetime(existing.index, format="mixed", utc=True)
        print(f"   Saving {date_str} to aggregate...")

        combined = pd.concat([existing, df_tagged]).sort_index()
    else:
        combined = df_tagged.sort_index()

    combined.to_csv(path)
    print(f"   Appended {date_str} to aggregate ({len(combined)} rows total)")

def print_aggregate_summary(aggregate_dir, channel):
    path = _get_aggregate_path(aggregate_dir, channel)

    if not path.exists():
        print("No aggregate file found.")
        return

    df = pd.read_csv(path, index_col="timestamp", parse_dates=True)
    dates = df["source_date"].unique()

    print(f"Aggregate contains {len(dates)} file(s) from {dates[0]} to {dates[-1]}")

def wipe_daily(daily_dir):
    for f in daily_dir.glob("*.csv"):
        f.unlink()
    print("Cleared daily CSVs")



