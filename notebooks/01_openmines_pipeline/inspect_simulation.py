import pickle
from pathlib import Path

file_path = Path("data/raw/simulation_output.pkl")

with open(file_path, "rb") as f:
    ticks = pickle.load(f)

print("TYPE:")
print(type(ticks))

print("\nTOTAL KEYS:")
print(len(ticks))

print("\nFIRST 10 KEYS:")
print(list(ticks.keys())[:10])

print("\nSUMMARY:")
print(ticks["summary"])

print("\nTICK 0:")
print(ticks[0].keys())

print("\nTRUCK STATES SAMPLE:")
first_truck = list(
    ticks[0]["truck_states"].values()
)[0]

print(first_truck)