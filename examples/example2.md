# example 2

Reference `PLOT_SPECS` entry for `src/plot_config.py`. Copy the 
whole block(s) into `plot_config.py`.

### example_2 — SECTIONED (single section)

Same as SIMPLE but with a `sections` list, giving per-window control over
color, fit type, and mean line.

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
        "save_name": "example2",          # → output/plots/example2.png
        "title": "CH2 Response - Single Section",   # opt-in — omit or set None for no title
        "title_fontsize": 18,                         # opt-in — defaults to 18 if omitted
        "show_legend": True,
        "start_date": "2026-04-21",        # data range to load
        "end_date": "2026-06-16",
        "x_start": "2026-04-21",           # x-axis display range
        "x_end": "2026-06-16",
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
                        "end_date": "2026-06-16",
                        "response_color": "#2ecc71",
                        "linear_color": "#000000",
                        "fit_linear": True,      # opt-in — off by default
                        "linestyle": "-",
                        "fit_exponential": True,
                        "show_mean": True,
                        "mean_color": "#666666",
                    },
                ],
            },
        ],
    },
]
```