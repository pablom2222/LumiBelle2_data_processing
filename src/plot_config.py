"""
plot_config.py
User input for plot configurations and formatting (STYLE). Each entry in
PLOT_SPECS is one saved figure; each spec within it is one subplot.

Template showing every available field:

PLOT_SPECS = [
    {
        "save_name": "my_figure",        # -> my_figure.png
        "show_legend": True,             # default False
        "start_date": "2026-04-21",       # top-level filter, SIMPLE specs only
        "end_date": "2026-07-01",
        "x_start": None,                  # x-axis display window, None = full
        "x_end": None,
        "shade_windows": True,            # shade stable windows on ECL/TIL, default True
        "plot_drift": True,               # master switch for all fits, default True
        "style": {},                       # optional per-figure STYLE override
        "specs": [
            # SIMPLE spec (no "sections") - one continuous trace
            {
                "channel": 2,                     # REQUIRED
                "columns": ["response"],          # REQUIRED, one subplot per column
                "label": "CH2 response",          # default "CH{channel}"
                "ylim": None,                       # (y_min, y_max) or None = auto
                "color": "#3498db",                 # trace/scatter color
                "drift_color": "#154360",           # linear fit color, default: color
                "exp_color": "#0d3d56",             # exponential fit color, default: drift_color
                "fit_linear": True,                 # default False
                "fit_exponential": True,            # default False
                # show_mean has no effect here - only available in sectioned specs below
            },
            # SECTIONED spec - one or more independent date windows
            {
                "channel": 4,
                "columns": ["response"],
                "label": "CH4 response",
                "sections": [
                    {
                        "start_date": "2026-04-21",  # REQUIRED
                        "end_date": "2026-06-18",    # REQUIRED
                        "response_color": "#52be80",  # scatter color, no default
                        "mean_color": "#16a085",       # mean line color, no default
                        "linear_color": "#0b4d2c",     # linear fit color, no default
                        "exp_color": "#78281f",        # exponential fit color, falls back to linear_color
                        "linestyle": "-",              # "-", "--", "-.", ":", default "-"
                        "fit_linear": True,            # default False
                        "fit_exponential": True,       # default False
                        "show_mean": True,             # default False
                    },
                    # additional sections = additional independent windows on the same subplot
                ],
            },
        ],
    },
]
"""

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
                "color": "#1b7a3d",           # dark green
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
                        "response_color": "#8fd9a8",   # pale green scatter
                        "fit_exponential": True,     # exponential only — no fit_linear
                        "exp_color": "#d2691e",       # burnt orange
                        "linestyle": ":",
                    },
                    {
                        "start_date": "2026-06-25",
                        "end_date": "2026-07-01",
                        "response_color": "#8fd9a8",   # pale green scatter
                        "fit_exponential": True,     # exponential only — no fit_linear
                        "exp_color": "#c0392b",       # crimson
                        "linestyle": ":",
                    },
                ],
            },
            {
                "channel": 4,
                "columns": ["TIL"],
                "label": "CH4 LGAD",
                "color": "#1f5fa8",           # dark blue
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
                        "response_color": "#9dc3e6",   # pale blue scatter
                        "fit_exponential": True,     # exponential only — no fit_linear
                        "exp_color": "#6c3483",       # purple
                        "linestyle": ":",
                    },
                    {
                        "start_date": "2026-06-25",
                        "end_date": "2026-07-01",
                        "response_color": "#9dc3e6",   # pale blue scatter
                        "fit_exponential": True,     # exponential only — no fit_linear
                        "exp_color": "#17a2b8",       # teal/cyan
                        "linestyle": ":",
                    },
                ],
            },
        ],
    },
]