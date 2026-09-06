# Project Report

## The Fringe Effect: Auditing a Decade of Land-Cover Transition and Cross-Resolution Bias in Bengaluru (2015–2025)

### 🔗 Live Dashboard

**[View the interactive dashboard →](https://the-fringe-effect-muxy7wgdmqfabg4oytfp4p.streamlit.app/)**

### Overview

This case study looks at how Bengaluru's peri-urban land cover changed over a ten-year window (2015–2025), using independently classified Landsat 8 (2015) and Sentinel-2 (2025) unsupervised classifications. I didn't want to just hand over the usual "urban sprawl ate the green cover" line. The point of this study is to actually check what a decade of land-cover change looks like when you measure it carefully — where the data backs up that decline story, where it complicates it, and where the measurement method itself is creating an artifact that has nothing to do with real environmental change.

I treated two things here as equally important: a set of cartographically polished comparison maps for the portfolio, and an honest, reproducible quantitative pipeline (QGIS + Python/rasterio) that writes down every classification ambiguity I hit and how I actually resolved it. Real unsupervised classification work is messy, and I didn't want to smooth that over just to make the write-up look cleaner.

### Objectives

1. Independently decode and quantify land-cover categories (water, dense vegetation, urban built-up, sparse vegetation/fallow land, bare ground) for 2015 and 2025 using unsupervised K-means classification, cross-checked against same-date true-color imagery.
2. Resolve ambiguous or spectrally-mixed clusters using spectral indices (NDWI, NDVI) instead of just forcing every cluster into a clean single-category label because it's easier.
3. Build a validated, boundary-clipped area comparison between 2015 and 2025 that accounts for the fact that cluster IDs from one year mean nothing in the other.
4. Map the specific transition pathway of Bengaluru's peri-urban fringe: how much former sparse-vegetation/fallow land actually converted into urban built-up versus dense vegetation over the decade.
5. Pin down and quantify a resolution-bias effect from comparing a 30m Landsat-based classification (2015) against a 10m Sentinel-2-based classification (2025) — especially how much it's skewing the measured water body and fine vegetation change.
6. Produce a portfolio-quality set of comparison maps, charts, and a documented methodology I'd be comfortable showing anyone, with every data-quality limitation written down in the open instead of buried or left out.

---

# Development Log

**Data sources:**
- 2015 layer: Landsat 8 OLI/TIRS Collection 2, Level-2 Surface Reflectance; Jan–Apr 2015 median composite; <15% cloud filter; 30m resolution; bands SR_B2–SR_B7 + NDVI + NDWI; EPSG:4326; processed via Google Earth Engine + QGIS.
- 2025 layer: Sentinel-2 Level-2A Surface Reflectance (Copernicus/ESA); Jan–Apr 2025 median composite; <10% cloud filter; 10m resolution; bands B2–B12 + NDVI + NDWI; EPSG:4326; processed via Google Earth Engine + QGIS.
- Classification method (both years): unsupervised K-means clustering (`ee.Clusterer.wekaKMeans`), 8 requested clusters.
- Boundary: `Bengaluru_Urban_Boundary.shp` (Bangalore Urban District, FAO GAUL Level-2).

**Step 1 — Manual cluster decoding, 2025 layer.**
I went through each of the 8 K-means cluster IDs and checked it against the Google hybrid basemap at multiple locations per cluster, by hand. Clusters 2 and 3 looked visually distinct at first — "bright rooftops" vs. "urban fabric" — but when I looked closer they were interleaved randomly within the same city blocks. That's a sub-pixel salt-and-pepper mixing artifact, not a real land-cover distinction, so I merged them into one "Dense Urban Built-up" category. That left me with 6 decoded categories: Bare/Fallow Agricultural Soil, Dense Urban Built-up, Sparse Vegetation/Dry Scrub-Grassland, Mixed Impervious-Bare Surface, Water Bodies, and Dense Vegetation/Tree Canopy. Value 0 never showed up in the Symbology → Classify listing, and I first assumed it was just an empty K-means cluster. Turned out that was wrong — 0 is the source raster's NoData value, automatically assigned to cloud-masked pixels that got excluded from the median composite. Not a classification output at all. QGIS's Classify function excludes file-level NoData by design, which is exactly why it never showed up as a listed cluster. This NoData masking covered 13.9% of the district area in the 2025 layer.

**Step 2 — Manual cluster decoding, 2015 layer.**
Had to do this whole thing over again independently, because K-means ran separately per year and cluster IDs from one year mean nothing in the other. I checked the decoding against `Bengaluru_TrueColor_2015` instead of the live basemap this time, so I wasn't contaminating 2015 labels with land-use change that happened after 2015. Six lakes (Yele Mallappa Shetty, Chinnagenahalli, Madiwala, Agara, Hosakere, Hesaraghatta) confirmed a clean water-body cluster. Two locations (Rajajinagar/Magadi Road, Majestic/Chickpete) confirmed the dense urban core cluster. Sulikere District Forest confirmed the dense-vegetation cluster. Hesaraghatta Grass Farm confirmed the sparse-vegetation/agricultural cluster. Two clusters just wouldn't decode cleanly — one matched both an exposed stone quarry pit and genuine dense forest canopy (both read as low-reflectance "dark surface" at 30m), the other matched both bare industrial development plots and cultivated-fallow fields. I kept both as openly flagged mixed/ambiguous categories instead of forcing a false precision I didn't have. Confirmed the cluster ID-to-color mapping directly from the QGIS Symbology legend afterward (IDs 1–7 populated). Same as the 2025 layer, value 0 turned out to be the NoData flag, not a real cluster — 5.4% of the district area in the 2015 layer. That's lower than 2025's 13.9%, probably just down to different cloud cover between the two acquisition windows.

**Step 3 — Tried and dropped a third year (2005).**
Tried adding 2005 to make it a three-year comparison. Didn't work — the underlying true-color imagery had no real discernible spatial structure at 30m even up close, and the classified output that came out of it was unreadable, un-labelable. I think this is a genuine data-quality limitation, not me failing to label it properly — probably finer real-world land parcelization in what was still a mostly rural landscape back then, plus sensor noise. Cut the study back from three years to two (2015–2025). A defensible two-year study beats a three-year one propped up by one unreliable year.

**Step 4 — Python area-quantification pipeline.**
Built a `rasterio`-based pipeline (`cluster_area_2025_clipped.py`, `cluster_area_2015_clipped.py`) that clips each classified raster to the urban boundary with `rasterio.mask.mask()`, counts pixels per cluster, and converts to hectares/sq km using a degrees-to-meters approximation that fits Bengaluru's latitude (both rasters are in EPSG:4326 — degrees, not native meters). First run on 2025 gave me an absurd ~1598 sq km for the "empty" cluster 0, before I'd added the boundary clip — it was counting the raster's full rectangular extent, area outside the study boundary included, as if it were a real category. Fixed that. Post-clip, 2025 came to 1872.16 sq km (close to the district's actual ~2196 sq km) across 6 categories (7 cluster IDs, since clusters 2 and 3 both fold into Dense Urban Built-up); 2015 came to 2058.86 sq km across 7 categories.

**Step 4a — Common-mask robustness check.** The 2015 and 2025 NoData masks weren't the same size (5.4% vs 13.9% of the district area), so a raw area comparison between them was quietly comparing two different-sized study areas without saying so. I wanted to know if that gap — or the resolution difference between the two sensors — was actually what was driving the trends I was seeing. Built a second pipeline (`common_mask_comparison.py`): resampled the 2025 classification via nearest-neighbor onto the 2015 (30m) grid, then took the intersection of both years' valid-pixel masks, which pins both years to an identical 1824.13 sq km analyzable area (out of the district's full ~2181.51 sq km). Under this stricter, resolution-matched version, the water body and dense vegetation increases didn't shrink — they got bigger (Water Bodies: +114.6% → +131.6%; Dense Vegetation/Tree Canopy: +52.4% → +119.0%), while Dense Urban Built-up (+65.3% → +67.3%) and Sparse Vegetation/Scrub-Grassland (−53.1% → −49.6%) stayed roughly where they were. That result actually matters: if the original increases were mostly a resolution artifact, matching the resolution should have shrunk the gap, not widened it. So I don't think this is primarily a sensor-resolution artifact — though this is still a nearest-neighbor resampling test, not a native 30m re-classification, so I can't fully rule out some leftover resolution effect.

**Step 5 — Resolving the largest ambiguous 2015 cluster with NDVI.**
The 2015 "Mixed Transitional Land" cluster covered 503.31 sq km — about a quarter of the city — way too big to just leave unresolved. Pulled up the 2015 NDVI layer and looked at this cluster's pixel-level NDVI distribution: 5th–95th percentile sat at 0.25–0.38, a tight, uniformly low-positive range with no natural split point between "bare" and "vegetated" pixels. That ruled out calling it genuinely bare ground. Reclassified the whole thing into "Sparse Vegetation/Scrub-Grassland" — its spectral signature is consistently sparsely-vegetated/fallow land, not exposed bare soil.

**Step 6 — Resolving the water/shadow ambiguity with NDWI.**
The 2015 "Ambiguous Mixed Dark Surface" cluster (55.19 sq km, quarry-shadow/forest-shadow) needed checking against 2015 NDWI to rule out hidden water pixels I might have missed. Only 0.1% of its pixels (83 of 63,382) had NDWI > 0 — not enough to call significant hidden water. Left this cluster as a disclosed 2015-only methodological artifact rather than jamming it into a category it doesn't belong in.

**Step 7 — Cross-year comparison.**
Built `compare_2015_2025.py` to map each year's independently-named categories onto one shared label set and merge on that. Kept the year-specific unmatched categories separate — the 2015 ambiguous dark-surface cluster, the 2025 mixed impervious-bare cluster — instead of forcing a correspondence between them that isn't real. Final result:

| Category | 2015 (sq km) | 2025 (sq km) | Change |
|---|---|---|---|
| Water Bodies | 17.16 | 36.82 | +114.6% |
| Dense Vegetation/Tree Canopy | 365.43 | 557.10 | +52.4% |
| Dense Urban Built-up | 303.92 | 502.24 | +65.3% |
| Sparse Vegetation/Scrub-Grassland | 1040.53 | 488.05 | −53.1% |
| Bare/Fallow Ground | 276.62 | 235.87 | −14.7% |
| Mixed Impervious-Bare (2025 only) | — | 52.08 | n/a |
| Ambiguous Dark Surface (2015 only) | 55.19 | — | n/a |

"Note: The table above reflects raw (non-common-masked) areas. See Step 4a for the resolution-matched, common-mask robustness check, which confirms these trends persist under stricter methodological conditions."

**Step 8 — What I think this actually means, and what I'm still not sure of.**
The biggest signal here is a large-scale conversion of former sparse-vegetation/fallow fringe land (a net loss of ~552 sq km from that category) into both urban built-up (+198 sq km) and dense vegetation (+192 sq km). That fits peri-urban development on one side and tree-cover maturation/greening on the other — not the simple "green space got paved over" story everyone tells about Bengaluru. Two numbers here I'm not just taking at face value: the +114.6% water body increase and the +52.4% dense vegetation increase both go against the usual Bengaluru "wetland/green loss" narrative, and my first instinct was that this was a resolution-bias effect — the 2015 layer's 30m Landsat pixels just structurally can't resolve small water bodies and fine tree-cover patches as well as the 2025 layer's 10m Sentinel-2 pixels can. But the resolution-matched common-mask check in Step 4a found both trends held up and actually got stronger under a stricter, identical-area comparison. That weakens the resolution-artifact explanation quite a bit. So at this point I think this is more likely genuine land-cover change — tree-canopy maturation, afforestation, maybe lake rehabilitation or better wet-season water retention — though I can't fully rule out some leftover resolution effect, since Step 4a is a resampling-based check and not a native 30m re-classification.
