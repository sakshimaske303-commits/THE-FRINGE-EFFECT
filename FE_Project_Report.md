# Project Report

## The Fringe Effect: Auditing a Decade of Land-Cover Transition and Cross-Resolution Bias in Bengaluru (2015–2025)

### 🔗 Live Dashboard

**[View the interactive dashboard →](https://the-fringe-effect-muxy7wgdmqfabg4oytfp4p.streamlit.app/)**

### Overview

This case study examines how Bengaluru's peri-urban land cover transitioned over a ten-year window (2015–2025), using independently classified Landsat 8 (2015) and Sentinel-2 (2025) unsupervised classifications. Rather than presenting a single "urban sprawl consumed green cover" narrative, the study is designed to interrogate what a decade of land-cover change actually looks like when measured carefully — including where the data agrees with the conventional decline story, where it complicates it, and where the measurement method itself introduces artifacts that must be separated from real environmental change.

The project treats two things as equally important deliverables: a set of cartographically polished comparison maps for a remote-sensing portfolio, and a transparent, reproducible quantitative pipeline (QGIS + Python/rasterio) that documents every classification ambiguity encountered and how it was resolved, rather than smoothing over the messiness of real unsupervised classification work.

### Objectives

1. Independently decode and quantify land-cover categories (water, dense vegetation, urban built-up, sparse vegetation/fallow land, bare ground) for 2015 and 2025 using unsupervised K-means classification, cross-referenced against same-date true-color imagery.
2. Resolve ambiguous or spectrally-mixed clusters — rather than forcing every cluster into a clean single-category label — using spectral indices (NDWI, NDVI) to make principled, data-driven reclassification decisions.
3. Build a validated, boundary-clipped area comparison between 2015 and 2025 that accounts for independently-generated cluster IDs across years.
4. Map the specific transition pathway of Bengaluru's peri-urban fringe: quantify how much former sparse-vegetation/fallow land converted into urban built-up versus dense vegetation over the decade.
5. Identify and explicitly quantify a resolution-bias effect arising from comparing a 30m Landsat-based classification (2015) against a 10m Sentinel-2-based classification (2025), particularly its impact on measured water body and fine vegetation change.
6. Produce a portfolio-quality set of comparison maps, charts, and a documented methodology suitable for public presentation, with all data-quality limitations disclosed rather than hidden.

---

# Development Log

**Data sources:**
- 2015 layer: Landsat 8 OLI/TIRS Collection 2, Level-2 Surface Reflectance; Jan–Apr 2015 median composite; <15% cloud filter; 30m resolution; bands SR_B2–SR_B7 + NDVI + NDWI; EPSG:4326; processed via Google Earth Engine + QGIS.
- 2025 layer: Sentinel-2 Level-2A Surface Reflectance (Copernicus/ESA); Jan–Apr 2025 median composite; <10% cloud filter; 10m resolution; bands B2–B12 + NDVI + NDWI; EPSG:4326; processed via Google Earth Engine + QGIS.
- Classification method (both years): unsupervised K-means clustering (`ee.Clusterer.wekaKMeans`), 8 requested clusters.
- Boundary: `Bengaluru_Urban_Boundary.shp` (Bangalore Urban District, FAO GAUL Level-2).

**Step 1 — Manual cluster decoding, 2025 layer.**
Each of the 8 K-means cluster IDs was cross-referenced against the Google hybrid basemap across multiple independent locations per cluster. Clusters 2 and 3 (visually distinct as "bright rooftops" vs. "urban fabric") were found to interleave randomly within the same city blocks on closer inspection — a sub-pixel/salt-and-pepper mixing artifact rather than a genuine land-cover distinction — and were merged into a single "Dense Urban Built-up" category. This yielded 6 decoded categories: Bare/Fallow Agricultural Soil, Dense Urban Built-up, Sparse Vegetation/Dry Scrub-Grassland, Mixed Impervious-Bare Surface, Water Bodies, and Dense Vegetation/Tree Canopy. Value 0, which never appeared in the Symbology → Classify listing, was initially assumed to be an empty K-means cluster. Further investigation revealed a more precise explanation: 0 is the source raster's designated NoData value, automatically assigned to cloud-masked pixels excluded from the median composite — not a classification output at all. QGIS's Classify function excludes file-level NoData by design, which is why it never appeared as a listed cluster. This NoData masking affected 13.9% of the district area in the 2025 layer 



**Step 2 — Manual cluster decoding, 2015 layer.**
Repeated independently, since K-means was run separately per year and cluster IDs carry no meaning across years. Decoding was cross-checked against `Bengaluru_TrueColor_2015` rather than the current live basemap, to avoid contaminating 2015 labels with post-2015 land-use change. Six lakes (Yele Mallappa Shetty, Chinnagenahalli, Madiwala, Agara, Hosakere, Hesaraghatta) confirmed a clean water-body cluster; two locations (Rajajinagar/Magadi Road, Majestic/Chickpete) confirmed the dense urban core cluster; Sulikere District Forest confirmed the dense-vegetation cluster; Hesaraghatta Grass Farm confirmed the sparse-vegetation/agricultural cluster. Two clusters resisted clean single-label decoding: one matched both an exposed stone quarry pit and genuine dense forest canopy (both read as low-reflectance "dark surface" at 30m); another matched both bare industrial development plots and cultivated-fallow fields. Both were retained as explicitly flagged mixed/ambiguous categories rather than forced into false precision. Cluster ID-to-color mapping was subsequently confirmed directly from the QGIS Symbology legend (IDs 1–7 populated). Consistent with the 2025 layer, value 0 was confirmed to be the source raster's NoData flag rather than a genuine cluster, affecting 5.4% of the district area in the 2015 layer — the lower figure relative to 2025 (13.9%) likely reflecting differences in cloud cover during each acquisition window.

**Step 3 — Attempted and abandoned 2005 inclusion.**
A third year (2005) was attempted but found unusable: the underlying true-color imagery lacked discernible spatial structure at 30m even under close inspection, producing an unreadable, unlabelable classified output. This was assessed as a genuine data-quality limitation (likely finer real-world land parcelization in a then-rural landscape, compounded by sensor noise) rather than a labeling failure, and the study scope was revised from a three-year to a two-year (2015–2025) comparison on the grounds that a defensible two-year study is preferable to a three-year study built on one unreliable year.

**Step 4 — Python area-quantification pipeline.**
Built a `rasterio`-based pipeline (`cluster_area_2025_clipped.py`, `cluster_area_2015_clipped.py`) that clips each classified raster to the urban boundary via `rasterio.mask.mask()`, counts pixels per cluster, and converts to hectares/sq km using a degrees-to-meters approximation appropriate to Bengaluru's latitude (both rasters are stored in EPSG:4326, i.e. degrees, not native meters). The 2025 run initially returned an implausible ~1598 sq km for the "empty" cluster 0 before boundary-clipping was added — the raster's full rectangular extent, including area outside the study boundary, was being counted as a fake category. Post-clip, 2025 totalled 1872.16 sq km (close to the district's actual ~2196 sq km) across 6 categories (7 cluster IDs, since clusters 2 and 3 both map to Dense Urban Built-up); 2015 totalled 2058.86 sq km across 7 categories.

**Step 4a — Common-mask robustness check** : Because the 2015 and 2025 NoData masks differed in extent (5.4% vs 13.9% of the district area), raw area comparisons implicitly compared two non-identical study areas. To test whether this discrepancy — or the underlying resolution difference between sensors — was driving the observed trends, a second pipeline (common_mask_comparison.py) was built: the 2025 classification was resampled via nearest-neighbor onto the 2015 (30m) grid, and the intersection of both years' valid-pixel masks was applied, restricting both years to an identical 1824.13 sq km analyzable area (compared to the district's full ~2181.51 sq km). Under this stricter, resolution-matched comparison, the water body and dense vegetation increases did not shrink — they strengthened (Water Bodies: +114.6% → +131.6%; Dense Vegetation/Tree Canopy: +52.4% → +119.0%), while Dense Urban Built-up (+65.3% → +67.3%) and Sparse Vegetation/Scrub-Grassland (−53.1% → −49.6%) remained roughly stable. This is a meaningful robustness result: if the original increases were primarily a resolution artifact, resolution-matching should have reduced the gap, not widened it. The persistence and strengthening of these trends under a stricter test suggests they are not primarily a sensor-resolution artifact, though this remains a nearest-neighbor resampling-based test rather than a native 30m re-classification, so some residual resolution effect cannot be fully excluded.

**Step 5 — Resolving the largest ambiguous 2015 cluster via NDVI.**
The 2015 "Mixed Transitional Land" cluster covered 503.31 sq km — roughly a quarter of the city — too large to leave unresolved. Using the 2015 NDVI layer, its pixel-level NDVI distribution was examined (5th–95th percentile: 0.25–0.38) and found to occupy a tight, uniformly low-positive range with no natural split point between "bare" and "vegetated" pixels. This ruled out treating it as a genuinely bare-ground category; it was reclassified in full into "Sparse Vegetation/Scrub-Grassland," on the evidence that its spectral signature is consistently that of sparsely-vegetated/fallow land rather than exposed bare soil.

**Step 6 — Resolving the water/shadow ambiguity via NDWI.**
The 2015 "Ambiguous Mixed Dark Surface" cluster (55.19 sq km, quarry-shadow/forest-shadow) was checked against 2015 NDWI to test whether it concealed unrecognized water pixels. Only 0.1% of its pixels (83 of 63,382) had NDWI > 0, ruling out significant hidden water; the cluster was left as a disclosed 2015-only methodological artifact rather than folded into any clean category.

**Step 7 — Cross-year comparison.**
Built `compare_2015_2025.py` to map each year's independently-named categories onto a shared label set and merge on that shared label, explicitly keeping year-specific unmatched categories (the 2015 ambiguous dark-surface cluster; the 2025 mixed impervious-bare cluster) separate rather than forcing a false correspondence. Final result:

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

**Step 8 — Interpretation and flagged limitations.**
The dominant signal is a large-scale conversion of former sparse-vegetation/fallow fringe land (a net loss of ~552 sq km from that category) into both urban built-up (+198 sq km) and dense vegetation (+192 sq km) — consistent with peri-urban development on one side and tree-cover maturation/greening on the other, rather than a simple "green space paved over" story. Two findings are flagged as requiring further methodological scrutiny before being reported as confirmed trends: the +114.6% water body increase and the +52.4% dense vegetation increase both run counter to the conventional Bengaluru "wetland/green loss" narrative, and were initially suspected to reflect a resolution-bias effect — the 2015 layer's 30m Landsat pixels being structurally less able to resolve small water bodies and fine tree-cover patches than the 2025 layer's 10m Sentinel-2 pixels. However, a resolution-matched common-mask robustness check (Step 4a) found that both trends persisted and strengthened under stricter, identical-area comparison conditions, weakening the pure resolution-artifact explanation. These findings are now interpreted as more likely reflecting genuine land-cover change — plausibly tree-canopy maturation/afforestation and lake rehabilitation or improved wet-season water retention — though a residual resolution effect cannot be fully ruled out given the resampling-based (rather than native re-classification) nature of the robustness check.
