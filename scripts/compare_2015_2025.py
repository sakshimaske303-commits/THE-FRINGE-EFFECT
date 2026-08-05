"""
compare_2015_2025.py
----------------------
Combines cluster_area_2015_clipped.csv and cluster_area_2025_clipped.csv
into one side-by-side comparison table. Category names differ slightly
between years (since K-means was run independently), so this script
maps each year's categories onto a shared set of broad labels before
comparing.

Run from the Bengaluru_Evolution folder:
    python scripts\\compare_2015_2025.py
"""

import pandas as pd

df_2015 = pd.read_csv("outputs/cluster_area_2015_clipped.csv")
df_2025 = pd.read_csv("outputs/cluster_area_2025_clipped.csv")

# ---- Map each year's category names onto a shared set of broad labels ----
map_2015 = {
    "Bare / Open Ground": "Bare / Fallow Ground",
    "Ambiguous - Mixed Dark Surface (Quarry Shadow / Dense Canopy)": "Ambiguous / Mixed Dark Surface (2015 only)",
    "Dense Urban Built-up / Settlements": "Dense Urban Built-up",
    "Sparse Vegetation / Agricultural-Grassland": "Sparse Vegetation / Scrub-Grassland",
    "Mixed Transitional Land (Peri-urban Dev / Fallow-Agri Mix)": "Sparse Vegetation / Scrub-Grassland",
    "Water Bodies": "Water Bodies",
    "Dense Vegetation / Forest Canopy": "Dense Vegetation / Tree Canopy",
}

map_2025 = {
    "Bare / Fallow Agricultural Soil": "Bare / Fallow Ground",
    "Dense Urban Built-up": "Dense Urban Built-up",  # covers merged cluster 2+3
    "Sparse Vegetation / Dry Scrub-Grassland": "Sparse Vegetation / Scrub-Grassland",
    "Mixed Impervious-Bare Surface": "Mixed Impervious-Bare Surface (2025 only)",
    "Water Bodies": "Water Bodies",
    "Dense Vegetation / Tree Canopy": "Dense Vegetation / Tree Canopy",
}

df_2015["Shared_Category"] = df_2015["Category"].map(map_2015)
df_2025["Shared_Category"] = df_2025["Category"].map(map_2025)

# ---- 2025 has cluster 2 and 3 both mapped to "Dense Urban Built-up" -- sum them ----
sums_2015 = df_2015.groupby("Shared_Category")["Area_SqKm"].sum().reset_index()
sums_2025 = df_2025.groupby("Shared_Category")["Area_SqKm"].sum().reset_index()

sums_2015 = sums_2015.rename(columns={"Area_SqKm": "2015_SqKm"})
sums_2025 = sums_2025.rename(columns={"Area_SqKm": "2025_SqKm"})

# ---- Merge on the shared category, keeping categories unique to either year ----
comparison = pd.merge(sums_2015, sums_2025, on="Shared_Category", how="outer")

comparison["2015_SqKm"] = comparison["2015_SqKm"].fillna(0)
comparison["2025_SqKm"] = comparison["2025_SqKm"].fillna(0)

comparison["Change_SqKm"] = comparison["2025_SqKm"] - comparison["2015_SqKm"]
comparison["Change_Percent"] = comparison.apply(
    lambda row: round(100 * row["Change_SqKm"] / row["2015_SqKm"], 1) if row["2015_SqKm"] > 0 else float("nan"),
    axis=1
)

comparison = comparison.sort_values("2025_SqKm", ascending=False)

print(comparison.to_string(index=False))

output_path = "outputs/comparison_2015_2025.csv"
comparison.to_csv(output_path, index=False)
print(f"\nSaved comparison to {output_path}")

print("\nNOTE: 'Mixed Transitional Land' (2015) was merged into 'Sparse Vegetation /")
print("Scrub-Grassland' after an NDVI check showed its pixels sit in a tight,")
print("uniformly sparsely-vegetated range (5th-95th percentile: 0.25-0.38) with")
print("no natural split point -- it does not represent genuinely bare ground.")
print("'Ambiguous / Mixed Dark Surface (2015 only)' still has no direct 2025")
print("equivalent and 'Mixed Impervious-Bare Surface (2025 only)' has no direct")
print("2015 equivalent -- these two remain a methodology caveat rather than")
print("real land-cover change.")