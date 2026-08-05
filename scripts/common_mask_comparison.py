"""
common_mask_comparison.py
----------------------------
Fixes the differential-NoData issue: 2015 has 5.4% NoData, 2025 has
13.9% NoData, so the raw area comparison used slightly different
"total analyzable area" denominators per year.

This script:
1. Reprojects the 2025 cluster raster onto the 2015 raster's grid
   using NEAREST NEIGHBOR (not bilinear -- cluster IDs are categorical
   labels, not continuous values, so averaging them would be meaningless).
2. Builds a valid-pixel mask for each year (excluding NoData=255 and
   the unpopulated/cloud-masked value=0).
3. Takes the INTERSECTION of both masks -- only pixels valid in BOTH
   years are kept.
4. Recomputes each year's category areas restricted to that common mask,
   so both years are being compared over the exact same physical area.

Run from the project folder:
    python scripts\\common_mask_comparison.py
"""

import rasterio
from rasterio.mask import mask
from rasterio.warp import reproject, Resampling
import geopandas as gpd
import numpy as np
import pandas as pd

cluster_2015_path = "raw/unsupervised/Bengaluru_Unsupervised_2015.tif"
cluster_2025_path = "raw/unsupervised/Bengaluru_Unsupervised_2025.tif"
boundary_path = "boundary/Bengaluru_Urban_Boundary.shp"

boundary = gpd.read_file(boundary_path)

# ---- Category name mappings (from the finalized decoding tables) ----
names_2015 = {
    1: "Bare / Fallow Ground",
    2: "Ambiguous / Mixed Dark Surface (2015 only)",
    3: "Dense Urban Built-up",
    4: "Sparse Vegetation / Scrub-Grassland",
    5: "Sparse Vegetation / Scrub-Grassland",
    6: "Water Bodies",
    7: "Dense Vegetation / Tree Canopy",
}

names_2025 = {
    1: "Bare / Fallow Ground",
    2: "Dense Urban Built-up",
    3: "Dense Urban Built-up",
    4: "Sparse Vegetation / Scrub-Grassland",
    5: "Mixed Impervious-Bare Surface (2025 only)",
    6: "Water Bodies",
    7: "Dense Vegetation / Tree Canopy",
}

# ---- Step 1: clip 2015 (this becomes the reference grid, since it's coarser) ----
with rasterio.open(cluster_2015_path) as src:
    b15 = boundary.to_crs(src.crs) if boundary.crs != src.crs else boundary
    band_2015, transform_2015 = mask(src, b15.geometry.values, crop=True, nodata=255)
    crs_2015 = src.crs

band_2015 = band_2015[0]

# ---- Step 2: clip 2025 ----
with rasterio.open(cluster_2025_path) as src:
    b25 = boundary.to_crs(src.crs) if boundary.crs != src.crs else boundary
    band_2025_raw, transform_2025 = mask(src, b25.geometry.values, crop=True, nodata=255)
    crs_2025 = src.crs

band_2025_raw = band_2025_raw[0]

# ---- Step 3: reproject 2025 onto the 2015 grid using NEAREST NEIGHBOR ----
# (categorical cluster IDs must never be averaged/interpolated)
band_2025_aligned = np.full(band_2015.shape, 255, dtype=band_2025_raw.dtype)
reproject(
    source=band_2025_raw,
    destination=band_2025_aligned,
    src_transform=transform_2025,
    src_crs=crs_2025,
    dst_transform=transform_2015,
    dst_crs=crs_2015,
    resampling=Resampling.nearest,
)

# ---- Step 4: build valid masks and take the intersection ----
valid_2015 = (band_2015 != 255) & (band_2015 != 0)
valid_2025 = (band_2025_aligned != 255) & (band_2025_aligned != 0)
common_valid = valid_2015 & valid_2025

print(f"2015 valid pixels: {valid_2015.sum()}")
print(f"2025 valid pixels (reprojected to 2015 grid): {valid_2025.sum()}")
print(f"Common valid pixels (intersection): {common_valid.sum()}")

# ---- Step 5: compute area per pixel on the 2015 (reference) grid ----
pixel_width = transform_2015[0]
pixel_height = -transform_2015[4]
meters_per_deg_lat = 110574
meters_per_deg_lon = 108436
pixel_area_sqkm = (pixel_width * meters_per_deg_lon) * (pixel_height * meters_per_deg_lat) / 1_000_000

common_area_sqkm = common_valid.sum() * pixel_area_sqkm
print(f"\nTotal common analyzable area: {round(common_area_sqkm, 2)} sq km "
      f"(vs 2181.51 sq km full district)")

# ---- Step 6: category-wise area within the common mask, for both years ----
def summarize(band, names_map, mask_):
    vals = band[mask_]
    unique, counts = np.unique(vals, return_counts=True)
    rows = []
    for v, c in zip(unique, counts):
        cat = names_map.get(int(v), f"Unknown ID {v}")
        rows.append({"Category": cat, "Area_SqKm": c * pixel_area_sqkm})
    df = pd.DataFrame(rows).groupby("Category")["Area_SqKm"].sum().reset_index()
    return df

df_2015 = summarize(band_2015, names_2015, common_valid).rename(columns={"Area_SqKm": "2015_SqKm"})
df_2025 = summarize(band_2025_aligned, names_2025, common_valid).rename(columns={"Area_SqKm": "2025_SqKm"})

comparison = pd.merge(df_2015, df_2025, on="Category", how="outer").fillna(0)
comparison["Change_SqKm"] = comparison["2025_SqKm"] - comparison["2015_SqKm"]
comparison["Change_Percent"] = comparison.apply(
    lambda r: round(100 * r["Change_SqKm"] / r["2015_SqKm"], 1) if r["2015_SqKm"] > 0 else float("nan"),
    axis=1
)
comparison = comparison.sort_values("2025_SqKm", ascending=False)

print("\n--- Common-mask comparison (both years restricted to identical valid area) ---")
print(comparison.to_string(index=False))

comparison.to_csv("outputs/comparison_common_mask.csv", index=False)
print("\nSaved to outputs/comparison_common_mask.csv")