"""
root_reader.py
Reads a ROOT file into a JST-indexed dataframe for one channel, renaming
ECL/TIL branches and extracting the date from the filename.
"""

import uproot
import pandas as pd
import pytz
import re

TREE_NAME = "LB2_ntuple"
JST = pytz.timezone("Asia/Tokyo")

BRANCHES = [
    "TIMESTAMP",
    "B2_nsm_get_ECL_LUM_MON_lum_accel",
    "SKB_CGHINJ_BEAM_GATE_STATUS",
    "SKB_CGLINJ_BEAM_GATE_STATUS",
    "SKB_BMHXRM_BEAM_SIGMAYatIP",
    "SKB_BMLXRM_BEAM_SIGMAYatIP",
    "SKB_BMHXRM_BEAM_EMITTY",
    "SKB_BMLXRM_BEAM_EMITTY",
]

def extract_date(file_path):
    match = re.search(r"\d{4}-\d{2}-\d{2}", file_path.stem)
    if not match:
        raise ValueError(f"No valid date found in {file_path}")

    return match.group()

def load_file(file_path, channel):

    date_str   = extract_date(file_path)
    til_branch = f"B2LUMI_LUMIBELLE2_CH{channel}_TIL4"
    branches = BRANCHES + [til_branch]

    with uproot.open(str(file_path)) as f:
        tree = f[TREE_NAME]
        data = tree.arrays(branches, library="np")

    df = pd.DataFrame({b: data[b] for b in branches})

    df = df.rename(columns={
        "B2_nsm_get_ECL_LUM_MON_lum_accel": "ECL",
        til_branch: "TIL",
    })

    df.index = pd.to_datetime(df["TIMESTAMP"], unit="s", utc=True).dt.tz_convert(JST)
    df.index.name = "timestamp"
    df = df.drop(columns=["TIMESTAMP"])

    df = df.sort_index()

    return df, date_str


