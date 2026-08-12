# example 5

Reference `PLOT_SPECS` entry for `src/plot_config.py`, plus a full `STYLE`
block. Copy the whole block(s) in as needed.

### example_5 — SECTIONED, means only, no fits, custom global style

Two channels (CH2, CH4), each split into two 4-day sections either side of
the June data gap. No linear or exponential fits - `show_mean` only, for a
direct before/after comparison.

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
    "max_day_label": 6,
    "date_format": "%m-%d",
    "dpi": 150,
}

PLOT_SPECS = [
    {
        "save_name": "example5",   # → output/plots/example5.png
        "title": "Response — 4 Days Either Side of Data Gap",
        "show_legend": True,
        "start_date": "2026-06-14",        # data range to load
        "end_date": "2026-06-26",
        "x_start": "2026-06-14",           # x-axis display range
        "x_end": "2026-06-26",
        "shade_windows": False,
        "plot_drift": True,                # master switch for all fits in this figure
        "style": {},                       # no per-entry overrides — uses global STYLE above
        "specs": [
            {
                "channel": 2,
                "columns": ["response"],
                "label": "CH2 LGAD",
                "column_label": "15 Pix\nResponse",
                "sections": [
                    {
                        "start_date": "2026-06-14",   # 4 days before the gap
                        "end_date": "2026-06-17",
                        "response_color": "#8fd9a8",
                        "show_mean": True,
                        "mean_color": "#1b7a3d",
                    },
                    {
                        "start_date": "2026-06-23",   # 4 days after the gap
                        "end_date": "2026-06-26",
                        "response_color": "#9dc3e6",
                        "show_mean": True,
                        "mean_color": "#1f5fa8",
                    },
                ],
            },
            {
                "channel": 4,
                "columns": ["response"],
                "label": "CH4 LGAD",
                "column_label": "25 Pix\nResponse",
                "sections": [
                    {
                        "start_date": "2026-06-14",   # 4 days before the gap
                        "end_date": "2026-06-17",
                        "response_color": "#f5b895",
                        "show_mean": True,
                        "mean_color": "#d2691e",
                    },
                    {
                        "start_date": "2026-06-23",   # 4 days after the gap
                        "end_date": "2026-06-26",
                        "response_color": "#d8a8e0",
                        "show_mean": True,
                        "mean_color": "#6c3483",
                    },
                ],
            },
        ],
    },
]
```