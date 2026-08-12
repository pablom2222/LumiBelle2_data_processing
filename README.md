# LumiBelle2 Processing Framework

Processes Simple All PV ROOT files from the LumiBelle2 setup at SuperKEKB. 
This includes data from installed sensors, other beam parameters and from 
the ECL. It finds stable windows based on the ECL signal and calculates the
response (TIL/ECL) for these windows.

It can produce plots with multiple channels, subplots across channels and 
parameters as well as data analysis and linear/exponential fits over 
specific time windows.

## Setup

Requires Python with `pandas`, `numpy`, `scipy`, `matplotlib`, and `uproot`

Place input `.root` files in `RootFiles/`. The path is set in `main.py` as
`FILE_PATH`.


## Configuring a run

All run configuration lives in `src/main.py`:

| Setting | Meaning                                                                                                               |
|---|-----------------------------------------------------------------------------------------------------------------------|
| `FILE_PATH` | Where to put input ROOT files                                                                                         |
| `DAILY_DIR`, `AGGREGATE_DIR`, `PLOTS_DIR` | Output locations                                                                                                      |
| `CHANNELS` | Which channel(s) to process, e.g. `[2, 3, 4]`                                                                         |
| `RELOAD` | `True` = reprocess ROOT files into the aggregate; `False` = just use the existing aggregate (for stats/plotting only) |
| `WIPE_AGGREGATE` / `WIPE_DAILY` | Clear existing output before reprocessing                                                                             |
| `SAVE_DAILY` | Write per-day tagged CSVs to `output/daily/`                                                                          |
| `PLOT_ANALYSIS` | Build figures from `PLOT_SPECS`                                                                                       |
| `PRINT_STATS` | Print a per-channel summary (date range, stable hours, mean response)                                                 |
| `VERBOSE` | Extra per-file logging during ROOT processing                                                                         |

## Running

```bash
cd src
python3 main.py
```

## Defining Plots

All the output is defined in `PLOT_SPECS` in `src/plot_config.py`.

### Structure

`PLOT_SPECS` is a list of entries, one per output PNG:

```python
PLOT_SPECS = [
    {
        "save_name": "example_1",       # → output/plots/example_1.png
        "title": "CH2 Response",
        "show_legend": True,
        "start_date": "2026-04-21",     # data range to load
        "end_date": "2026-07-01",
        "x_start": "2026-04-21",        # x-axis display range (can differ from data range)
        "x_end": "2026-07-01",
        "shade_windows": True,          # shade stable windows on ECL/TIL subplots
        "plot_drift": True,             # master switch for all fits in this figure
        "style": {},                    # per-entry overrides of the global STYLE dict
        "specs": [ ... ],               # one dict per channel/subplot group — see below
    },
]
```

Each figure is built from one or more `specs` entries, and each `specs`
entry produces one subplot per column in `columns`.

### Two subplot types
Each dict below is one entry in the `specs` list of a `PLOT_SPECS` figure.

**SIMPLE** — one continuous trace across the whole date range, no `sections` key:
Note: each entry in `columns` produces its own subplot — this example produces 
three, stacked vertically (ECL, TIL, response), not one combined trace.
```python
{
    "channel": 2,
    "columns": ["ECL", "TIL", "response"],
    "label": "CH2 LGAD",
    "color": "#2ecc71",
    "fit_linear": True,        # opt-in — off by default
    "fit_exponential": True,   # opt-in — off by default
    "drift_color": "#000000",  # linear fit line color
    "exp_color": "#000000",    # exponential fit line color
    "ylim": None,               # or (y_min, y_max) to fix axis
    "column_label": None,       # override the y-label text, or False to suppress
}
```

**SECTIONED** — splits the date range into independent windows, each with
its own color/fit/mean, useful for spanning a data gap or applying
different fits to different periods on the same plot:

```python
{
    "channel": 2,
    "columns": ["response"],
    "label": "CH2 LGAD",
    "sections": [
        {
            "start_date": "2026-04-21",
            "end_date": "2026-06-16",
            "response_color": "#2ecc71",
            "linear_color": "#000000",
            "fit_linear": True,
            "linestyle": "-",
        },
        {
            "start_date": "2026-06-23",
            "end_date": "2026-07-01",
            "response_color": "#e67e22",
            "fit_exponential": True,
            "exp_color": "#e67e22",
            "show_mean": True,
            "mean_color": "#e67e22",
        },
    ],
}
```

### Global style (`STYLE`)

`STYLE` in `plot_config.py` sets formatting defaults for every figure. Any
key can be overridden per-figure via that entry's `"style"` dict without
touching the global values.

```python
STYLE = {
    "timezone": "Asia/Tokyo",           # timezone for all timestamps/x-axis
    "figsize_width": 17,                # figure width (inches)
    "figsize_height_per_plot": 2.25,    # height per subplot (inches)
    "label_fontsize": 16,               # y-axis label font size
    "tick_fontsize": 14,                # axis tick font size
    "scatter_size": 0.5,                # response scatter point size
    "scatter_alpha": 0.3,               # response scatter point opacity
    "shade_alpha": 0.0,                 # stable-window shading opacity (0 = off)
    "shade_color": "green",             # stable-window shading color
    "legend_fontsize": 14,              # legend text size
    "grid_alpha": 0.2,                  # gridline opacity
    "default_color": "#3498db",         # fallback color for specs without one
    "max_day_label": 8,                 # target number of x-axis date ticks
    "date_format": "%Y-%m-%d",          # x-axis tick format, e.g. "%m-%d" for 06-22
    "dpi": 150,                         # output PNG resolution
}
```

To override any of these for a single figure, set it in that entry's
`"style"` dict instead of editing `STYLE` itself:

```python
{
    "save_name": "example5",
    ...
    "style": {
        "max_day_label": 6,
        "date_format": "%m-%d",
    },
    ...
}
```
