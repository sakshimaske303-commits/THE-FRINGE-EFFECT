"""
fix_2015_transitional.py
--------------------------
Cluster 5 ("Mixed Transitional Land") in the 2015 classification covers
~503 sq km (about a quarter of the city) -- too large and heterogeneous
to treat as one category. It was visually confirmed to contain both
bare/development plots and cultivated-fallow agricultural fields.

This script uses NDVI to split cluster 5's pixels into two groups:
  - NDVI > 0.2  -> vegetated enough to count as Sparse Vegetation
  - NDVI <= 0.2 -> bare enough to count as Bare/Fallow Ground

The 0.2 threshold is a common general-purpose cutoff between bare/built
surfaces and vegetated land; it's a reasonable starting point here, not
a precisely calibrated value -- worth noting as an assumption if this
number goes into the final report.

Run from the Bengaluru_Evolution folder:
    python scripts\\fix_2015_transitional.py
"""

import rasterio
from rasterio.mask import mask
from rasterio.warp import reproject, Resampling
import geopandas as gpd
import numpy as np

cluster_path = "raw/unsupervised/Bengaluru_Unsupervised_2015.tif"
ndvi_path = "raw/indices/Bengaluru_NDVI_2015.tif"
boundary_path = "boundary/Bengaluru_Urban_Boundary.shp"

boundary = gpd.read_file(boundary_path)

# ---- Clip the cluster raster ----
with rasterio.open(cluster_path) as src:
    boundary_c = boundary.to_crs(src.crs) if boundary.crs != src.crs else boundary
    cluster_clipped, cluster_transform = mask(src, boundary_c.geometry.values, crop=True, nodata=255)
    cluster_crs = src.crs

cluster_band = cluster_clipped[0]

# ---- Clip the NDVI raster ----
with rasterio.open(ndvi_path) as src:
    boundary_n = boundary.to_crs(src.crs) if boundary.crs != src.crs else boundary
    ndvi_clipped, ndvi_transform = mask(src, boundary_n.geometry.values, crop=True, nodata=-9999)
    ndvi_crs = src.crs

ndvi_band = ndvi_clipped[0]

# ---- Align grids if they differ ----
if ndvi_band.shape != cluster_band.shape:
    print(f"Grids differ: cluster {cluster_band.shape} vs NDVI {ndvi_band.shape}")
    print("Reprojecting NDVI onto the cluster raster's grid...")
    ndvi_aligned = np.empty(cluster_band.shape, dtype=np.float32)
    reproject(
        source=ndvi_band,
        destination=ndvi_aligned,
        src_transform=ndvi_transform,
        src_crs=ndvi_crs,
        dst_transform=cluster_transform,
        dst_crs=cluster_crs,
        resampling=Resampling.bilinear,
    )
    ndvi_band = ndvi_aligned

# ---- Diagnostic: check NDVI value range before trusting the threshold ----
print(f"\nNDVI value range in this raster: min={np.nanmin(ndvi_band):.3f}, "
      f"max={np.nanmax(ndvi_band):.3f}, mean={np.nanmean(ndvi_band):.3f}")
print("If min/max are far outside -1 to 1 (e.g. in the hundreds or thousands),")
print("this NDVI is scaled differently and the 0.2 threshold below is invalid --")
print("stop here and report the range before proceeding.\n")

# ---- Split cluster 5 by NDVI ----
NDVI_THRESHOLD = 0.2
cluster5_mask = cluster_band == 5
ndvi_in_cluster5 = ndvi_band[cluster5_mask]

# ---- Show the NDVI distribution WITHIN cluster 5 specifically, to pick a
# data-driven threshold instead of guessing ----
percentiles = [5, 10, 25, 50, 75, 90, 95]
pvals = np.percentile(ndvi_in_cluster5, percentiles)
print("NDVI percentiles within cluster 5 only (nodata-free subset):")
for p, v in zip(percentiles, pvals):
    print(f"  {p}th percentile: {v:.3f}")
print("Use this spread to judge whether 0.2 is a reasonable cut point,")
print("or whether a higher threshold (e.g. 0.3-0.35) better separates")
print("genuinely bare plots from vegetated/fallow ones.\n")

vegetated = np.sum(ndvi_in_cluster5 > NDVI_THRESHOLD)
bare = np.sum(ndvi_in_cluster5 <= NDVI_THRESHOLD)
total_cluster5 = cluster5_mask.sum()

pixel_width = cluster_transform[0]
pixel_height = -cluster_transform[4]
meters_per_deg_lat = 110574
meters_per_deg_lon = 108436
pixel_area_ha = (pixel_width * meters_per_deg_lon) * (pixel_height * meters_per_deg_lat) / 10000

vegetated_ha = vegetated * pixel_area_ha
bare_ha = bare * pixel_area_ha

print(f"\nCluster 5 (Mixed Transitional Land) total pixels: {total_cluster5}")
print(f"  NDVI > {NDVI_THRESHOLD} (-> Sparse Vegetation): {vegetated}  "
      f"({100*vegetated/total_cluster5:.1f}%)  = {round(vegetated_ha,2)} ha ({round(vegetated_ha/100,2)} sq km)")
print(f"  NDVI <= {NDVI_THRESHOLD} (-> Bare/Fallow Ground): {bare}  "
      f"({100*bare/total_cluster5:.1f}%)  = {round(bare_ha,2)} ha ({round(bare_ha/100,2)} sq km)")

# ---- Recompute corrected 2015 totals ----
# Original values from cluster_area_2015_clipped.csv
orig_sparse_veg_ha = 53721.88
orig_bare_ha = 27662.35

corrected_sparse_veg_ha = orig_sparse_veg_ha + vegetated_ha
corrected_bare_ha = orig_bare_ha + bare_ha

print(f"\nCorrected 2015 Sparse Vegetation total: {round(corrected_sparse_veg_ha,2)} ha "
      f"({round(corrected_sparse_veg_ha/100,2)} sq km)")
print(f"Corrected 2015 Bare/Fallow Ground total: {round(corrected_bare_ha,2)} ha "
      f"({round(corrected_bare_ha/100,2)} sq km)")