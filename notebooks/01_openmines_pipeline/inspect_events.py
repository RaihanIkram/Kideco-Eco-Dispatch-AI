import pickle

with open(
    "data/raw/operation_events.pkl",
    "rb"
) as f:

    events = pickle.load(f)

print(events.keys())

first_truck = list(events.keys())[0]

print("\nTRUCK:")
print(first_truck)

print("\nFIRST EVENT:")
print(events[first_truck][0])

print("\nSECOND EVENT:")
print(events[first_truck][1])