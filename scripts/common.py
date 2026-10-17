# shared paths, class names and raster helpers
import glob
import os

import numpy as np
import rasterio

BASE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(BASE, "data")
OUT = os.path.join(BASE, "outputs")
BOUNDARY = os.path.join(BASE, "boundary", "Bengaluru_Urban_Boundary.shp")
NODATA = -32768
BANDS = ["blue", "green", "red", "nir", "swir1", "swir2"]
CLASSES = ["Water", "Trees", "Open vegetation and cropland", "Built-up", "Bare ground"]
COLOURS = ["#2f7fd1", "#2e7d32", "#c9d36a", "#d7301f", "#b08d63"]
# Dynamic World label -> study class
DW_TO_CLASS = {0: 0, 1: 1, 2: 2, 3: 2, 4: 2, 5: 2, 6: 3, 7: 4}
CENTRE = (77.5907, 12.9794)  # Vidhana Soudha, lon/lat
RING_KM = 5


def read_raster(prefix):
    """read one GEE export (mosaicking it if Drive split it into tiles)"""
    files = sorted(glob.glob(os.path.join(DATA, prefix + "*.tif"))) or sorted(glob.glob(os.path.join(BASE, prefix + "*.tif")))
    if not files:
        raise SystemExit(f"Missing data/{prefix}.tif; it comes from scripts/00_gee_export.js")
    if len(files) == 1:
        with rasterio.open(files[0]) as src:
            return src.read(), src.profile
    from rasterio.merge import merge
    srcs = [rasterio.open(f) for f in files]
    arr, tr = merge(srcs)
    profile = srcs[0].profile
    profile.update(height=arr.shape[1], width=arr.shape[2], transform=tr)
    for s in srcs:
        s.close()
    return arr, profile


def write_raster(path, arr, profile, dtype, nodata):
    p = profile.copy()
    p.update(count=1, dtype=dtype, nodata=nodata, compress="lzw")
    with rasterio.open(path, "w", **p) as dst:
        dst.write(arr.astype(dtype), 1)


def distance_km(shape, profile):
    """distance of every pixel centre from the city centre, in km"""
    from rasterio.warp import transform
    (cx,), (cy,) = transform("EPSG:4326", profile["crs"], [CENTRE[0]], [CENTRE[1]])
    rows, cols = np.indices(shape)
    xs, ys = profile["transform"] * (cols + 0.5, rows + 0.5)
    return np.hypot(xs - cx, ys - cy) / 1000
