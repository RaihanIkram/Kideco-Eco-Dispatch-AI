import pandas as pd

df = pd.read_csv(
    "data/processed/operation_events.csv"
)

records = []

for truck_id in df["truck_id"].unique():

    truck_df = (
        df[df["truck_id"] == truck_id]
        .sort_values("event_time")
    )

    cycle = {}

    cycle_id = 0

    for _, row in truck_df.iterrows():

        event = str(row["event_type"])

        if event == "wait shovel":

            cycle = {
                "truck_id": truck_id
            }

            cycle_id += 1

            cycle["cycle_id"] = cycle_id

            cycle["queue_load_time"] = (
                row.get("wait_duration", 0)
            )

        elif event == "get shovel":

            cycle["loading_time"] = (
                row.get("load_duration", 0)
            )

        elif event == "haul":

            cycle["haul_time"] = (
                row.get("duration", 0)
            )

        elif event == "wait dumper":

            cycle["queue_dump_time"] = (
                row.get("wait_duration", 0)
            )

        elif event == "get dumper":

            cycle["dumping_time"] = (
                row.get("unload_duration", 0)
            )

        elif event == "unhaul":

            cycle["return_time"] = (
                row.get("duration", 0)
            )

            cycle["cycle_time"] = (
                cycle.get("queue_load_time", 0)
                + cycle.get("loading_time", 0)
                + cycle.get("haul_time", 0)
                + cycle.get("queue_dump_time", 0)
                + cycle.get("dumping_time", 0)
                + cycle.get("return_time", 0)
            )

            records.append(cycle.copy())

cycle_df = pd.DataFrame(records)

# Buang cycle yang belum selesai
cycle_df = cycle_df.dropna(
    subset=["cycle_time"]
)

cycle_df.to_csv(
    "data/processed/cycle_summary.csv",
    index=False
)

print(cycle_df.head())

print("\nRows:", len(cycle_df))