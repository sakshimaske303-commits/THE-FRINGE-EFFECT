# two checks on the ring: how sure each ring share is, and where loss sits against the BBMP boundary
import json
import os

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from rasterio.features import geometry_mask
from scipy.ndimage import distance_transform_edt

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import BASE, OUT, RING_KM, distance_km, read_raster

BBMP = os.path.join(BASE, "boundary", "BBMP_wards_2012.geojson")  # 198 wards, the BBMP limit for 2015-2025
BLOCK_PX = 50   # 1.5 km blocks for the bootstrap; 100 px (3 km) as a check
DRAWS, SEED = 2000, 1


def boot(sel, rows, cols, loss, block):
    """95% interval for a loss share, resampling square blocks so nearby pixels move together"""
    blk = (rows[sel] // block) * 100000 + (cols[sel] // block)
    ids, inv = np.unique(blk, return_inverse=True)
    n, l = np.bincount(inv), np.bincount(inv, weights=loss[sel])
    rng = np.random.default_rng(SEED)
    draws = [l[k].sum() / n[k].sum() for k in (rng.integers(0, len(ids), len(ids)) for _ in range(DRAWS))]
    return np.percentile(draws, [2.5, 97.5]), len(ids)


def boot_joint(sel, rows, cols, dn, pif, block, draws=1000, seed=SEED):
    """95% interval for a loss share that also resamples the noise band: each draw redraws the
    reference pixels (in blocks) to set a new lower threshold, then redraws the ring's blocks"""
    rng = np.random.default_rng(seed)
    pb = (rows[pif] // block) * 100000 + (cols[pif] // block)
    pid, pinv = np.unique(pb, return_inverse=True)
    pvals = [np.sort(dn[pif][pinv == k]) for k in range(len(pid))]
    sb = (rows[sel] // block) * 100000 + (cols[sel] // block)
    sid, sinv = np.unique(sb, return_inverse=True)
    svals = [np.sort(dn[sel][sinv == k]) for k in range(len(sid))]
    n = np.array([len(v) for v in svals])
    out = []
    for _ in range(draws):
        ref = np.concatenate([pvals[k] for k in rng.integers(0, len(pid), len(pid))])
        lo = np.percentile(ref, 2.5)
        k = rng.integers(0, len(sid), len(sid))
        hits = np.array([np.searchsorted(svals[j], lo) for j in k])
        out.append(hits.sum() / n[k].sum())
    return np.percentile(out, [2.5, 97.5])


def main():
    c = np.load(os.path.join(OUT, "change.npz"))
    common, loss, gain = c["common"], c["loss"] & c["common"], c["gain"] & c["common"]
    dn, pif = c["dndvi"], c["pif"]
    _, prof = read_raster("FE_DW_2025")
    px = abs(prof["transform"].a * prof["transform"].e) / 1e6
    rows, cols = np.indices(common.shape)
    dist = distance_km(common.shape, prof)
    ring = (dist // RING_KM).astype(int)

    # 1. ring shares with spatial block-bootstrap intervals
    ci = []
    for r in range(ring[common].max() + 1):
        s = common & (ring == r)
        if s.sum() * px < 5:
            continue
        (lo, hi), nb = boot(s, rows, cols, loss, BLOCK_PX)
        (lo3, hi3), nb3 = boot(s, rows, cols, loss, 2 * BLOCK_PX)
        jlo, jhi = boot_joint(s, rows, cols, dn, pif, BLOCK_PX)
        ci.append({"ring_km": f"{r * RING_KM}-{(r + 1) * RING_KM}", "loss_pct": round(100 * loss[s].mean(), 1),
                   "ci_low": round(100 * lo, 1), "ci_high": round(100 * hi, 1), "blocks": nb,
                   "ci_low_3km": round(100 * lo3, 1), "ci_high_3km": round(100 * hi3, 1), "blocks_3km": nb3,
                   "ci_low_joint": round(100 * jlo, 1), "ci_high_joint": round(100 * jhi, 1)})
    ci = pd.DataFrame(ci)

    # 2. loss by signed distance to the BBMP boundary (negative = inside)
    wards = gpd.read_file(BBMP).to_crs(prof["crs"])
    bbmp = ~geometry_mask(wards.geometry, out_shape=common.shape, transform=prof["transform"])
    sd = np.where(bbmp, -distance_transform_edt(bbmp), distance_transform_edt(~bbmp)) * prof["transform"].a / 1000
    edge = []
    for a in range(-14, 30, 2):
        s = common & (sd >= a) & (sd < a + 2)
        if s.sum() * px < 5:
            continue
        (elo, ehi), _ = boot(s, rows, cols, loss, BLOCK_PX)
        edge.append({"band_km": f"{a} to {a + 2}", "side": "inside" if a + 2 <= 0 else "outside",
                     "area_km2": round(s.sum() * px, 1), "loss_pct": round(100 * loss[s].mean(), 1),
                     "ci_low": round(100 * elo, 1), "ci_high": round(100 * ehi, 1),
                     "gain_pct": round(100 * gain[s].mean(), 1)})
    edge = pd.DataFrame(edge)

    # same distance from the centre, inside against outside the boundary
    same = []
    for a in range(10, 24, 2):
        s = common & (dist >= a) & (dist < a + 2)
        i, o = s & bbmp, s & ~bbmp
        if i.sum() * px >= 5 and o.sum() * px >= 5:
            (ilo, ihi), _ = boot(i, rows, cols, loss, BLOCK_PX)
            (olo, ohi), _ = boot(o, rows, cols, loss, BLOCK_PX)
            same.append({"centre_km": f"{a}-{a + 2}", "inside_km2": round(i.sum() * px, 1),
                         "inside_loss_pct": round(100 * loss[i].mean(), 1), "inside_ci": f"{100 * ilo:.1f}-{100 * ihi:.1f}",
                         "outside_km2": round(o.sum() * px, 1),
                         "outside_loss_pct": round(100 * loss[o].mean(), 1), "outside_ci": f"{100 * olo:.1f}-{100 * ohi:.1f}"})
    same = pd.DataFrame(same)

    band = common & (sd >= -4) & (sd < 4)
    s = {"bbmp_km2": round(bbmp.sum() * px, 1),
         "bbmp_share_of_area": round(float((common & bbmp).sum() / common.sum()), 3),
         "bbmp_share_of_loss": round(float(loss[bbmp].sum() / loss.sum()), 3),
         "band4_area_km2": round(band.sum() * px, 1),
         "band4_share_of_area": round(float(band.sum() / common.sum()), 3),
         "band4_share_of_loss": round(float(loss[band].sum() / loss.sum()), 3),
         "peak_edge_band": edge.loc[edge.loss_pct.idxmax(), "band_km"], "peak_edge_loss_pct": float(edge.loss_pct.max())}

    ci.to_csv(os.path.join(OUT, "ring_ci.csv"), index=False)
    edge.to_csv(os.path.join(OUT, "bbmp_edge.csv"), index=False)
    same.to_csv(os.path.join(OUT, "bbmp_same_distance.csv"), index=False)
    with open(os.path.join(OUT, "policy_checks.json"), "w") as f:
        json.dump(s, f, indent=2)
    print(ci.to_string(index=False), "\n\n", edge.to_string(index=False), "\n\n", same.to_string(index=False))
    print(json.dumps(s, indent=2))

    fig, ax = plt.subplots(figsize=(9, 4))
    mid = [int(b.split(" to ")[0]) + 1 for b in edge.band_km]
    ax.bar(mid, edge.loss_pct, width=1.7, color=["#8a9bb0" if m < 0 else "#e0702a" for m in mid])
    ax.errorbar(mid, edge.loss_pct, yerr=[edge.loss_pct - edge.ci_low, edge.ci_high - edge.loss_pct],
                fmt="none", ecolor="#333", capsize=2, lw=0.9)
    ax.axvline(0, color="black", lw=1.2)
    ax.axhline(2.5, color="grey", ls="--", lw=1)
    ax.text(-0.3, edge.loss_pct.max() * 0.97, "BBMP boundary", fontsize=9, ha="right")
    ax.text(mid[0] - 0.8, 2.8, "2.5% by chance", fontsize=8, color="grey")
    ax.set(xlabel="Distance from the BBMP boundary (km; negative = inside)", ylabel="Share of land that lost greenness (%)",
           title="Greenness loss 2015-2025 by distance from the BBMP boundary (whiskers: 95% block-bootstrap interval)")
    ax.grid(axis="y", alpha=0.3)
    fig.tight_layout()
    fig.savefig(os.path.join(OUT, "bbmp_edge.png"), dpi=150)
    print("Saved ring_ci.csv, bbmp_edge.csv, bbmp_same_distance.csv, policy_checks.json, bbmp_edge.png")


if __name__ == "__main__":
    main()
