"""
check_nodata_gap_v2.py
------------------------
Corrected version: the previous script measured NoData % against the
full bounding-box rectangle of the boundary shapefile, which overstates
the gap massively if the district boundary is an irregular shape (most
of the "NoData" was actually just area outside the polygon but inside
its rectangular bounding box -- not a real data gap).

This version compares against the boundary polygon's own area, and
separately reports how much is cluster 0 (confirmed unpopulated K-means
cluster) vs true outside-the-shape padding.
"""

import rasterio
from rasterio.mask import mask
import geopandas as gpd
import numpy as np

boundary = gpd.read_file("boundary/Bengaluru_Urban_Boundary.shp")

for year, path in [("2015", "raw/unsupervised/Bengaluru_Unsupervised_2015.tif"),
                    ("2025", "raw/unsupervised/Bengaluru_Unsupervised_2025.tif")]:
    with rasterio.open(path) as src:
        b = boundary.to_crs(src.crs) if boundary.crs != src.crs else boundary
        clipped, transform = mask(src, b.geometry.values, crop=True, nodata=255)

        pixel_width = transform[0]
        pixel_height = -transform[4]
        meters_per_deg_lat = 110574
        meters_per_deg_lon = 108436
        pixel_area_ha = (pixel_width * meters_per_deg_lon) * (pixel_height * meters_per_deg_lat) / 10000
        pixel_area_sqkm = pixel_area_ha / 100

    band = clipped[0]

    # boundary polygon's own true area (from the shapefile geometry, in its native units)
    boundary_proj = b.to_crs(epsg=32643)  # UTM zone for Bengaluru -> gives area in meters
    polygon_area_sqkm = boundary_proj.geometry.area.sum() / 1_000_000

    outside_polygon_padding = np.sum(band == 255)  # rectangle corners outside the real shape
    cluster0_count = np.sum(band == 0)             # genuinely unpopulated K-means cluster
    valid_data_count = np.sum((band != 255) & (band != 0))  # real classified pixels

    print(f"\n--- {year} ---")
    print(f"Boundary polygon true area: {polygon_area_sqkm:.2f} sq km")
    print(f"Classified (valid) area: {valid_data_count * pixel_area_sqkm:.2f} sq km")
    print(f"Cluster 0 (unpopulated) area: {cluster0_count * pixel_area_sqkm:.2f} sq km "
          f"({100*cluster0_count*pixel_area_sqkm/polygon_area_sqkm:.1f}% of district)")
    print(f"Outside-polygon padding pixels (255, bounding-box artifact): {outside_polygon_padding}")