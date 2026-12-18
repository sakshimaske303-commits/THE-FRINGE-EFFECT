# how the loss profile depends on the centre point, the ring width and the direction
import os
import sys

import numpy as np
import pandas as pd
from rasterio.warp import transform

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CENTRE, OUT, read_raster

CENTRES = {"Vidhana Soudha (main)": CENTRE, "Majestic": (77.5713, 12.9767), "MG Road": (77.6080, 12.9756)}
SECTORS = ["N", "NE", "E", "SE", "S", "SW", "W", "NW"]


def main():
    c = np.load(os.path.join(OUT, "change.npz"))
    common, loss = c["common"], c["loss"] & c["common"]
    _, prof = read_raster("FE_L8_2015")
    px = abs(prof["transform"].a * prof["transform"].e) / 1e6
    rows, cols = np.indices(common.shape)
    xs, ys = prof["transform"] * (cols + 0.5, rows + 0.5)

    # 1. peak position for other centres and ring widths
    peaks = []
    for name, (lon, lat) in CENTRES.items():
        (cx,), (cy,) = transform("EPSG:4326", prof["crs"], [lon], [lat])
        d = np.hypot(xs - cx, ys - cy) / 1000
        for width in (2, 3, 5, 10):
            shares = {}
            for a in np.arange(0, 40, width):
                m = common & (d >= a) & (d < a + width)
                if m.sum() * px >= 20:
                    shares[f"{a:g}-{a + width:g}"] = 100 * loss[m].mean()
            k = max(shares, key=shares.get)
            peaks.append({"centre": name, "ring_width_km": width, "peak_ring_km": k, "peak_loss_pct": round(shares[k], 1)})
    peaks = pd.DataFrame(peaks)
    peaks.to_csv(os.path.join(OUT, "peak_by_centre_and_width.csv"), index=False)
    print(peaks.to_string(index=False))

    # 2. loss by direction (8 sectors) and 5 km ring, main centre
    (cx,), (cy,) = transform("EPSG:4326", prof["crs"], [CENTRE[0]], [CENTRE[1]])
    d = np.hypot(xs - cx, ys - cy) / 1000
    bearing = (np.degrees(np.arctan2(xs - cx, ys - cy)) + 360) % 360
    sector = ((bearing + 22.5) // 45).astype(int) % 8
    rows_ = []
    for r in range(0, 30, 5):
        row = {"ring_km": f"{r}-{r + 5}"}
        for k, name in enumerate(SECTORS):
            m = common & (d >= r) & (d < r + 5) & (sector == k)
            row[name] = round(100 * loss[m].mean(), 1) if m.sum() * px >= 5 else None
        rows_.append(row)
    S = pd.DataFrame(rows_)
    S.to_csv(os.path.join(OUT, "loss_by_sector.csv"), index=False)
    print("\nLoss % by ring and direction (blank: under 5 km2 of district in that cell)")
    print(S.to_string(index=False))
    print("Saved peak_by_centre_and_width.csv, loss_by_sector.csv")


if __name__ == "__main__":
    main()
