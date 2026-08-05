"""
cluster_area_2025.py
---------------------
Reads Bengaluru_Unsupervised_2025.tif, counts pixels per cluster ID,
and converts pixel counts into real-world area (hectares).

Run from the Bengaluru_Evolution folder:
    python scripts\\cluster_area_2025.py
"""

import rasterio
import numpy as np
import pandas as pd

# ---- Path to the 2025 unsupervised raster ----
raster_path = "raw/unsupervised/Bengaluru_Unsupervised_2025.tif"

# ---- Cluster name mapping (from your visual decoding) ----
cluster_names = {
    0: "N/A (never populated)",
    1: "Bare / Fallow Agricultural Soil",
    2: "Dense Urban Built-up",
    3: "Dense Urban Built-up",   # merged with cluster 2
    4: "Sparse Vegetation / Dry Scrub-Grassland",
    5: "Mixed Impervious-Bare Surface",
    6: "Water Bodies",
    7: "Dense Vegetation / Tree Canopy",
}

with rasterio.open(raster_path) as src:
    band = src.read(1)                      # read the single 'cluster' band
    nodata = src.nodata                      # nodata value, if any
    pixel_width = src.transform[0]           # pixel size in the X direction (meters, since CRS is projected... see note below)
    pixel_height = -src.transform[4]         # pixel size in the Y direction
    crs = src.crs

print(f"Raster CRS: {crs}")
print(f"Pixel size (as stored): {pixel_width} x {pixel_height}")
print("NOTE: This raster is in EPSG:4326 (degrees, not meters).")
print("      Area calculated below using an approximate meters-per-degree")
print("      conversion for Bengaluru's latitude — see PIXEL_AREA_M2 below.\n")

# ---- Handle nodata: mask it out before counting ----
valid_mask = band != nodata if nodata is not None else np.ones_like(band, dtype=bool)

# ---- Count pixels per unique cluster value ----
values, counts = np.unique(band[valid_mask], return_counts=True)

# ---- Approximate pixel area ----
# Bengaluru is at ~13°N. At this latitude:
#   1 degree latitude  ≈ 110,574 m
#   1 degree longitude ≈ 108,436 m (110,320 * cos(13°))
# Since the 2025 raster is Sentinel-2 at 10m resolution reprojected to
# EPSG:4326, pixel_width/height are in degrees, not meters.
# We convert degrees -> meters using the above approximation.
meters_per_deg_lat = 110574
meters_per_deg_lon = 108436

pixel_area_m2 = (pixel_width * meters_per_deg_lon) * (pixel_height * meters_per_deg_lat)
pixel_area_ha = pixel_area_m2 / 10000  # 1 hectare = 10,000 m²

# ---- Build results table ----
rows = []
for val, count in zip(values, counts):
    area_ha = count * pixel_area_ha
    rows.append({
        "Cluster_ID": int(val),
        "Category": cluster_names.get(int(val), "Unknown"),
        "Pixel_Count": int(count),
        "Area_Hectares": round(area_ha, 2),
        "Area_SqKm": round(area_ha / 100, 3),
    })

df = pd.DataFrame(rows).sort_values("Area_Hectares", ascending=False)

print(df.to_string(index=False))

# ---- Save to CSV for later use ----
output_path = "outputs/cluster_area_2025.csv"
df.to_csv(output_path, index=False)
print(f"\nSaved results to {output_path}")