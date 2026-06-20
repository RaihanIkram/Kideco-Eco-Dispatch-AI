import pickle
import pandas as pd

with open(
    "data/raw/operation_events.pkl",
    "rb"
) as f:

    event_logs = pickle.load(f)

records = []

for truck_id, events in event_logs.items():

    for event in events:

        row = {
            "truck_id": truck_id,
            "event_time": event["event_time"],
            "event_type": event["event_type"]
        }

        info = event.get("info", {})

        if info:

            for k, v in info.items():

                row[k] = v

        records.append(row)

df = pd.DataFrame(records)

print(df.head())

print("\nColumns:")
print(df.columns.tolist())

print("\nRows:")
print(len(df))

df.to_csv(
    "data/processed/operation_events.csv",
    index=False
)

print(
    "\nSaved: data/processed/operation_events.csv"
)