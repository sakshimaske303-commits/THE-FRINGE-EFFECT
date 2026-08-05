"""
cluster_area_2025_clipped.py
------------------------------
Same as cluster_area_2025.py, but first CLIPS the raster to the
Bengaluru_Urban_Boundary shapefile. This removes the pixels outside
the actual study area (which were showing up as fake 'cluster 0').

Run from the Bengaluru_Evolution folder:
    python scripts\\cluster_area_2025_clipped.py
"""

import rasterio
from rasterio.mask import mask
import geopandas as gpd
import numpy as np
import pandas as pd

raster_path = "raw/unsupervised/Bengaluru_Unsupervised_2025.tif"
boundary_path = "boundary/Bengaluru_Urban_Boundary.shp"

cluster_names = {
    1: "Bare / Fallow Agricultural Soil",
    2: "Dense Urban Built-up",
    3: "Dense Urban Built-up",   # merged with cluster 2
    4: "Sparse Vegetation / Dry Scrub-Grassland",
    5: "Mixed Impervious-Bare Surface",
    6: "Water Bodies",
    7: "Dense Vegetation / Tree Canopy",
}

# ---- Load the boundary shapefile ----
boundary = gpd.read_file(boundary_path)

with rasterio.open(raster_path) as src:
    # Reproject boundary to match raster CRS, if needed
    if boundary.crs != src.crs:
        boundary = boundary.to_crs(src.crs)

    # geometries must be passed as a list of shapely geometries
    geoms = boundary.geometry.values

    # mask() clips the raster to the shape; pixels outside become nodata
    clipped, clipped_transform = mask(src, geoms, crop=True, nodata=255)

    pixel_width = clipped_transform[0]
    pixel_height = -clipped_transform[4]
    crs = src.crs

band = clipped[0]  # mask() returns a 3D array (bands, rows, cols) — take band 1

print(f"Raster CRS: {crs}")
print(f"Pixel size (as stored): {pixel_width} x {pixel_height}")

# ---- Mask out nodata (255) AND the old fake cluster-0 border pixels ----
# After clipping, anything outside the boundary is 255 (our chosen nodata).
# Real cluster values are 0-7, but we already confirmed cluster 0 never
# holds real data, so we exclude both 255 and 0 here.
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
        "Category": cluster_names.get(int(val), "Unknown"),
        "Pixel_Count": int(count),
        "Area_Hectares": round(area_ha, 2),
        "Area_SqKm": round(area_ha / 100, 3),
    })

df = pd.DataFrame(rows).sort_values("Area_Hectares", ascending=False)
print(df.to_string(index=False))

total_ha = df["Area_Hectares"].sum()
print(f"\nTotal classified area: {round(total_ha, 2)} hectares ({round(total_ha/100, 2)} sq km)")

output_path = "outputs/cluster_area_2025_clipped.csv"
df.to_csv(output_path, index=False)
print(f"Saved results to {output_path}")