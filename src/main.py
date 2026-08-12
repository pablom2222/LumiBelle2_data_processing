from pathlib import Path
from run_analysis import run
from plot_config import PLOT_SPECS, STYLE

FILE_PATH     = Path("/Users/pmooney/cernbox/Projects/2026_05_06_Lumibelle_Processing_Script/RootFiles")
DAILY_DIR     = Path("../output/daily")
AGGREGATE_DIR = Path("../output/aggregate")
PLOTS_DIR     = Path("../output/plots")

CHANNELS       = [1,2,3,4]

RELOAD         = False # false means root processing is skipped
WIPE_AGGREGATE = False
WIPE_DAILY     = False
SAVE_DAILY     = False
PLOT_ANALYSIS  = True
PRINT_STATS    = False
VERBOSE        = False

run(
    file_path        = FILE_PATH,
    daily_dir        = DAILY_DIR,
    aggregate_dir    = AGGREGATE_DIR,
    channels         = CHANNELS,
    wipe_aggregate   = WIPE_AGGREGATE,
    do_plot_analysis = PLOT_ANALYSIS,
    print_stats_flag = PRINT_STATS,
    verbose          = VERBOSE,
    save             = SAVE_DAILY,
    wipe_daily_flag  = WIPE_DAILY,
    reload           = RELOAD,
    plot_specs       = PLOT_SPECS,
    plots_dir        = PLOTS_DIR,
)
