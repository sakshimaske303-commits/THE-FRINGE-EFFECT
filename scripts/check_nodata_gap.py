import rasterio
from rasterio.mask import mask
import geopandas as gpd
import numpy as np

boundary = gpd.read_file("boundary/Bengaluru_Urban_Boundary.shp")

for year, path in [("2015", "raw/unsupervised/Bengaluru_Unsupervised_2015.tif"),
                    ("2025", "raw/unsupervised/Bengaluru_Unsupervised_2025.tif")]:
    with rasterio.open(path) as src:
        b = boundary.to_crs(src.crs) if boundary.crs != src.crs else boundary
        clipped, _ = mask(src, b.geometry.values, crop=True, nodata=255)
    band = clipped[0]
    total = band.size
    nodata_count = np.sum((band == 255) | (band == 0))
    print(f"\n{year}: total pixels in boundary box = {total}")
    print(f"{year}: NoData/unpopulated pixels = {nodata_count} ({100*nodata_count/total:.1f}%)")