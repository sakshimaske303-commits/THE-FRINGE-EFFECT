# THE FRINGE EFFECT
### Auditing a Decade of Land-Cover Transition and Cross-Resolution Bias in Bengaluru (2015–2025)

Remote Sensing Case Study 01

### 🔗 Live Dashboard

**[View the interactive dashboard →](https://the-fringe-effect-muxy7wgdmqfabg4oytfp4p.streamlit.app/)**

## Overview

This case study examines how Bengaluru's peri-urban land cover transitioned over a ten-year window (2015–2025), using independently classified Landsat 8 (2015) and Sentinel-2 (2025) unsupervised classifications. Rather than presenting a single "urban sprawl consumed green cover" narrative, the study is designed to interrogate what a decade of land-cover change actually looks like when measured carefully — including where the data agrees with the conventional decline story, where it complicates it, and where the measurement method itself introduces artifacts that must be separated from real environmental change.

The project treats two things as equally important deliverables: a set of cartographically polished comparison maps for a remote-sensing portfolio, and a transparent, reproducible quantitative pipeline (QGIS + Python/rasterio) that documents every classification ambiguity encountered and how it was resolved, rather than smoothing over the messiness of real unsupervised classification work.

## Objectives

1. Independently decode and quantify land-cover categories (water, dense vegetation, urban built-up, sparse vegetation/fallow land, bare ground) for 2015 and 2025 using unsupervised K-means classification, cross-referenced against same-date true-color imagery.
2. Resolve ambiguous or spectrally-mixed clusters — rather than forcing every cluster into a clean single-category label — using spectral indices (NDWI, NDVI) to make principled, data-driven reclassification decisions.
3. Build a validated, boundary-clipped area comparison between 2015 and 2025 that accounts for independently-generated cluster IDs across years.
4. Map the specific transition pathway of Bengaluru's peri-urban fringe: quantify how much former sparse-vegetation/fallow land converted into urban built-up versus dense vegetation over the decade.
5. Identify and explicitly quantify a resolution-bias effect arising from comparing a 30m Landsat-based classification (2015) against a 10m Sentinel-2-based classification (2025), particularly its impact on measured water body and fine vegetation change.
6. Produce a portfolio-quality set of comparison maps, charts, and a documented methodology suitable for public presentation, with all data-quality limitations disclosed rather than hidden.

## Data Sources

- **2015 layer:** Landsat 8 OLI/TIRS Collection 2, Level-2 Surface Reflectance; Jan–Apr 2015 median composite; <15% cloud filter; 30m resolution; bands SR_B2–SR_B7 + NDVI + NDWI; EPSG:4326; processed via Google Earth Engine + QGIS.
- **2025 layer:** Sentinel-2 Level-2A Surface Reflectance (Copernicus/ESA); Jan–Apr 2025 median composite; <10% cloud filter; 10m resolution; bands B2–B12 + NDVI + NDWI; EPSG:4326; processed via Google Earth Engine + QGIS.
- **Classification method (both years):** unsupervised K-means clustering (`ee.Clusterer.wekaKMeans`), 8 requested clusters.
- **Boundary:** `Bengaluru_Urban_Boundary.shp` (Bangalore Urban District, FAO GAUL Level-2).

## Key Findings

| Category | 2015 (sq km) | 2025 (sq km) | Change |
|---|---|---|---|
| Water Bodies | 17.16 | 36.82 | +114.6% |
| Dense Vegetation/Tree Canopy | 365.43 | 557.10 | +52.4% |
| Dense Urban Built-up | 303.92 | 502.24 | +65.3% |
| Sparse Vegetation/Scrub-Grassland | 1040.53 | 488.05 | −53.1% |
| Bare/Fallow Ground | 276.62 | 235.87 | −14.7% |
| Mixed Impervious-Bare (2025 only) | — | 52.08 | n/a |
| Ambiguous Dark Surface (2015 only) | 55.19 | — | n/a |

The dominant signal is a large-scale conversion of former sparse-vegetation/fallow fringe land (a net loss of ~552 sq km from that category) into both urban built-up (+198 sq km) and dense vegetation (+192 sq km) — consistent with peri-urban development on one side and tree-cover maturation/greening on the other, rather than a simple "green space paved over" story.

Because the two years use different sensor resolutions (30m vs. 10m), a resolution-matched **common-mask robustness check** was built specifically to test whether the water-body and dense-vegetation increases are real or a resolution artifact. Restricting both years to an identical 1824.13 sq km analyzable area, both trends *strengthened* rather than shrank (Water Bodies: +114.6% → +131.6%; Dense Vegetation: +52.4% → +119.0%), while Dense Urban Built-up and Sparse Vegetation remained roughly stable. This weakens the pure resolution-artifact explanation for those two counter-narrative trends, though a residual resolution effect cannot be fully ruled out given the resampling-based (rather than native re-classification) nature of the check. Full methodology, including cluster-decoding steps and flagged limitations, is documented in `FE_Project_Report.md`.

## Repository Structure

```
THE_FRINGE_EFFECT_CLEAN/
├── boundary/                       # Bengaluru_Urban_Boundary shapefile
├── dashboard/                      # Streamlit app
│   ├── app.py                      # Landing page
│   ├── data.py                     # Central results store (figures transcribed from outputs/)
│   ├── doc_viewer.py               # In-app PDF viewer component
│   ├── style.py                    # Theme/palette
│   ├── pages/
│   │   ├── 1_Findings_and_Robustness.py
│   │   └── 2_Explore_Trends.py
│   ├── assets/                     # Cartography images
│   ├── static/                     # Served PDFs (Executive Summary, Project Report)
│   └── requirements.txt            # Dashboard-only dependencies
├── scripts/                        # Area-quantification & robustness pipeline
│   ├── cluster_area_2015_clipped.py
│   ├── cluster_area_2025.py
│   ├── cluster_area_2025_clipped.py
│   ├── compare_2015_2025.py
│   ├── common_mask_comparison.py
│   ├── fix_2015_transitional.py
│   ├── fix_2015_water.py
│   ├── check_nodata_gap.py         # v1 — superseded by v2 (see note below)
│   └── check_nodata_gap_v2.py      # v2 — corrected to measure against the true boundary polygon area
├── outputs/                        # Pipeline CSV outputs (feeds dashboard/data.py)
├── FE_Executive_Summary.pdf
├── FE_Project_Report.md / .pdf     # Full methodology + development log
├── requirements.txt                # Root pipeline dependencies (this file)
└── .gitignore
```

**Note on `check_nodata_gap.py`:** an earlier version of this diagnostic measured NoData percentage against the boundary shapefile's rectangular bounding box, which overstates the true gap for an irregular district shape. `check_nodata_gap_v2.py` is the corrected version — it measures against the boundary polygon's actual area instead, and is the authoritative script. The v1 file is kept for the development trail but was not used for any reported figure.

## Tech Stack

- **Classification & indices:** Google Earth Engine (`ee.Clusterer.wekaKMeans`), QGIS
- **Analysis pipeline:** Python — `rasterio`, `geopandas`, `numpy`, `pandas`
- **Dashboard:** Streamlit, Plotly

## Running Locally

```bash
git clone https://github.com/sakshimaske303-commits/THE-FRINGE-EFFECT.git
cd THE-FRINGE-EFFECT

# To rerun the analysis pipeline (needs the raw rasters, excluded via .gitignore):
pip install -r requirements.txt
python scripts/cluster_area_2015_clipped.py

# To run the dashboard:
pip install -r dashboard/requirements.txt
streamlit run dashboard/app.py
```

## Author

**Sakshi D. Maske**
Independent Geospatial Researcher

## License

This project is licensed under CC BY 4.0 — you are free to share and adapt this work for any purpose, including commercially, with attribution.
