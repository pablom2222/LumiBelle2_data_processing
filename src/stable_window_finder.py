"""
stable_window_finder.py
Tags each row as part of a stable/very_stable 60s ECL window, based on
signal level, RSD, and slope thresholds (adapted from Anass' code).
"""

import numpy as np
import pandas as pd

# window params
W_SEC = 60
MIN_POINTS_PER_WIN = W_SEC - 1
MIN_ECL_SIGNAL = 35000

USE_NORMALISED_SLOPE = True # abs_slope/mean, or absolute slope

# set thresholds for stable/ very stable criteria
SLOPE_MAX_NORM = 0.00005
VSLOPE_MAX_NORM = 0.000005
RSD_STABLE = 0.3
RSD_VSTABLE = 0.02

SLOPE_MAX_ABS  = 0.5
VSLOPE_MAX_ABS = 0.05

# score weights
W_RSD = 1.0
W_SLOPE = 1.0
W_ECL = 2.0

def slope_ls(t, y):
    t = np.asarray(t, dtype=np.float64)
    y = np.asarray(y, dtype=np.float64)
    n = len(y)
    if n < 2:
        return np.nan
    t_mean = t.mean()
    y_mean = y.mean()
    denom = np.sum((t - t_mean) ** 2)
    if denom == 0:
        return np.nan
    return np.sum((t - t_mean) * (y - y_mean)) / denom


def compute_windows(df):
    rows = []
    i = 0
    times = df.index
    n = len(df)

    while i < n:
        t_start = times[i]
        t_end = t_start + pd.Timedelta(seconds=W_SEC)
        mask = (times >= t_start) & (times < t_end)
        g = df[mask]

        if len(g) < MIN_POINTS_PER_WIN:
            i += len(g) if len(g) > 0 else 1
            continue

        ecl_w = g["ECL"].values
        t_rel = np.array([(t - t_start).total_seconds() for t in g.index])

        mean  = float(np.mean(ecl_w))
        std   = float(np.std(ecl_w, ddof=1)) if len(ecl_w) > 1 else np.nan
        slope = slope_ls(t_rel, ecl_w)

        rows.append({
            "t_start" : g.index.min(),
            "t_end"   : g.index.max(),
            "n_points": len(g),
            "mean"    : mean,
            "std"     : std,
            "slope"   : slope,
        })

        i += len(g)

    return pd.DataFrame(rows)


def filter_no_signal(df):
    return df[df["ECL"] >= MIN_ECL_SIGNAL].copy()


def classify_windows(df_windows):
    eps = 1e-12
    df_windows["rsd"]       = df_windows["std"] / (np.abs(df_windows["mean"]) + eps)
    df_windows["abs_slope"] = np.abs(df_windows["slope"])
    df_windows["norm_slope"] = df_windows["abs_slope"] / df_windows["mean"]

    slope_col = "norm_slope" if USE_NORMALISED_SLOPE else "abs_slope"

    if USE_NORMALISED_SLOPE:
        SLOPE_MAX = SLOPE_MAX_NORM
        VSLOPE_MAX = VSLOPE_MAX_NORM
    else:
        SLOPE_MAX = SLOPE_MAX_ABS
        VSLOPE_MAX = VSLOPE_MAX_ABS

    conditions = [
        (df_windows[slope_col] < VSLOPE_MAX) & (df_windows["rsd"] < RSD_VSTABLE),
        (df_windows[slope_col] < SLOPE_MAX) & (df_windows["rsd"] < RSD_STABLE),
    ]
    df_windows["stability"] = np.select(conditions, ["very_stable", "stable"], default="unstable")


    L_ref = float(np.median(df_windows["mean"].values))

    df_windows["score"] = np.where(
        df_windows["stability"] == "unstable",
        np.nan,
        (W_RSD   * (df_windows["rsd"]       / RSD_STABLE) ** 2 +
         W_SLOPE * (df_windows[slope_col] / SLOPE_MAX)  ** 2)
        * (L_ref / (np.abs(df_windows["mean"]) + eps)) ** W_ECL
    )

    return df_windows

def find_stable_windows(df, print_windows=True):
    df_clean   = filter_no_signal(df)
    df_windows = compute_windows(df_clean)

    if df_windows.empty:
        df_out = df.copy()
        df_out["is_stable"]      = False
        df_out["is_very_stable"] = False
        df_out["t_start"]        = pd.NaT
        df_out["t_end"]          = pd.NaT
        return df_out, pd.DataFrame()

    df_windows = classify_windows(df_windows)

    if print_windows:
        stable = df_windows[df_windows["stability"].isin(["stable", "very_stable"])]
        print(stable[["t_start", "t_end", "mean", "rsd", "abs_slope", "score", "stability"]].to_string())

    # ── Tag the full DataFrame ────────────────────────────────────────────
    df_out = df.copy()
    df_out["is_stable"]      = False
    df_out["is_very_stable"] = False
    df_out["t_start"]        = pd.array([pd.NaT] * len(df_out), dtype="datetime64[ns, Asia/Tokyo]")
    df_out["t_end"]          = pd.array([pd.NaT] * len(df_out), dtype="datetime64[ns, Asia/Tokyo]")

    for _, row in df_windows[df_windows["stability"].isin(["stable", "very_stable"])].iterrows():
        mask = (df_out.index >= row["t_start"]) & (df_out.index <= row["t_end"])
        df_out.loc[mask, "is_stable"]  = True
        df_out.loc[mask, "t_start"]    = row["t_start"]
        df_out.loc[mask, "t_end"]      = row["t_end"]
        if row["stability"] == "very_stable":
            df_out.loc[mask, "is_very_stable"] = True

    return df_out, df_windows
