# example 1

Reference `PLOT_SPECS` entry for `src/plot_config.py`. Copy the 
whole block into `plot_config.py`.

### example_1 — SIMPLE

One continuous trace per column across the whole date range. No `sections`
key. Produces one subplot per entry in `columns`.

```python
STYLE = {
    "timezone": "Asia/Tokyo",
    "figsize_width": 17,
    "figsize_height_per_plot": 2.25,
    "label_fontsize": 16,
    "tick_fontsize": 14,
    "scatter_size": 0.5,
    "scatter_alpha": 0.3,
    "shade_alpha": 0.0,
    "shade_color": "green",
    "legend_fontsize": 14,
    "grid_alpha": 0.2,
    "default_color": "#3498db",
    "max_day_label": 8,
    "date_format": "%Y-%m-%d",
    "dpi": 150,
}

PLOT_SPECS = [
    {
        "save_name": "example1",          # → output/plots/example1.png
        "title": "CH2 Response — Full Range",
        "show_legend": True,
        "start_date": "2026-04-21",        # data range to load
        "end_date": "2026-07-01",
        "x_start": "2026-04-21",           # x-axis display range
        "x_end": "2026-07-01",
        "shade_windows": True,             # shade stable windows on ECL/TIL
        "plot_drift": True,                # master switch for all fits in this figure
        "style": {},                       # per-entry overrides of global STYLE
        "specs": [
            {
                "channel": 2,
                "columns": ["ECL"],
                "label": "CH2 LGAD",
                "color": "#1b7a3d",           # green
                "column_label": None,
            },
            {
                "channel": 2,
                "columns": ["TIL"],
                "label": "CH2 LGAD",
                "color": "#1b7a3d",           # green
                "ylim": (0, 4000),
                "column_label": None,
            },
            {
                "channel": 2,
                "columns": ["response"],
                "label": "CH2 LGAD",
                "color": "#1b7a3d",           # green
                "fit_linear": True,          # opt-in — off by default
                "fit_exponential": True,     # opt-in — off by default
                "drift_color"STYLE = {
    "timezone": "Asia/Tokyo",
    "figsize_width": 17,
    "figsize_height_per_plot": 2.25,
    "label_fontsize": 16,
    "tick_fontsize": 14,
    "scatter_size": 0.5,
    "scatter_alpha": 0.3,
    "shade_alpha": 0.0,
    "shade_color": "green",
    "legend_fontsize": 14,
    "grid_alpha": 0.2,
    "default_color": "#3498db",
    "max_day_label": 8,
    "date_format": "%Y-%m-%d",
    "dpi": 150,
}

PLOT_SPECS = [
    {
        "save_name": "example1",          # → output/plots/example1.png
        "title": "CH2 LGAD 25 Pix ECL, TIL and Response",   # opt-in — omit or set None for no title
        "title_fontsize": 18,                    # opt-in — defaults to 18 if omitted
        "show_legend": True,
        "start_date": "2026-04-21",        # data range to load
        "end_date": "2026-07-01",
        "x_start": "2026-04-21",           # x-axis display range
        "x_end": "2026-07-01",
        "shade_windows": True,             # shade stable windows on ECL/TIL
        "plot_drift": True,                # master switch for all fits in this figure
        "style": {},                       # per-entry overrides of global STYLE
        "specs": [
            {
                "channel": 2,
                "columns": ["ECL"],
                "label": "CH2 ECL",
                "color": "#1b7a3d",           # green
                "column_label": None,
            },
            {
                "channel": 2,
                "columns": ["TIL"],
                "label": "CH2 TIL",
                "color": "#1b7a3d",           # green
                "ylim": (0, 4000),
                "column_label": None,
            },
            {
                "channel": 2,
                "columns": ["response"],
                "label": "CH2 Response",
                "color": "#1b7a3d",           # green
                "fit_linear": True,          # opt-in — off by default
                "fit_exponential": True,     # opt-in — off by default
                "drift_color": "#000000",    # linear fit line color
                "exp_color": "#000000",      # exponential fit line color
                "ylim": None,                 # or (y_min, y_max) to fix axis
                "column_label": None,         # override y-label text, or False to suppress
            },
        ],
    },
]
: "#000000",    # linear fit line color
                "exp_color": "#000000",      # exponential fit line color
                "ylim": None,                 # or (y_min, y_max) to fix axis
                "column_label": None,         # override y-label text, or False to suppress
            },
        ],
    },
]
```