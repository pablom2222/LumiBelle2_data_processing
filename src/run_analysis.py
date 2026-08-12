"""
run_analysis.py
Main processing entry point, called from main.py. Reads/tags/aggregates
ROOT files per channel, then prints stats and/or plots per plot_specs.

Reload = False means the current aggregate is used and the ROOT files
are not cycled through
"""

import pandas as pd
import matplotlib
matplotlib.use('Agg')

from root_reader import load_file, extract_date
from stable_window_finder import find_stable_windows
from response import compute_response
from aggregate import save_daily, append_to_aggregate, print_aggregate_summary, _get_aggregate_path
from plot_analysis import load_aggregate, plot_analysis, DEFAULT_TITLE_FONTSIZE
from aggregate import wipe_daily, aggregate_contains_date
from plot_config import STYLE

# Set False to not reprocess ROOT files into the aggregate. False just loads existing aggregate for stats/plotting
RELOAD = False

def print_stats(df_agg, channel=None):
    if df_agg is None:
        return

    dates      = df_agg["source_date"].unique()
    date_start = dates[0]
    date_end   = dates[-1]

    n_stable   = df_agg[["t_start", "t_end"]].dropna().drop_duplicates().shape[0]

    stable_pairs            = df_agg[["t_start", "t_end"]].dropna().drop_duplicates().copy()
    stable_pairs["t_start"] = pd.to_datetime(stable_pairs["t_start"])
    stable_pairs["t_end"]   = pd.to_datetime(stable_pairs["t_end"])
    total_stable_h          = (stable_pairs["t_end"] - stable_pairs["t_start"]).dt.total_seconds().sum() / 3600

    df_stable     = df_agg[df_agg["is_stable"] == True]
    mean_response = df_stable["response"].mean()
    std_response  = df_stable["response"].std()

    all_dates     = pd.date_range(date_start, date_end, freq="D").strftime("%Y-%m-%d")
    missing_dates = [d for d in all_dates if d not in dates]

    title = f"── Analysis Summary (CH{channel}) " if channel is not None else "── Analysis Summary "
    print(title + "─" * max(1, 68 - len(title)))
    print(f"  Date range       : {date_start} → {date_end}")
    print(f"  Files processed  : {len(dates)}")
    print(f"  Stable windows   : {n_stable}")
    print(f"  Total stable time: {total_stable_h:.1f} hours")
    print(f"  Mean response    : {mean_response:.4f} ± {std_response:.4f}")
    if missing_dates:
        print(f"  Days missing     : {len(missing_dates)} {missing_dates}")


def run(
    file_path,
    daily_dir,
    aggregate_dir,
    channels,
    wipe_aggregate,
    do_plot_analysis,
    print_stats_flag,
    verbose,
    save,
    wipe_daily_flag,
    reload,
    plot_specs=None,
    plots_dir=".",
):
    if isinstance(channels, int):
        channels = [channels]

    if reload:
        for channel in channels:
            daily_dir.mkdir(parents=True, exist_ok=True)
            aggregate_dir.mkdir(parents=True, exist_ok=True)

            if wipe_aggregate:
                agg_file = _get_aggregate_path(aggregate_dir, channel)
                if agg_file.exists():
                    agg_file.unlink()
                    print(f"Cleared {agg_file.name}")

            if wipe_daily_flag:
                wipe_daily(daily_dir)

            root_files = sorted(file_path.glob("*.root"))
            print(f"Found {len(root_files)} ROOT file(s) in {file_path}")
            print(f"Channel: {channel}\n")

            for fp in root_files:
                date_str = extract_date(fp)
                print("")
                print(date_str)
                if aggregate_contains_date(date_str, aggregate_dir, channel):
                    print(f"{date_str} day already in aggregate")
                    continue

                try:
                    df, date_str = load_file(fp, channel)
                except (OSError, Exception) as e:
                    print(f"ERROR reading {fp.name}: {e}")
                    print(f"Skipping {date_str}")
                    continue

                df_tagged, _windows = find_stable_windows(df, print_windows=False)
                df_tagged = compute_response(df_tagged)
                df_tagged["source_date"] = date_str

                if verbose:
                    n_stable = df_tagged["is_stable"].sum()
                    mean_response = df_tagged["response"].mean()
                    print("")
                    print(
                        f"{date_str} | "
                        f"Rows: {len(df_tagged)} | "
                        f"Stable rows: {n_stable} | "
                        f"Mean response: {mean_response:.4f}"
                    )

                save_daily(df_tagged, date_str, daily_dir, save)
                append_to_aggregate(df_tagged, date_str, aggregate_dir, channel)

            print("\n── Aggregate summary:")
            print_aggregate_summary(aggregate_dir, channel)
            print(f"Channel used: {channel}")

    if print_stats_flag:
        for channel in channels:
            df_agg = load_aggregate(aggregate_dir=aggregate_dir, channel=channel)
            print_stats(df_agg, channel=channel)

    if do_plot_analysis and plot_specs:
        for entry in plot_specs:
            print(f"\n### Plotting: {entry['save_name']} ###")
            style = {**STYLE, **entry.get("style", {})}
            plot_analysis(
                entry["specs"],
                aggregate_dir,
                plot_name=entry["save_name"],
                show_legend=entry.get("show_legend", False),
                start_date=entry.get("start_date"),
                end_date=entry.get("end_date"),
                x_start=entry.get("x_start"),
                x_end=entry.get("x_end"),
                shade_windows=entry.get("shade_windows", True),
                plot_drift=entry.get("plot_drift", True),
                plots_dir=plots_dir,
                title=entry.get("title"),
                title_fontsize=entry.get("title_fontsize", DEFAULT_TITLE_FONTSIZE),
                **style,
            )