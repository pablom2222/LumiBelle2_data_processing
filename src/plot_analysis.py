"""
plot_analysis.py
Builds multi-subplot figures from aggregated CSVs
Override formatting via plot_config.py's STYLE dict rather than editing this file
"""

import matplotlib.pyplot as plt
import matplotlib.dates as mdates
import pandas as pd
from pathlib import Path
import numpy as np
from scipy.stats import linregress
from scipy.optimize import curve_fit
from matplotlib.lines import Line2D

DEFAULT_TIMEZONE               = "Asia/Tokyo"
DEFAULT_FIGSIZE_WIDTH           = 17
DEFAULT_FIGSIZE_HEIGHT_PER_PLOT = 2.25
DEFAULT_LABEL_FONTSIZE          = 16
DEFAULT_TICK_FONTSIZE           = 14
DEFAULT_SCATTER_SIZE            = 0.5
DEFAULT_SCATTER_ALPHA           = 0.3
DEFAULT_SHADE_ALPHA             = 0.5
DEFAULT_SHADE_COLOR             = "green"
DEFAULT_PLOT_NAME               = "lgads_response_and_ecl"
DEFAULT_LEGEND_FONTSIZE         = 15
DEFAULT_SHOW_LEGEND             = False
DEFAULT_MAX_DAY_LABEL           = 8
DEFAULT_GRID_ALPHA              = 0.2
DEFAULT_DEFAULT_COLOR           = "#3498db"   # fallback color for specs without one
DEFAULT_DATE_FORMAT             = "%Y-%m-%d"
DEFAULT_TITLE_FONTSIZE          = 18

DEFAULT_COLUMN_MAP = {
    "response": "Response\n[TIL/ECL]",
    "ECL": "ECL",
    "TIL": "TIL",
}

# Which columns get stable-window shading by default
DEFAULT_SHADE_COLUMNS = ["ECL", "TIL"]

def load_aggregate(aggregate_dir, channel, timezone=DEFAULT_TIMEZONE):

    path = Path(aggregate_dir) / f"aggregated_ch{channel}.csv"
    if not path.exists():
        print(f"✗ No aggregate: {path}")
        return None

    df = pd.read_csv(path, index_col="timestamp", parse_dates=True, low_memory=False)
    df.index = pd.to_datetime(df.index, format="mixed", utc=True).tz_convert(timezone)

    for col in ("t_start", "t_end"):
        if col in df.columns:
            df[col] = pd.to_datetime(df[col], utc=True, errors="coerce").dt.tz_convert(timezone)

    return df


def filter_by_daterange(df, start_date, end_date, timezone=DEFAULT_TIMEZONE):

    if start_date:
        df = df[df.index >= pd.Timestamp(start_date, tz=timezone)]
    if end_date:
        df = df[df.index <= pd.Timestamp(end_date, tz=timezone)]
    return df


def fit_linear(df_fit, time_col="t", value_col="response"):

    df = df_fit[[time_col, value_col]].dropna().copy()
    df[time_col] = pd.to_datetime(df[time_col])

    if len(df) < 2:
        return np.nan, np.nan, np.nan, np.nan, None, None

    t_day = (df[time_col] - df[time_col].iloc[0]).dt.total_seconds() / 86400
    res = linregress(t_day, df[value_col])

    y_fit = res.intercept + res.slope * t_day

    mean_val = df[value_col].mean()
    slope_pct_day = 100 * res.slope / mean_val
    err_pct_day = 100 * res.stderr / mean_val

    return slope_pct_day, err_pct_day, res.rvalue**2, res.intercept, df[time_col], y_fit


def fit_exponential(df_fit, time_col="t", value_col="response"):

    df = df_fit[[time_col, value_col]].dropna().copy()
    df[time_col] = pd.to_datetime(df[time_col])

    if len(df) < 2:
        return np.nan, np.nan, np.nan, np.nan, None, None

    t_day = (df[time_col] - df[time_col].iloc[0]).dt.total_seconds() / 86400
    y = df[value_col].values

    try:
        y_max = np.max(y)
        y_min = np.min(y)
        a_guess = y_max - y_min
        b_guess = y_min
        tau_guess = (t_day.max() - t_day.min()) / 2

        def exp_model(t, a, tau, b):
            return a * np.exp(-t / tau) + b

        popt, pcov = curve_fit(exp_model, t_day, y,
                               p0=[a_guess, tau_guess, b_guess],
                               maxfev=10000)

        a, tau, b = popt

        y_fit = exp_model(t_day, a, tau, b)
        ss_res = np.sum((y - y_fit) ** 2)
        ss_tot = np.sum((y - np.mean(y)) ** 2)
        r2 = 1 - (ss_res / ss_tot)

        tau_err = np.sqrt(pcov[1, 1])

        return tau, tau_err, r2, b, df[time_col], y_fit

    except Exception as e:
        print(f"    WARNING: Exponential fit failed: {e}")
        return np.nan, np.nan, np.nan, np.nan, None, None


def fit_mean(df_fit, value_col="response"):
    if len(df_fit) == 0:
        return np.nan, np.nan

    mean_val = df_fit[value_col].mean()
    std_val = df_fit[value_col].std()

    return mean_val, std_val

def plot_analysis(
    specs, aggregate_dir,
    start_date=None, end_date=None,
    x_start=None, x_end=None,
    shade_windows=True, plot_drift=True,
    show_legend=DEFAULT_SHOW_LEGEND,
    max_day_label=DEFAULT_MAX_DAY_LABEL,
    plot_name=None,
    title=None,
    title_fontsize=DEFAULT_TITLE_FONTSIZE,
    plots_dir=".",

    timezone=DEFAULT_TIMEZONE,
    figsize_width=DEFAULT_FIGSIZE_WIDTH,
    figsize_height_per_plot=DEFAULT_FIGSIZE_HEIGHT_PER_PLOT,
    label_fontsize=DEFAULT_LABEL_FONTSIZE,
    tick_fontsize=DEFAULT_TICK_FONTSIZE,
    scatter_size=DEFAULT_SCATTER_SIZE,
    scatter_alpha=DEFAULT_SCATTER_ALPHA,
    shade_alpha=DEFAULT_SHADE_ALPHA,
    shade_color=DEFAULT_SHADE_COLOR,
    legend_fontsize=DEFAULT_LEGEND_FONTSIZE,
    grid_alpha=DEFAULT_GRID_ALPHA,
    default_color=DEFAULT_DEFAULT_COLOR,
    date_format=DEFAULT_DATE_FORMAT,
    column_map=None,
    shade_columns=None,
    dpi=150,
):

    column_map = column_map if column_map is not None else DEFAULT_COLUMN_MAP
    shade_columns = shade_columns if shade_columns is not None else DEFAULT_SHADE_COLUMNS
    plot_name = plot_name or DEFAULT_PLOT_NAME

    # Count subplots
    n_plots = sum(len(s["columns"]) for s in specs)

    # Print summary
    print(f"\n{'='*70}")
    print(f"PLOT ANALYSIS: {n_plots} subplot(s)")
    if start_date or end_date:
        print(f"  Data range:    {start_date} to {end_date}")
    if x_start or x_end:
        print(f"  X-axis range:  {x_start} to {x_end}")
    print(f"{'='*70}")

    # Create figure
    fig, axes = plt.subplots(n_plots, 1,
                           figsize=(figsize_width, figsize_height_per_plot * n_plots),
                           sharex=True)
    if n_plots == 1:
        axes = [axes]

    if title:
        fig.suptitle(title, fontsize=title_fontsize)

    ax_idx = 0
    df_for_xaxis = None

    for spec_idx, spec in enumerate(specs):
        ch = spec["channel"]
        label = spec.get("label", f"CH{ch}")
        columns = spec["columns"]
        ylim = spec.get("ylim", None)

        # Load data (FRESH each spec)
        df_full = load_aggregate(aggregate_dir, ch, timezone=timezone)
        if df_full is None:
            continue

        # Store for x-axis range calculation
        if df_for_xaxis is None:
            df_for_xaxis = df_full.copy()

        print(f"  Spec {spec_idx}: CH{ch}")

        # Check if this spec has sections
        has_sections = "sections" in spec

        for col in columns:
            if ax_idx >= len(axes):
                break

            ax = axes[ax_idx]
            col_label = spec.get("column_label", column_map.get(col, col))
            if col_label is False:
                y_label = label
            elif col_label:
                y_label = f"{label}\n{col_label}"
            else:
                y_label = label

            if has_sections:
                all_y_values = []
                legend_handles = []
                legend_labels = []

                for section_idx, section in enumerate(spec["sections"]):
                    sec_start = section.get("start_date")
                    sec_end = section.get("end_date")
                    sec_end_short = sec_end.split('-')[1] + '-' + sec_end.split('-')[2]

                    if not sec_start or not sec_end:
                        print(f"    WARNING: Section {section_idx} missing start_date/end_date")
                        continue

                    response_color = section.get("response_color")
                    mean_color = section.get("mean_color")
                    linear_color = section.get("linear_color")
                    linestyle = section.get("linestyle", "-")

                    fit_linear_flag = section.get("fit_linear", False)
                    fit_exponential_flag = section.get("fit_exponential", False)
                    show_mean_flag = section.get("show_mean", False)

                    df_section = filter_by_daterange(df_full.copy(), sec_start, sec_end, timezone=timezone)
                    df_section_stable = df_section[df_section["is_stable"] == True]

                    print(f"    Section {sec_start} to {sec_end_short}: {len(df_section):6d} rows, {len(df_section_stable):5d} stable")

                    if col == "response":
                        ax.scatter(df_section_stable.index, df_section_stable[col],
                                  s=scatter_size, alpha=scatter_alpha,
                                  color=response_color if response_color else "#cccccc")

                        all_y_values.extend(df_section_stable[col].values)

                        if plot_drift and fit_linear_flag and len(df_section_stable) > 2:
                            df_fit = df_section_stable.groupby("t_start", as_index=False)["response"].mean()
                            df_fit = df_fit.rename(columns={"t_start": "t"})

                            slope_pct, err_pct, r2, _, t, y_fit = fit_linear(df_fit, "t", "response")

                            if np.isfinite(slope_pct):
                                ax.plot(t, y_fit, color=linear_color if linear_color else "#000000",
                                        linewidth=2.5, linestyle=linestyle)

                                handle = Line2D([0], [0], color=linear_color if linear_color else "#000000",
                                                linewidth=2.5, linestyle=linestyle)
                                legend_handles.append(handle)
                                label_text = f"{sec_start} to {sec_end_short}: Linear {slope_pct:+.3f} ± {err_pct:.3f}%/day (R²={r2:.3f})"
                                legend_labels.append(label_text)
                                print(f"      {label_text}")

                        if show_mean_flag and len(df_section_stable) > 0:
                            mean_val, std_val = fit_mean(df_section_stable, "response")

                            ax.axhline(y=mean_val, color=mean_color if mean_color else "#666666",
                                      linewidth=2, linestyle=":", alpha=0.8)

                            handle = Line2D([0], [0], color=mean_color if mean_color else "#666666",
                                          linewidth=2, linestyle=":")
                            legend_handles.append(handle)
                            label_text = f"{sec_start} to {sec_end_short}: Mean {mean_val:.4f}"
                            legend_labels.append(label_text)
                            print(f"      {label_text}")

                        if plot_drift and fit_exponential_flag and len(df_section_stable) > 2:
                            df_fit = df_section_stable.groupby("t_start", as_index=False)["response"].mean()
                            df_fit = df_fit.rename(columns={"t_start": "t"})

                            tau, tau_err, r2, offset, t, y_fit = fit_exponential(df_fit, "t", "response")

                            if np.isfinite(tau):
                                exp_color = section.get("exp_color", linear_color if linear_color else "#000000")
                                ax.plot(t, y_fit, color=exp_color, linewidth=2.5, linestyle=":")

                                handle = Line2D([0], [0], color=exp_color, linewidth=2.5, linestyle=":")
                                legend_handles.append(handle)

                                label_text = f"{sec_start} to {sec_end_short}: Exp τ={tau:.1f}±{tau_err:.1f}d (R²={r2:.3f})"
                                legend_labels.append(label_text)
                                print(f"      {label_text}")

                    else:
                        ax.plot(df_section.index, df_section[col],
                               lw=0.7, color=response_color if response_color else "#cccccc")
                        all_y_values.extend(df_section[col].values)

                        if shade_windows and col in shade_columns and "t_start" in df_section_stable.columns:
                            for t0, t1 in df_section_stable[["t_start", "t_end"]].drop_duplicates().values:
                                t0 = pd.Timestamp(t0)
                                t1 = pd.Timestamp(t1)
                                ax.axvspan(t0, t1, alpha=shade_alpha, color=shade_color)

                if show_legend and legend_handles and col == "response":
                    ax.legend(handles=legend_handles, labels=legend_labels, fontsize=legend_fontsize, loc="best", ncol=1)

                if ylim:
                    ax.set_ylim(ylim)
                elif len(all_y_values) > 0:
                    y_min = np.nanmin(all_y_values)
                    y_max = np.nanmax(all_y_values)
                    if y_min != y_max:
                        y_padding = (y_max - y_min) * 0.1
                        ax.set_ylim(y_min - y_padding, y_max + y_padding)


            else:
                df = filter_by_daterange(df_full.copy(), start_date, end_date, timezone=timezone)
                df_stable = df[df["is_stable"] == True]

                print(f"    Data: {len(df):6d} rows, {len(df_stable):5d} stable")

                if col == "response":
                    color = spec.get("color", default_color)
                    drift_color = spec.get("drift_color", color)
                    exp_color = spec.get("exp_color", drift_color)

                    ax.scatter(df_stable.index, df_stable[col],
                               s=scatter_size, alpha=scatter_alpha, color=color)

                    legend_labels = []
                    fit_linear_flag = spec.get("fit_linear", False)
                    fit_exponential_flag = spec.get("fit_exponential", False)

                    if plot_drift and fit_linear_flag and len(df_stable) > 2:
                        df_fit = df_stable.groupby("t_start", as_index=False)["response"].mean()
                        df_fit = df_fit.rename(columns={"t_start": "t"})

                        slope_pct, err_pct, r2, intercept, t, y_fit = fit_linear(df_fit, "t", "response")

                        if np.isfinite(slope_pct):
                            ax.plot(t, y_fit, color=drift_color, linewidth=2.5, linestyle="-")
                            legend_label = f"Linear: {slope_pct:+.3f} ± {err_pct:.3f} %/day (R²={r2:.3f})"
                            legend_labels.append(legend_label)
                            print(f"    {legend_label}")

                    if plot_drift and fit_exponential_flag and len(df_stable) > 2:
                        df_fit = df_stable.groupby("t_start", as_index=False)["response"].mean()
                        df_fit = df_fit.rename(columns={"t_start": "t"})

                        tau, tau_err, r2, offset, t, y_fit = fit_exponential(df_fit, "t", "response")

                        if np.isfinite(tau):
                            ax.plot(t, y_fit, color=exp_color, linewidth=2.5, linestyle=":")
                            legend_label = f"Exp τ={tau:.1f}±{tau_err:.1f}d (R²={r2:.3f})"
                            legend_labels.append(legend_label)
                            print(f"    {legend_label}")

                    if legend_labels and show_legend:
                        ax.legend(legend_labels, fontsize=legend_fontsize, loc="best")

                    if ylim:
                        ax.set_ylim(ylim)
                    elif len(df_stable) > 0:
                        y_min = df_stable[col].min()
                        y_max = df_stable[col].max()
                        if y_min != y_max:
                            y_padding = (y_max - y_min) * 0.1
                            ax.set_ylim(y_min - y_padding, y_max + y_padding)

                else:
                    color = spec.get("color", default_color)
                    ax.plot(df.index, df[col], lw=0.7, color=color)

                    if shade_windows and col in shade_columns and "t_start" in df_stable.columns:
                        for t0, t1 in df_stable[["t_start", "t_end"]].drop_duplicates().values:
                            t0 = pd.Timestamp(t0)
                            t1 = pd.Timestamp(t1)
                            ax.axvspan(t0, t1, alpha=shade_alpha, color=shade_color)

                    if ylim:
                        ax.set_ylim(ylim)

            ax.set_ylabel(y_label, fontsize=label_fontsize)
            ax.tick_params(axis="both", labelsize=tick_fontsize)
            ax.grid(True, alpha=grid_alpha, linestyle="--")

            ax_idx += 1

    if ax_idx > 0:
        if x_start or x_end:
            x_min = pd.Timestamp(x_start, tz=timezone) if x_start else None
            x_max = pd.Timestamp(x_end, tz=timezone) if x_end else None
            axes[-1].set_xlim(x_min, x_max)

        axes[-1].set_xlabel(f"Time ({timezone})", fontsize=label_fontsize)

        if df_for_xaxis is not None:
            df_visible = filter_by_daterange(df_for_xaxis, x_start or start_date, x_end or end_date, timezone=timezone)
            n_days = df_visible["source_date"].nunique()
            interval = max(1, int(n_days / max_day_label))
        else:
            interval = 1

        axes[-1].xaxis.set_major_locator(mdates.DayLocator(interval=interval))
        axes[-1].xaxis.set_major_formatter(mdates.DateFormatter(date_format))
        plt.setp(axes[-1].xaxis.get_majorticklabels(), ha="center", rotation=0)

    Path(plots_dir).mkdir(parents=True, exist_ok=True)
    plt.savefig(Path(plots_dir) / f'{plot_name}.png', dpi=dpi, bbox_inches='tight')

    print(f"{'='*70}\n")

