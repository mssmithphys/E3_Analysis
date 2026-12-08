import pandas as pd
import numpy as np
from pathlib import Path

runs = [2342]
name = "FPgroup_14"

processed_dir = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/processed_runs")
output_dir = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/EventBuilt_Runs/" + name)
output_dir.mkdir(parents=True, exist_ok=True)

bgo_cal_path = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/calibrations/BGO_cal_2284.txt")
#bgo_cal_path = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/calibrations/CalibCurve.csv")
siscat_cal_path = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/calibrations/siscat_calibration.csv")
dssd_cal_path = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/calibrations/dssd_cal_postexp.csv")
ic_cal_path = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/calibrations/IC_cal.csv")
mcp_cal_path = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/calibrations/mcp_calibrations.csv")

bgo_cal = pd.read_csv(bgo_cal_path)
siscat_cal = pd.read_csv(siscat_cal_path)
dssd_cal = pd.read_csv(dssd_cal_path)
ic_cal = pd.read_csv(ic_cal_path)
mcp_cal = pd.read_csv(mcp_cal_path)

cal = pd.concat([bgo_cal, siscat_cal, dssd_cal, ic_cal, mcp_cal], ignore_index=True)

all_hits = []

event_offset = 0

def assign_event_ids(df, time_col="time", window=5000):
    df = df.sort_values(time_col).copy()

    times = df[time_col].to_numpy()
    event_ids = np.zeros(len(df), dtype=np.int64)
    event_times = np.zeros(len(df), dtype=times.dtype)

    current_event = 0
    event_start_time = times[0]

    for i in range(1, len(times)):
        if times[i] - event_start_time > window:
            current_event += 1
            event_start_time = times[i]

        event_ids[i] = current_event
        event_times[i] = times[i] - event_start_time

    df["event_id"] = event_ids
    df["event_time"] = event_times
    return df

rng=np.random.default_rng()

for run in runs:
    infile = processed_dir/ f"run{run}.h5"
    print(f"Processing {infile}")

    df = pd.read_hdf(infile, key="hits").copy()
    df = assign_event_ids(df, time_col="time", window=5000)

    df["event_id"] += event_offset
    event_offset = df["event_id"].max() + 1

    all_hits.append(df)

combined = pd.concat(all_hits, ignore_index=True)
combined = combined.merge(cal, on="det", how="left")

has_cal = combined["slope"].notna() & combined["offset"].notna() & combined["thresh"].notna() & (combined["energy"] > combined["thresh"])

combined["energy_cal"] = np.nan
combined.loc[has_cal, "energy_cal"] = (
    combined.loc[has_cal, "slope"].to_numpy()
    * (
        combined.loc[has_cal, "energy"].to_numpy()
        + rng.uniform(0, 1, size=has_cal.sum())
    )
    + combined.loc[has_cal, "offset"].to_numpy()
)

outfile = output_dir / "run.h5"
combined.to_hdf(outfile, key="hits", mode="w")

print("Done!")
print(f"Saved {len(combined)} hits to {outfile}")