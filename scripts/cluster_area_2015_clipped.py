"""
cluster_area_2015_clipped.py
------------------------------
Same approach as cluster_area_2025_clipped.py, but for the 2015
unsupervised layer (Landsat 8, 30m). Cluster IDs are independent
of 2025 -- names below come from the separate 2015 decoding table.

Run from the Bengaluru_Evolution folder:
    python scripts\\cluster_area_2015_clipped.py
"""

import rasterio
from rasterio.mask import mask
import geopandas as gpd
import numpy as np
import pandas as pd

raster_path = "raw/unsupervised/Bengaluru_Unsupervised_2015.tif"
boundary_path = "boundary/Bengaluru_Urban_Boundary.shp"

# ---- 2015 cluster mapping (from the separate 2015 decoding table) ----
# NOTE: fill in the correct ID -> color -> category mapping below.
# Use Raster > Identify Pixel in QGIS on a sample of each color patch
# to confirm which integer ID corresponds to which color, then match
# against the table:
#   Light Purple -> Water Bodies
#   Cyan/Light Blue -> Bare / Open Ground
#   Red -> Dense Urban Built-up / Settlements
#   Orange -> Dense Vegetation / Forest Canopy
#   Blue -> Sparse Vegetation / Agricultural-Grassland
#   Magenta/Pink -> Mixed Transitional Land (Peri-urban Dev / Fallow-Agri Mix)
cluster_names_2015 = {
    1: "Bare / Open Ground",
    2: "Ambiguous - Mixed Dark Surface (Quarry Shadow / Dense Canopy)",
    3: "Dense Urban Built-up / Settlements",
    4: "Sparse Vegetation / Agricultural-Grassland",
    5: "Mixed Transitional Land (Peri-urban Dev / Fallow-Agri Mix)",
    6: "Water Bodies",
    7: "Dense Vegetation / Forest Canopy",
}

boundary = gpd.read_file(boundary_path)

with rasterio.open(raster_path) as src:
    if boundary.crs != src.crs:
        boundary = boundary.to_crs(src.crs)

    geoms = boundary.geometry.values
    clipped, clipped_transform = mask(src, geoms, crop=True, nodata=255)

    pixel_width = clipped_transform[0]
    pixel_height = -clipped_transform[4]
    crs = src.crs

band = clipped[0]

print(f"Raster CRS: {crs}")
print(f"Pixel size (as stored): {pixel_width} x {pixel_height}")
print("Unique raw values in clipped raster:", np.unique(band))
print("^ Use this list to double-check the cluster_names_2015 mapping above.\n")

valid_mask = (band != 255) & (band != 0)

values, counts = np.unique(band[valid_mask], return_counts=True)

meters_per_deg_lat = 110574
meters_per_deg_lon = 108436
pixel_area_m2 = (pixel_width * meters_per_deg_lon) * (pixel_height * meters_per_deg_lat)
pixel_area_ha = pixel_area_m2 / 10000

rows = []
for val, count in zip(values, counts):
    area_ha = count * pixel_area_ha
    rows.append({
        "Cluster_ID": int(val),
        "Category": cluster_names_2015.get(int(val), "Unknown -- check mapping"),
        "Pixel_Count": int(count),
        "Area_Hectares": round(area_ha, 2),
        "Area_SqKm": round(area_ha / 100, 3),
    })

df = pd.DataFrame(rows).sort_values("Area_Hectares", ascending=False)
print(df.to_string(index=False))

total_ha = df["Area_Hectares"].sum()
print(f"\nTotal classified area: {round(total_ha, 2)} hectares ({round(total_ha/100, 2)} sq km)")

output_path = "outputs/cluster_area_2015_clipped.csv"
df.to_csv(output_path, index=False)
print(f"Saved results to {output_path}")