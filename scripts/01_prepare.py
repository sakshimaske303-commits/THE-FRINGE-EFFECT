# clip the two Landsat 8 composites and the Dynamic World labels to the district, and build the indices
import os

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from rasterio.features import geometry_mask

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BANDS, BOUNDARY, NODATA, OUT, read_raster

os.makedirs(OUT, exist_ok=True)


def main():
    l15, prof = read_raster("FE_L8_2015")
    l25, prof25 = read_raster("FE_L8_2025")
    dw, prof_dw = read_raster("FE_DW_2025")
    assert l15.shape == l25.shape and dw.shape[1:] == l15.shape[1:], "the three exports are not on the same grid"
    assert prof["transform"] == prof25["transform"] == prof_dw["transform"], "the three exports are not on the same grid"

    district = gpd.read_file(BOUNDARY).to_crs(prof["crs"])
    inside = ~geometry_mask(district.geometry, out_shape=l15.shape[1:], transform=prof["transform"])
    px_km2 = abs(prof["transform"].a * prof["transform"].e) / 1e6

    stack, valid = {}, {}
    for year, arr in [(2015, l15), (2025, l25)]:
        sr = arr[:6].astype(np.float32)
        ok = inside & np.all(arr[:6] != NODATA, axis=0) & (arr[6] > 0)
        sr[:, ~ok] = np.nan
        sr /= 10000.0
        b = dict(zip(BANDS, sr))
        ndvi = (b["nir"] - b["red"]) / (b["nir"] + b["red"])
        mndwi = (b["green"] - b["swir1"]) / (b["green"] + b["swir1"])
        ndbi = (b["swir1"] - b["nir"]) / (b["swir1"] + b["nir"])
        stack[year] = np.concatenate([sr, ndvi[None], mndwi[None], ndbi[None]]).astype(np.float32)
        valid[year] = ok
        n = arr[6][ok]
        print(f"{year}: {ok.sum() * px_km2:.1f} km2 with clear data ({ok.sum() / inside.sum():.1%} of the district), "
              f"clear Landsat 8 views per pixel: median {np.median(n):.0f}, min {n.min()}")

        rgb = np.dstack([b["red"], b["green"], b["blue"]])
        rgb = np.clip(rgb / 0.25, 0, 1)
        rgb[~ok] = 0.06
        plt.imsave(os.path.join(OUT, f"true_colour_{year}.png"), rgb)

    dwl = dw[0].astype(np.int16)
    dwl[(dwl > 8) | ~inside] = -1
    print(f"District area: {inside.sum() * px_km2:.1f} km2 | Dynamic World 2025 labels on {(dwl >= 0).mean() / inside.mean():.1%} of it")

    np.savez_compressed(os.path.join(OUT, "prepared.npz"), x2015=stack[2015], x2025=stack[2025],
                        valid2015=valid[2015], valid2025=valid[2025], inside=inside, dw2025=dwl, px_km2=px_km2)
    print("Saved outputs/prepared.npz and the two true-colour previews")


if __name__ == "__main__":
    main()
