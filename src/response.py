"""
response.py
Computes the response column (TIL / ECL)
"""

from stable_window_finder import MIN_ECL_SIGNAL

def compute_response(df_tagged):

    df = df_tagged.copy()
    df["response"] = None

    stable_mask = df["is_stable"]
    df.loc[stable_mask & (df["ECL"] >= MIN_ECL_SIGNAL), "response"] = (
            df.loc[stable_mask & (df["ECL"] >= MIN_ECL_SIGNAL), "TIL"] /
            df.loc[stable_mask & (df["ECL"] >= MIN_ECL_SIGNAL), "ECL"]
    )

    return df

