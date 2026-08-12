# example 3

Reference `PLOT_SPECS` entry for `src/plot_config.py`. Copy the 
whole dict into the `PLOT_SPECS`.

### example_3 — SECTIONED (multiple sections)

Splits the date range into independent windows — here, spanning the known
data gap (2026-06-18 to 2026-06-22) with three separate sections, each with
its own color, fit, and linestyle.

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
        "save_name": "example3",          # → output/plots/example3.png
        "title": None,                    # no title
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
                "columns": ["response"],
                "label": "CH2 LGAD",
                "sections": [
                    {
                        "start_date": "2026-04-21",
                        "end_date": "2026-05-14",
                        "response_color": "#2ecc71",
                        "linear_color": "#000000",
                        "fit_linear": True,      # opt-in — off by default
                        "linestyle": "-",
                    },
                    {
                        "start_date": "2026-05-15",
                        "end_date": "2026-06-16",
                        "response_color": "#3498db",
                        "linear_color": "#000000",
                        "fit_linear": True,      # opt-in — off by default
                        "linestyle": "--",
                    },
                    {
                        "start_date": "2026-06-23",  # section resumes after the data gap
                        "end_date": "2026-07-01",
                        "response_color": "#e67e22",
                        "fit_exponential": True,     # opt-in — off by default
                        "exp_color": "purple",
                        "linestyle": ":",
                        "show_mean": True,
                        "mean_color": "#e67e22",
                    },
                ],
            },
        ],
    },
]
```