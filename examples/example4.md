# example 4

Reference `PLOT_SPECS` entry for `src/plot_config.py`. Copy the 
whole dict into the `PLOT_SPECS`.

### example_4 — ECL / CH2 LGAD / CH4 LGAD, split exponential fits

Five subplots: ECL (plain, black), CH2 LGAD TIL and response, CH4 LGAD TIL
and response. Both response subplots use SECTIONED, exponential-only fits
split into two independent windows around the June data gap
(2026-04-21 to 06-19, then 2026-06-25 to end).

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
    "dpi": 150,
}

PLOT_SPECS = [
    {
        "save_name": "example4",   # → output/plots/example4.png
        "title": None,
        "show_legend": True,
        "start_date": "2026-04-21",        # data range to load
        "end_date": "2026-07-01",
        "x_start": "2026-04-21",           # x-axis display range
        "x_end": "2026-07-01",
        "shade_windows": False,
        "plot_drift": True,                # master switch for all fits in this figure
        "style": {},
        "specs": [
            {
                "channel": 2,
                "columns": ["ECL"],
                "label": "ECL",
                "color": "#000000",
                "column_label": False,       # y_label = just "ECL", no stacked column text
            },
            {
                "channel": 2,
                "columns": ["TIL"],
                "label": "CH2 LGAD",
                "color": "#1b7a3d",          
                "ylim": (0, 4000),
                "column_label": "15 Pix\nTIL",
            },
            {
                "channel": 2,
                "columns": ["response"],
                "label": "CH2 LGAD",
                "column_label": "15 Pix\nResponse",
                "sections": [
                    {
                        "start_date": "2026-04-21",
                        "end_date": "2026-06-19",
                        "response_color": "#8fd9a8",   
                        "fit_exponential": True,     # exponential only — no fit_linear
                        "exp_color": "#d2691e",       
                        "linestyle": ":",
                    },
                    {
                        "start_date": "2026-06-25",
                        "end_date": "2026-07-01",
                        "response_color": "#8fd9a8",   
                        "fit_exponential": True,     # exponential only — no fit_linear
                        "exp_color": "#c0392b",       
                        "linestyle": ":",
                    },
                ],
            },
            {
                "channel": 4,
                "columns": ["TIL"],
                "label": "CH4 LGAD",
                "color": "#1f5fa8",           
                "ylim": (0, 4000),
                "column_label": "25 Pix\nTIL",
            },
            {
                "channel": 4,
                "columns": ["response"],
                "label": "CH4 LGAD",
                "column_label": "25 Pix\nResponse",
                "sections": [
                    {
                        "start_date": "2026-04-21",
                        "end_date": "2026-06-19",
                        "response_color": "#9dc3e6",   
                        "fit_exponential": True,     # exponential only — no fit_linear
                        "exp_color": "#6c3483",       
                        "linestyle": ":",
                    },
                    {
                        "start_date": "2026-06-25",
                        "end_date": "2026-07-01",
                        "response_color": "#9dc3e6",  
                        "fit_exponential": True,     # exponential only — no fit_linear
                        "exp_color": "#17a2b8",       
                        "linestyle": ":",
                    },
                ],
            },
        ],
    },
]
```