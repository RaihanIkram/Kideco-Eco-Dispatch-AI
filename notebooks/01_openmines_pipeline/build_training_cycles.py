import pandas as pd
import numpy as np

# ==========================================
# LOAD DATA
# ==========================================

df = pd.read_csv(
    "data/processed/cycle_summary.csv"
)

print("Original Rows:", len(df))

# ==========================================
# TARGET 1
# travel_time_sec
# ==========================================

df["travel_time_sec"] = df["haul_time"]

# ==========================================
# TARGET 2
# congestion_label
#
# 0 = lancar
# 1 = sedang
# 2 = macet
# ==========================================

def classify_congestion(queue_load_time):

    if queue_load_time > 120:
        return 2

    elif queue_load_time > 60:
        return 1

    else:
        return 0


df["congestion_label"] = (
    df["queue_load_time"]
    .apply(classify_congestion)
)

# ==========================================
# FEATURE
# delay_risk_score
# ==========================================

df["delay_risk_score"] = (
    df["queue_load_time"]
    + df["queue_dump_time"]
) / df["cycle_time"]

# ==========================================
# FEATURE
# queue_ratio
# ==========================================

df["queue_ratio"] = (
    df["queue_load_time"]
    / df["cycle_time"]
)

# ==========================================
# FEATURE
# haul_ratio
# ==========================================

df["haul_ratio"] = (
    df["haul_time"]
    / df["cycle_time"]
)

# ==========================================
# FEATURE
# loading_ratio
# ==========================================

df["loading_ratio"] = (
    df["loading_time"]
    / df["cycle_time"]
)

# ==========================================
# FEATURE
# dumping_ratio
# ==========================================

df["dumping_time_ratio"] = (
    df["dumping_time"]
    / df["cycle_time"]
)

# ==========================================
# CLEAN NAN
# ==========================================

df = df.replace(
    [np.inf, -np.inf],
    np.nan
)

df = df.dropna()

# ==========================================
# SAVE
# ==========================================

output_file = (
    "data/final/training_cycles.csv"
)

df.to_csv(
    output_file,
    index=False
)

# ==========================================
# SUMMARY
# ==========================================

print("\nSaved:")
print(output_file)

print("\nRows:")
print(len(df))

print("\nColumns:")
print(df.columns.tolist())

print("\nCongestion Distribution:")

print(
    df["congestion_label"]
    .value_counts()
    .sort_index()
)