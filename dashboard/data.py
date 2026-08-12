"""
data.py — Central results store for The Fringe Effect dashboard.

Figures are transcribed directly from outputs/comparison_2015_2025.csv,
outputs/comparison_common_mask.csv, outputs/cluster_area_2015_clipped.csv,
and outputs/cluster_area_2025_clipped.csv (see scripts/ for the pipeline
that produced them). Update here if any script is re-run and values change —
every dashboard page reads from this single module.
"""

# ---- Study parameters ------------------------------------------------------
YEAR_1 = 2015
YEAR_2 = 2025
SENSOR_1 = "Landsat 8 OLI/TIRS Collection 2 (30 m)"
SENSOR_2 = "Sentinel-2 L2A Surface Reflectance (10 m)"
BOUNDARY = "Bangalore Urban District (FAO GAUL Level-2)"
DISTRICT_AREA_KM2_APPROX = 2196

# ---- NoData masking (Step 1-2) ---------------------------------------------
NODATA_PCT_2015 = 5.4
NODATA_PCT_2025 = 13.9

# ---- Raw (non-common-masked) area totals, post-boundary-clip (Step 4) -----
TOTAL_AREA_2015_KM2 = 2058.86
TOTAL_AREA_2025_KM2 = 1872.16

# ---- Shared-category comparison, raw areas (Step 7) ------------------------
CATEGORIES = [
    "Water Bodies",
    "Dense Vegetation / Tree Canopy",
    "Dense Urban Built-up",
    "Sparse Vegetation / Scrub-Grassland",
    "Bare / Fallow Ground",
]
AREA_2015_KM2 = [17.157, 365.434, 303.922, 1040.531, 276.624]
AREA_2025_KM2 = [36.817, 557.104, 502.239, 488.054, 235.867]
CHANGE_PCT = [114.6, 52.4, 65.3, -53.1, -14.7]
CHANGE_KM2 = [19.66, 191.67, 198.317, -552.477, -40.757]

# Year-specific unmatched categories
MIXED_IMPERVIOUS_BARE_2025_KM2 = 52.081       # 2025-only
AMBIGUOUS_DARK_SURFACE_2015_KM2 = 55.194      # 2015-only

# ---- Dominant transition signal (Step 8) -----------------------------------
SPARSE_VEG_NET_LOSS_KM2 = 552               # ~552 sq km lost from sparse-veg/fallow fringe
URBAN_NET_GAIN_KM2 = 198                    # gained by urban built-up
DENSE_VEG_NET_GAIN_KM2 = 192                # gained by dense vegetation

# ---- Common-mask robustness check, resolution-matched (Step 4a) -----------
COMMON_MASK_AREA_KM2 = 1824.13
COMMON_MASK_FULL_DISTRICT_KM2 = 2181.51

COMMON_MASK_CATEGORIES = [
    "Water Bodies",
    "Dense Vegetation / Tree Canopy",
    "Dense Urban Built-up",
    "Sparse Vegetation / Scrub-Grassland",
    "Bare / Fallow Ground",
]
COMMON_MASK_CHANGE_PCT_RAW = [114.6, 52.4, 65.3, -53.1, -14.7]
COMMON_MASK_CHANGE_PCT_MASKED = [131.6, 119.0, 67.3, -49.6, -13.5]

# Common-mask absolute areas (2015 / 2025), same category order as COMMON_MASK_CATEGORIES
COMMON_MASK_AREA_2015_KM2 = [14.245, 244.041, 297.184, 947.153, 267.769]
COMMON_MASK_AREA_2025_KM2 = [32.988, 534.356, 497.217, 477.409, 231.709]
COMMON_MASK_CHANGE_KM2 = [18.743, 290.315, 200.033, -469.744, -36.061]

COMMON_MASK_MIXED_IMPERVIOUS_BARE_2025_KM2 = 50.451   # 2025-only, common-mask
COMMON_MASK_AMBIGUOUS_DARK_SURFACE_2015_KM2 = 53.736  # 2015-only, common-mask

# ---- Full category list incl. year-only categories, for composition charts -
ALL_CATEGORIES = CATEGORIES + [
    "Mixed Impervious-Bare Surface (2025 only)",
    "Ambiguous Dark Surface (2015 only)",
]
ALL_AREA_2015_KM2 = AREA_2015_KM2 + [0.0, AMBIGUOUS_DARK_SURFACE_2015_KM2]
ALL_AREA_2025_KM2 = AREA_2025_KM2 + [MIXED_IMPERVIOUS_BARE_2025_KM2, 0.0]

ALL_COMMON_MASK_AREA_2015_KM2 = COMMON_MASK_AREA_2015_KM2 + [0.0, COMMON_MASK_AMBIGUOUS_DARK_SURFACE_2015_KM2]
ALL_COMMON_MASK_AREA_2025_KM2 = COMMON_MASK_AREA_2025_KM2 + [COMMON_MASK_MIXED_IMPERVIOUS_BARE_2025_KM2, 0.0]

# ---- Ambiguity-resolution checks (Steps 5-6) -------------------------------
MIXED_TRANSITIONAL_2015_KM2 = 503.31          # resolved into Sparse Veg via NDVI
MIXED_TRANSITIONAL_NDVI_P5_P95 = (0.25, 0.38)  # tight, uniformly low-positive — no bare/veg split point

AMBIGUOUS_DARK_SURFACE_KM2 = 55.19
AMBIGUOUS_DARK_SURFACE_NDWI_HIDDEN_WATER_PIXELS = 83
AMBIGUOUS_DARK_SURFACE_TOTAL_PIXELS = 63382
AMBIGUOUS_DARK_SURFACE_HIDDEN_WATER_PCT = round(
    AMBIGUOUS_DARK_SURFACE_NDWI_HIDDEN_WATER_PIXELS / AMBIGUOUS_DARK_SURFACE_TOTAL_PIXELS * 100, 1
)  # 0.1%
