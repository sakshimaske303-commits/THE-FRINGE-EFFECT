# greenness change 2015-2025 by distance from the centre, judged against the noise of the unchanged city core
import json
import os

import numpy as np
import pandas as pd
from scipy.ndimage import maximum_filter, minimum_filter

import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import CLASSES, DW_TO_CLASS, OUT, RING_KM, distance_km, read_raster

BUILT = CLASSES.index("Built-up")
CORE_KM = 5


def normalise(x15, x25, pif):
    """match 2015 to 2025 band by band on pseudo-invariant pixels (reduced major axis)"""
    sr, fits = x15[:6].copy(), []
    for b, name in enumerate(["blue", "green", "red", "nir", "swir1", "swir2"]):
        u, v = x15[b][pif], x25[b][pif]
        g = v.std() / u.std()
        o = v.mean() - g * u.mean()
        sr[b] = g * x15[b] + o
        fits.append({"band": name, "gain": round(float(g), 3), "offset": round(float(o), 4),
                     "r": round(float(np.corrcoef(u, v)[0, 1]), 3)})
    return sr, pd.DataFrame(fits)


def ndvi(sr):
    return (sr[3] - sr[2]) / (sr[3] + sr[2])


def mndwi(sr):
    return (sr[1] - sr[4]) / (sr[1] + sr[4])


def ring_table(dn, lo, hi, common, ring, lab, px, veg15=None, w25=None):
    rows = []
    for r in range(ring[common].max() + 1):
        m = common & (ring == r)
        if m.sum() * px < 5:
            continue
        loss, gain = m & (dn < lo), m & (dn > hi)
        rows.append({
            "ring_km": f"{r * RING_KM}-{(r + 1) * RING_KM}", "area_km2": round(m.sum() * px, 1),
            "median_dndvi": round(float(np.median(dn[m])), 3),
            "loss_pct": round(100 * loss.sum() / m.sum(), 1), "loss_km2": round(loss.sum() * px, 1),
            "gain_pct": round(100 * gain.sum() / m.sum(), 1), "gain_km2": round(gain.sum() * px, 1),
            "loss_built_up_2025_pct": round(100 * float((lab[loss] == BUILT).mean()), 1) if loss.any() else None,
            "gain_trees_2025_pct": round(100 * float((lab[gain] == CLASSES.index("Trees")).mean()), 1) if gain.any() else None,
            "land_built_up_2025_pct": round(100 * float((lab[m] == BUILT).mean()), 1),
            "full_ring_covered_pct": round(100 * m.sum() * px / (np.pi * (((r + 1) * RING_KM) ** 2 - (r * RING_KM) ** 2)), 0),
        })
        if veg15 is not None:
            rows[-1]["loss_pct_of_vegetated_2015"] = round(100 * float((loss & veg15).sum() / max((m & veg15).sum(), 1)), 1)
            rows[-1]["loss_to_water_km2"] = round(float((loss & w25).sum() * px), 1)
    return pd.DataFrame(rows)


def main():
    d = np.load(os.path.join(OUT, "prepared.npz"))
    x15, x25, v15, v25, dw, px = d["x2015"], d["x2025"], d["valid2015"], d["valid2025"], d["dw2025"], float(d["px_km2"])
    _, prof = read_raster("FE_L8_2015")
    common = v15 & v25
    lab = np.full(dw.shape, -1, np.int16)
    for k, c in DW_TO_CLASS.items():
        lab[dw == k] = c
    dist = distance_km(lab.shape, prof)
    ring = (dist // RING_KM).astype(int)
    pure = (lab >= 0) & (maximum_filter(lab, 3) == minimum_filter(lab, 3))

    def run(core_km=CORE_KM, normalised=True, band=(2.5, 97.5)):
        pif = pure & common & (lab == BUILT) & (dist < core_km)
        sr15 = normalise(x15, x25, pif)[0] if normalised else x15[:6]
        dn = ndvi(x25[:6]) - ndvi(sr15)
        lo, hi = np.percentile(dn[pif], band)
        return dn, lo, hi, pif, sr15

    dn, lo, hi, pif, sr15 = run()
    fits = normalise(x15, x25, pif)[1]
    fits.to_csv(os.path.join(OUT, "radiometric_normalisation.csv"), index=False)
    print(f"Pseudo-invariant pixels (solid built-up, inner {CORE_KM} km): {pif.sum()}; 2015 matched to 2025:")
    print(fits.to_string(index=False))
    print(f"\nNDVI change in that unchanged core: 95% of pixels between {lo:+.3f} and {hi:+.3f}")
    print("A pixel counts as greenness loss or gain only outside that band (2.5% each way expected by chance).")

    w25_ = common & (mndwi(x25[:6]) > 0)
    veg15 = common & (ndvi(sr15) > 0.3)   # vegetated in 2015 (after matching), for the green-cover denominator
    R = ring_table(dn, lo, hi, common, ring, lab, px, veg15, w25_)
    R.to_csv(os.path.join(OUT, "rings.csv"), index=False)
    pd.set_option("display.width", 220)
    print("\n" + R.to_string(index=False))

    # the same ring profile under other reasonable choices
    variants = {"main": (CORE_KM, True, (2.5, 97.5)), "no radiometric matching": (CORE_KM, False, (2.5, 97.5)),
                "core 7.5 km": (7.5, True, (2.5, 97.5)), "stricter band (1-99%)": (CORE_KM, True, (1, 99))}
    V = []
    for name, (ck, nm, bd) in variants.items():
        dv, l2, h2, _, _ = run(ck, nm, bd)
        t = ring_table(dv, l2, h2, common, ring, lab, px)
        V.append(t.assign(variant=name)[["variant", "ring_km", "loss_pct", "gain_pct"]])
    # a wider band set on vegetation: uniform open vegetation and cropland pixels anywhere in the district.
    # Part of their spread is real change, so this band is conservative (too wide), not a true noise level.
    crop = pure & common & (lab == CLASSES.index("Open vegetation and cropland"))
    l3, h3 = np.percentile(dn[crop], [2.5, 97.5])
    t = ring_table(dn, l3, h3, common, ring, lab, px)
    V.append(t.assign(variant="band from cropland pixels")[["variant", "ring_km", "loss_pct", "gain_pct"]])
    print(f"Band from uniform cropland/open-vegetation pixels: {l3:+.3f} to {h3:+.3f}")
    V = pd.concat(V)
    V.to_csv(os.path.join(OUT, "rings_variants.csv"), index=False)
    print("\nLoss % by ring under each variant:")
    print(V.pivot(index="ring_km", columns="variant", values="loss_pct").reindex(R.ring_km).to_string())

    loss, gain = common & (dn < lo), common & (dn > hi)
    w15, w25 = common & (mndwi(sr15) > 0), common & (mndwi(x25[:6]) > 0)
    noise = []
    for i, cname in enumerate(CLASSES):
        m = pure & common & (lab == i)
        noise.append({"class_2025": cname, "uniform_pixels": int(m.sum()), "loss_pct": round(100 * float(loss[m].mean()), 1),
                      "gain_pct": round(100 * float(gain[m].mean()), 1), "median_dndvi": round(float(np.median(dn[m])), 3)})
    pd.DataFrame(noise).to_csv(os.path.join(OUT, "class_noise.csv"), index=False)
    peak = R.loc[R.loss_pct.idxmax()]
    s = {
        "district_km2": round(d["inside"].sum() * px, 1), "common_km2": round(common.sum() * px, 1),
        "core_band": [round(float(lo), 3), round(float(hi), 3)],
        "loss_km2": round(loss.sum() * px, 1), "gain_km2": round(gain.sum() * px, 1),
        "loss_km2_above_chance": round((loss.sum() - 0.025 * common.sum()) * px, 1),
        "gain_km2_above_chance": round((gain.sum() - 0.025 * common.sum()) * px, 1),
        "loss_now_by_dynamic_world": {CLASSES[i]: round(float((lab[loss] == i).mean()), 3) for i in range(len(CLASSES))},
        "gain_now_by_dynamic_world": {CLASSES[i]: round(float((lab[gain] == i).mean()), 3) for i in range(len(CLASSES))},
        "peak_loss_ring": peak.ring_km, "peak_loss_pct": float(peak.loss_pct),
        "loss_share_10_25km": round(float(loss[(dist >= 10) & (dist < 25)].sum() / loss.sum()), 3),
        "water_km2_2015": round(w15.sum() * px, 1), "water_km2_2025": round(w25.sum() * px, 1),
        "net_change_km2": round((gain.sum() - loss.sum()) * px, 1),
        "loss_to_water_km2": round(float((loss & w25).sum() * px), 1),
        "built_up_share_of_district_2025": round(float((lab[common] == BUILT).mean()), 3),
        "cropland_band": [round(float(l3), 3), round(float(h3), 3)],
        "band_10_20_loss_pct_of_land": round(100 * float(loss[(dist >= 10) & (dist < 20)].sum() / (common & (dist >= 10) & (dist < 20)).sum()), 1),
        "band_10_20_loss_pct_of_vegetated_2015": round(100 * float((loss & veg15 & (dist >= 10) & (dist < 20)).sum() / (veg15 & (dist >= 10) & (dist < 20)).sum()), 1),
    }
    with open(os.path.join(OUT, "summary.json"), "w") as f:
        json.dump(s, f, indent=2)
    print(f"\nGreenness loss: {s['loss_km2']} km2 ({s['loss_km2_above_chance']} above the 2.5% chance rate); "
          f"gain: {s['gain_km2']} km2 ({s['gain_km2_above_chance']} above chance)")
    print(f"Loss peaks in the {s['peak_loss_ring']} km ring ({s['peak_loss_pct']}% of it); "
          f"{s['loss_share_10_25km']:.0%} of all loss lies 10-25 km from the centre")
    print("What lost-greenness ground is in 2025 (Dynamic World):", s["loss_now_by_dynamic_world"])
    print("What gained-greenness ground is in 2025 (Dynamic World):", s["gain_now_by_dynamic_world"])
    print(f"Open water (MNDWI > 0): {s['water_km2_2015']} km2 in 2015, {s['water_km2_2025']} km2 in 2025")
    np.savez_compressed(os.path.join(OUT, "change.npz"), dndvi=dn.astype(np.float32), loss=loss, gain=gain,
                        water2015=w15, water2025=w25, common=common, dw_class=lab, pif=pif, band=np.array([lo, hi]))
    print("Saved rings.csv, rings_variants.csv, radiometric_normalisation.csv, summary.json, change.npz")


if __name__ == "__main__":
    main()
