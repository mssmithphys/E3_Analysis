import pandas as pd
from pathlib import Path

# -------------------------------
# User settings
# -------------------------------

runs = [35]

#runs = [3128,3129,3130,3132,3133,3134]

#runs = [3041,3042,3043,3044,3045,3046,3047,3048,3049,3050,3051,3052,3053,3054,3055,3056,3057,3058,3059,3060,3061,3062,3063,
#        3064,3065,3066,3068,3069,3070,3071,3072,3073,3074,3075,3076,3077,3078,3079,3080,3081,3082,3083,3084,3085,3086,3087,
#        3088,3089,3090,3091,3092,3093,3095,3096,3098,3099,3100,3101,3102,3103,3106,3107,3108,3109,3110,3111,3112,3113,3114,
#        3115,3116,3117]

#runs = [2284,2292,2293,2295,2296,2299,2300,2302,2303,2304,2305,2306,2307,2308,2309,2310,2311,2316,2317,2318,2319,2320,2321,
#        2323,2324,2325,2326,2327,2328,2329,2330,2331,2332,2334,2336,2337,2338,2339,2340,2342,2343,2344,2346,2347,2348,2349,
#        2353,2356,2357,2358,2359,2361,2362,2363,2364,2365,2366,2367,2368]   # put your run numbers here

#runs = [2379]

#runs = [2654, 2655, 2656, 2657, 2658, 2659, 2660, 2661, 2662, 2663, 2664, 2665, 2666, 2667, 2668, 2669, 2670, 2671, 2672,
#        2673, 2674, 2675, 2676, 2677, 2678, 2679, 2680, 2681, 2682, 2683, 2684, 2685, 2686, 2687, 2688, 2689, 2690, 2691,
#        2692, 2693, 2694, 2695, 2696, 2697, 2698, 2699, 2700, 2701, 2702, 2703, 2704, 2705, 2706, 2707, 2708, 2709, 2710,
#        2711, 2712, 2713, 2714, 2715, 2716, 2717, 2718, 2719, 2720, 2721, 2722, 2723, 2724, 2725, 2726, 2727, 2728, 2729,
#        2730, 2731, 2732, 2733, 2734, 2735, 2736, 2737, 2738, 2739, 2740, 2741, 2742, 2743]

input_dir = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/runs_hdf5")
output_dir = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/processed_runs")

dssd_map_file = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/dssd_map.csv")
det_map_file = Path("/Users/kenzie/Documents/SECAR/E3_Analysis/MapFile.txt")

output_dir.mkdir(parents=True, exist_ok=True)


# -------------------------------
# Load detector maps once
# -------------------------------

dssd_map = pd.read_csv(dssd_map_file, sep=r"\s+")

dssd_map["det"] = (
    dssd_map["side"].astype(str) + "-" +
    dssd_map["strip"].astype(str)
)

dssd_map = dssd_map[["crate", "slot", "channel", "det"]]


det_map1 = pd.read_csv(det_map_file, sep=r"\s+")
det_map1 = det_map1[["crate", "slot", "channel", "det"]]


det_map = pd.concat(
    [dssd_map, det_map1],
    ignore_index=True
)


# -------------------------------
# Function to process one run
# -------------------------------

def process_run(runnum):
    infile = input_dir / f"run{runnum}.h5"
    outfile = output_dir / f"run{runnum}.h5"

    print(f"\nProcessing run {runnum}")
    print(f"Input:  {infile}")
    print(f"Output: {outfile}")

    if not infile.exists():
        print(f"WARNING: file does not exist, skipping run {runnum}")
        return

    with pd.HDFStore(infile, mode="r") as store:
        df = store.select("raw_data/basic_info")

    hits = df.merge(
        det_map,
        on=["crate", "slot", "channel"],
        how="left"
    )

    hits = hits[["det", "energy", "time"]]

    # Optional but recommended: remove unmapped detector hits
    missing = hits["det"].isna().sum()
    if missing > 0:
        print(f"WARNING: {missing} hits had no detector mapping")

    hits = hits.dropna(subset=["det"])

    hits.to_hdf(
        outfile,
        key="hits",
        mode="w"
    )

    print(f"Saved {len(hits)} hits")


# -------------------------------
# Process all requested runs
# -------------------------------

for runnum in runs:
    process_run(runnum)