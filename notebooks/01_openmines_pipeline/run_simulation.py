import json
import pickle
import numpy as np
from pathlib import Path

from openmines.src.mine import Mine
from openmines.src.truck import Truck
from openmines.src.charging_site import ChargingSite
from openmines.src.load_site import LoadSite, Shovel
from openmines.src.dump_site import DumpSite, Dumper
from openmines.src.road import Road
from openmines.src.dispatch_algorithms.naive_dispatcher import (
    NaiveDispatcher
)

# --------------------------------------------------
# PATHS
# --------------------------------------------------

PROJECT_ROOT = Path.cwd()

CONFIG_PATH = PROJECT_ROOT / "configs" / "mine_config.json"

RAW_DIR = PROJECT_ROOT / "data" / "raw"
RAW_DIR.mkdir(parents=True, exist_ok=True)

# --------------------------------------------------
# LOAD CONFIG
# --------------------------------------------------

with open(CONFIG_PATH, "r") as f:
    config = json.load(f)

# --------------------------------------------------
# BUILD MINE
# --------------------------------------------------

mine = Mine(config["mine"]["name"])

mine.add_dispatcher(
    NaiveDispatcher()
)

# --------------------------------------------------
# CHARGING SITE
# --------------------------------------------------

charging_site = ChargingSite(
    config["charging_site"]["name"],
    position=config["charging_site"]["position"]
)

for tc in config["charging_site"]["trucks"]:

    for i in range(tc["count"]):

        truck = Truck(
            name=f"{tc['type']}{i+1}",
            truck_capacity=tc["capacity"],
            truck_speed=tc["speed"]
        )

        charging_site.add_truck(truck)

# --------------------------------------------------
# LOAD SITES
# --------------------------------------------------

for lsc in config["load_sites"]:

    load_site = LoadSite(
        name=lsc["name"],
        position=lsc["position"]
    )

    for sc in lsc["shovels"]:

        shovel = Shovel(
            name=sc["name"],
            shovel_tons=sc["tons"],
            shovel_cycle_time=sc["cycle_time"],
            position_offset=sc["position_offset"]
        )

        load_site.add_shovel(shovel)

    load_site.add_parkinglot(
        position_offset=lsc["parkinglot"]["position_offset"],
        name=lsc["parkinglot"]["name"]
    )

    mine.add_load_site(load_site)

# --------------------------------------------------
# DUMP SITES
# --------------------------------------------------

for dsc in config["dump_sites"]:

    dump_site = DumpSite(
        dsc["name"],
        position=dsc["position"]
    )

    for dc in dsc["dumpers"]:

        for i in range(dc["count"]):

            dumper = Dumper(
                name=f"{dsc['name']}-pt{i}",
                dumper_cycle_time=dc["cycle_time"],
                position_offset=dc["position_offset"]
            )

            dump_site.add_dumper(dumper)

    dump_site.add_parkinglot(
        position_offset=dsc["parkinglot"]["position_offset"],
        name=dsc["parkinglot"]["name"]
    )

    mine.add_dump_site(dump_site)

# --------------------------------------------------
# ROAD
# --------------------------------------------------

l2d = np.array(
    config["road"]["l2d_road_matrix"]
)

d2l = np.array(
    config["road"]["d2l_road_matrix"]
)

road = Road(
    l2d_road_matrix=l2d,
    d2l_road_matrix=d2l,
    charging_to_load_road_matrix=
    config["road"]["charging_to_load_road_matrix"]
)

mine.add_road(road)
mine.add_charging_site(charging_site)

# --------------------------------------------------
# RUN SIMULATION
# --------------------------------------------------

print("Running OpenMines Simulation...")

ticks = mine.start(
    total_time=config["sim_time"]
)

print("Simulation Complete")

# --------------------------------------------------
# SAVE OUTPUT
# --------------------------------------------------

output_file = RAW_DIR / "simulation_output.pkl"

with open(output_file, "wb") as f:
    pickle.dump(ticks, f)

print(f"Saved: {output_file}")

# --------------------------------------------------
# SUMMARY
# --------------------------------------------------

print("\nSUMMARY")

print(
    ticks["summary"]
)


import pickle

event_logs = {}

for truck in mine.trucks:

    truck_events = []

    for event_time, event in truck.event_pool.event_set.items():

        truck_events.append({
            "event_time": event_time,
            "event_type": event.event_type,
            "info": event.info
        })

    event_logs[truck.name] = truck_events

with open(
    "data/raw/operation_events.pkl",
    "wb"
) as f:

    pickle.dump(event_logs, f)

print(
    "Saved: data/raw/operation_events.pkl"
)