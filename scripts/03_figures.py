# maps, ring profile, poster and interactive plots
import json
import os

import geopandas as gpd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import plotly.graph_objects as go
from matplotlib.colors import ListedColormap
from matplotlib.patches import Circle, Patch
from rasterio.warp import transform

from common import BOUNDARY, CENTRE, CLASSES, COLOURS, OUT, RING_KM, read_raster

LOSS, GAIN, WATER = "#c2410c", "#15803d", "#1d6fb8"


def main():
    c = np.load(os.path.join(OUT, "change.npz"))
    dn, loss, gain, w15, w25, common = c["dndvi"], c["loss"], c["gain"], c["water2015"], c["water2025"], c["common"]
    R = pd.read_csv(os.path.join(OUT, "rings.csv"))
    V = pd.read_csv(os.path.join(OUT, "rings_variants.csv"))
    with open(os.path.join(OUT, "summary.json")) as f:
        S = json.load(f)
    _, prof = read_raster("FE_L8_2015")
    tr = prof["transform"]
    h, w = dn.shape
    extent = [tr.c, tr.c + w * tr.a, tr.f + h * tr.e, tr.f]
    district = gpd.read_file(BOUNDARY).to_crs(prof["crs"])
    (cx,), (cy,) = transform("EPSG:4326", prof["crs"], [CENTRE[0]], [CENTRE[1]])
    lo_v = V[V.variant != "stricter band (1-99%)"].groupby("ring_km", sort=False).loss_pct.agg(["min", "max"]).reindex(R.ring_km)

    def frame(ax, title, rings=True):
        if rings:
            for r in range(1, 8):
                ax.add_patch(Circle((cx, cy), r * RING_KM * 1000, fill=False, ls="--", lw=0.6, ec="#555", clip_on=True))
        district.boundary.plot(ax=ax, color="black", lw=0.8)
        ax.set_xlim(extent[0], extent[1]); ax.set_ylim(extent[2], extent[3])
        ax.set_title(title, fontsize=12); ax.set_axis_off()

    lg = np.where(loss, 2, np.where(gain, 1, np.where(common, 0, -1)))
    lg_cmap = ListedColormap(["#ececec", GAIN, LOSS])
    lg_legend = [Patch(color=LOSS, label="Greenness loss"), Patch(color=GAIN, label="Greenness gain"),
                 Patch(color="#ececec", label="Within the core's noise")]

    def ring_axes(ax):
        x = np.arange(len(R))
        ax.bar(x - 0.2, R.loss_pct, 0.4, color=LOSS, label="Greenness loss")
        ax.errorbar(x - 0.2, R.loss_pct, yerr=[R.loss_pct - lo_v["min"].values, lo_v["max"].values - R.loss_pct],
                    fmt="none", ecolor="#333", capsize=3, lw=1)
        ax.bar(x + 0.2, R.gain_pct, 0.4, color=GAIN, label="Greenness gain")
        ax.axhline(2.5, color="#333", ls=":", lw=1, label="Expected by chance (2.5%)")
        ax.set_xticks(x, R.ring_km); ax.set_xlabel("Distance from the city centre (km)"); ax.set_ylabel("% of ring area")
        ax.legend(fontsize=9); ax.grid(axis="y", alpha=0.3)

    # 1. loss and gain map
    fig, ax = plt.subplots(figsize=(8, 8.5))
    ax.imshow(np.ma.masked_less(lg, 0), cmap=lg_cmap, vmin=0, vmax=2, extent=extent, interpolation="nearest")
    frame(ax, "Greenness change 2015-2025 beyond the noise of the unchanged core")
    ax.legend(handles=lg_legend, loc="lower left", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "greenness_change_map.png"), dpi=160); plt.close(fig)

    # 2. NDVI change, continuous
    fig, ax = plt.subplots(figsize=(8.6, 8.5))
    im = ax.imshow(np.ma.masked_where(~common, dn), cmap="BrBG", vmin=-0.3, vmax=0.3, extent=extent, interpolation="nearest")
    frame(ax, "NDVI change, Jan-Apr 2015 to Jan-Apr 2025 (Landsat 8)")
    fig.colorbar(im, ax=ax, shrink=0.7, label="NDVI 2025 minus NDVI 2015")
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "ndvi_change_map.png"), dpi=160); plt.close(fig)

    # 3. ring profile
    fig, ax = plt.subplots(figsize=(9.5, 4.8))
    ring_axes(ax)
    ax.set_title("Where greenness changed: share of each 5 km ring (whiskers: range over three method variants)", fontsize=11)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "ring_profile.png"), dpi=160); plt.close(fig)

    # 4. water
    wm = np.where(w15 & w25, 0, np.where(w25, 1, np.where(w15, 2, -1)))
    fig, ax = plt.subplots(figsize=(8, 8.5))
    ax.imshow(np.where(common, 0.0, np.nan), cmap=ListedColormap(["#f3f3f3"]), extent=extent)
    ax.imshow(np.ma.masked_less(wm, 0), cmap=ListedColormap([WATER, "#38bdf8", "#f59e0b"]), vmin=0, vmax=2,
              extent=extent, interpolation="nearest")
    frame(ax, "Open water (MNDWI > 0), Jan-Apr 2015 and 2025", rings=False)
    ax.legend(handles=[Patch(color=WATER, label="Water in both years"), Patch(color="#38bdf8", label="Water in 2025 only"),
                       Patch(color="#f59e0b", label="Water in 2015 only")], loc="lower left", fontsize=9)
    fig.tight_layout(); fig.savefig(os.path.join(OUT, "water_map.png"), dpi=160); plt.close(fig)

    # 5. poster
    fig = plt.figure(figsize=(16, 11))
    gs = fig.add_gridspec(2, 3, height_ratios=[1.35, 1])
    for k, yr in enumerate([2015, 2025]):
        ax = fig.add_subplot(gs[0, k])
        ax.imshow(plt.imread(os.path.join(OUT, f"true_colour_{yr}.png"))[..., :3], extent=extent)
        frame(ax, f"Landsat 8, Jan-Apr {yr}", rings=False)
    ax = fig.add_subplot(gs[0, 2])
    ax.imshow(np.ma.masked_less(lg, 0), cmap=lg_cmap, vmin=0, vmax=2, extent=extent, interpolation="nearest")
    frame(ax, "Greenness loss and gain beyond core noise")
    ax.legend(handles=lg_legend, loc="lower left", fontsize=8)
    ring_axes(fig.add_subplot(gs[1, :2]))
    ax = fig.add_subplot(gs[1, 2]); ax.axis("off")
    now = S["loss_now_by_dynamic_world"]
    txt = (f"District: {S['district_km2']} km²\n\n"
           f"Greenness loss: {S['loss_km2']} km²\n  {S['loss_share_10_25km']:.0%} of it 10–25 km out\n"
           f"  peak: {S['peak_loss_ring']} km ring ({S['peak_loss_pct']}%)\n"
           f"  built-up in 2025: {now['Built-up']:.0%}\n  water in 2025: {now['Water']:.0%}\n\n"
           f"Greenness gain: {S['gain_km2']} km²\n  trees in 2025: {S['gain_now_by_dynamic_world']['Trees']:.0%}\n\n"
           f"Open water: {S['water_km2_2015']} → {S['water_km2_2025']} km²\n\n"
           f"Core noise band (NDVI): {S['core_band'][0]:+.2f} to {S['core_band'][1]:+.2f}")
    ax.text(0, 1, txt, va="top", family="monospace", fontsize=11)
    fig.suptitle("The Fringe Effect: where Bengaluru lost and gained greenness, 2015–2025", fontsize=17, weight="bold")
    fig.tight_layout(rect=[0, 0, 1, 0.96])
    fig.savefig(os.path.join(OUT, "fringe_effect_poster.png"), dpi=130); plt.close(fig)

    # 6. interactive plots
    f1 = go.Figure([
        go.Bar(name="Greenness loss", x=R.ring_km, y=R.loss_pct, marker_color=LOSS,
               error_y=dict(type="data", symmetric=False, array=lo_v["max"].values - R.loss_pct,
                            arrayminus=R.loss_pct - lo_v["min"].values)),
        go.Bar(name="Greenness gain", x=R.ring_km, y=R.gain_pct, marker_color=GAIN)])
    f1.add_hline(y=2.5, line_dash="dot", annotation_text="expected by chance")
    f1.update_layout(barmode="group", title="Share of each 5 km ring with greenness loss or gain, 2015–2025",
                     xaxis_title="km from the centre", yaxis_title="% of ring")
    f1.write_html(os.path.join(OUT, "ring_profile.html"), include_plotlyjs="cdn")
    comp = pd.DataFrame({"loss": S["loss_now_by_dynamic_world"], "gain": S["gain_now_by_dynamic_world"]}).reindex(CLASSES)
    f2 = go.Figure([go.Bar(name=cl, x=["Greenness loss", "Greenness gain"], y=100 * comp.loc[cl].values, marker_color=col)
                    for cl, col in zip(CLASSES, COLOURS)])
    f2.update_layout(barmode="stack", title="What the changed ground is in 2025 (Dynamic World), % of pixels",
                     yaxis_title="%")
    f2.write_html(os.path.join(OUT, "change_composition.html"), include_plotlyjs="cdn")
    print("Saved greenness_change_map.png, ndvi_change_map.png, ring_profile.png, water_map.png,")
    print("      fringe_effect_poster.png, ring_profile.html, change_composition.html")


if __name__ == "__main__":
    main()
