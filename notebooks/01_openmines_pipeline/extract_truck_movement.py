import pickle
import pandas as pd

with open("data/raw/simulation_output.pkl", "rb") as f:
    ticks = pickle.load(f)

records = []

for tick_id, tick_data in ticks.items():

    if tick_id == "summary":
        continue

    truck_states = tick_data["truck_states"]

    for truck_id, truck in truck_states.items():

        records.append({
            "timestamp": tick_data["tick"],
            "truck_id": truck["name"],
            "truck_state": truck["state"],
            "x": truck["position"][0],
            "y": truck["position"][1]
        })

df = pd.DataFrame(records)

print(df.head())

df.to_csv(
    "data/processed/truck_movement_raw.csv",
    index=False
)

print(
    f"Rows: {len(df):,}"
)

print(
    "Saved: data/processed/truck_movement_raw.csv"
)