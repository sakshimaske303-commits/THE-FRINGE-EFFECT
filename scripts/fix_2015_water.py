"""
fix_2015_water.py
------------------
The 2015 unsupervised classification has an ambiguous cluster (ID 2)
that mixes two spectrally-similar dark surfaces: quarry/excavation
shadow and dense forest canopy shadow. It's suspected some actual
water pixels also fell into this cluster (water and deep shadow both
read as low-reflectance at 30m).

This script uses NDWI to check: within cluster 2's pixels, how many
have NDWI > 0 (indicating likely water)? Those get added to the
water total; the rest stay in the "ambiguous" bucket.

Run from the Bengaluru_Evolution folder:
    python scripts\\fix_2015_water.py
"""

import rasterio
from rasterio.mask import mask
from rasterio.warp import reproject, Resampling
import geopandas as gpd
import numpy as np

cluster_path = "raw/unsupervised/Bengaluru_Unsupervised_2015.tif"
ndwi_path = "raw/indices/Bengaluru_NDWI_2015.tif"
boundary_path = "boundary/Bengaluru_Urban_Boundary.shp"

boundary = gpd.read_file(boundary_path)

# ---- Step 1: clip the cluster raster (same as before) ----
with rasterio.open(cluster_path) as src:
    if boundary.crs != src.crs:
        boundary_c = boundary.to_crs(src.crs)
    else:
        boundary_c = boundary
    geoms = boundary_c.geometry.values
    cluster_clipped, cluster_transform = mask(src, geoms, crop=True, nodata=255)
    cluster_crs = src.crs
    cluster_meta = src.meta.copy()

cluster_band = cluster_clipped[0]

# ---- Step 2: clip the NDWI raster ----
with rasterio.open(ndwi_path) as src:
    if boundary.crs != src.crs:
        boundary_n = boundary.to_crs(src.crs)
    else:
        boundary_n = boundary
    geoms_n = boundary_n.geometry.values
    ndwi_clipped, ndwi_transform = mask(src, geoms_n, crop=True, nodata=-9999)
    ndwi_crs = src.crs

ndwi_band = ndwi_clipped[0]

# ---- Step 3: if the two rasters have different pixel grids (likely,
# since NDWI may come from Sentinel-2 at a different resolution than
# the Landsat-based cluster raster), reproject NDWI onto the cluster
# raster's grid so every pixel lines up 1-to-1. ----
if ndwi_band.shape != cluster_band.shape:
    print(f"Grids differ: cluster {cluster_band.shape} vs NDWI {ndwi_band.shape}")
    print("Reprojecting NDWI onto the cluster raster's grid...")
    ndwi_aligned = np.empty(cluster_band.shape, dtype=np.float32)
    reproject(
        source=ndwi_band,
        destination=ndwi_aligned,
        src_transform=ndwi_transform,
        src_crs=ndwi_crs,
        dst_transform=cluster_transform,
        dst_crs=cluster_crs,
        resampling=Resampling.bilinear,
    )
    ndwi_band = ndwi_aligned

# ---- Step 4: within cluster 2, split by NDWI ----
cluster2_mask = cluster_band == 2
ndwi_in_cluster2 = ndwi_band[cluster2_mask]

likely_water = np.sum(ndwi_in_cluster2 > 0)
likely_shadow = np.sum(ndwi_in_cluster2 <= 0)
total_cluster2 = cluster2_mask.sum()

print(f"\nCluster 2 total pixels: {total_cluster2}")
print(f"  Likely water (NDWI > 0):  {likely_water}  ({100*likely_water/total_cluster2:.1f}%)")
print(f"  Likely shadow (NDWI <=0): {likely_shadow}  ({100*likely_shadow/total_cluster2:.1f}%)")

# ---- Step 5: convert to area ----
pixel_width = cluster_transform[0]
pixel_height = -cluster_transform[4]
meters_per_deg_lat = 110574
meters_per_deg_lon = 108436
pixel_area_ha = (pixel_width * meters_per_deg_lon) * (pixel_height * meters_per_deg_lat) / 10000

water_from_cluster2_ha = likely_water * pixel_area_ha
shadow_remaining_ha = likely_shadow * pixel_area_ha

print(f"\nAdditional water area recovered from cluster 2: {round(water_from_cluster2_ha, 2)} ha")
print(f"Remaining genuinely ambiguous (shadow) area: {round(shadow_remaining_ha, 2)} ha")

# ---- Step 6: corrected water total ----
# Original water-only total (cluster 6) from the earlier script: 17.16 sq km = 1715.68 ha
original_water_ha = 1715.68
corrected_water_ha = original_water_ha + water_from_cluster2_ha
print(f"\nOriginal water total (cluster 6 only): {original_water_ha} ha ({original_water_ha/100:.2f} sq km)")
print(f"Corrected water total (cluster 6 + NDWI-confirmed cluster 2): "
      f"{round(corrected_water_ha, 2)} ha ({round(corrected_water_ha/100, 2)} sq km)")