import streamlit as st
import pandas as pd
import plotly.graph_objects as go
from style import inject_css, card, page_title, RED, BLUE, YELLOW, BG_CARD, CREAM
import data as d

st.set_page_config(page_title="FINDINGS & ROBUSTNESS | The Fringe Effect", page_icon="📊", layout="wide")
inject_css()

page_title("📊 FINDINGS & ROBUSTNESS", "The 2015–2025 comparison, and the checks run to separate real change from measurement artefact")

# ============================================================
# ROBUSTNESS AT A GLANCE
# ============================================================
st.markdown(
    f"""
    <div style="
        background: linear-gradient(145deg, {BG_CARD}, #111827);
        border: 1px solid {RED};
        border-radius: 12px;
        padding: 1rem 1.3rem;
        margin-bottom: 1.4rem;
    ">
        <div style="color:{YELLOW}; font-family:'Montserrat',sans-serif; font-weight:800;
                    font-size:0.85rem; letter-spacing:0.6px; text-transform:uppercase; margin-bottom:0.7rem;">
            🔍 Robustness At a Glance
        </div>
        <div style="display:flex; flex-wrap:wrap; gap:0.5rem;">
            <span style="background:rgba(46,204,113,0.15); border:1px solid #2ECC71; color:#2ECC71;
                         padding:0.35rem 0.8rem; border-radius:999px; font-size:0.82rem; font-weight:600;">
                ✓ Cluster value 0 correctly identified as source-raster NoData (cloud mask), not a false empty K-means cluster
            </span>
            <span style="background:rgba(46,204,113,0.15); border:1px solid #2ECC71; color:#2ECC71;
                         padding:0.35rem 0.8rem; border-radius:999px; font-size:0.82rem; font-weight:600;">
                ✓ Resolution-matched common-mask check run — water and vegetation increases strengthened, not weakened
            </span>
            <span style="background:rgba(46,204,113,0.15); border:1px solid #2ECC71; color:#2ECC71;
                         padding:0.35rem 0.8rem; border-radius:999px; font-size:0.82rem; font-weight:600;">
                ✓ Largest ambiguous cluster (503 sq km) resolved via NDVI distribution, not forced into a label
            </span>
            <span style="background:rgba(46,204,113,0.15); border:1px solid #2ECC71; color:#2ECC71;
                         padding:0.35rem 0.8rem; border-radius:999px; font-size:0.82rem; font-weight:600;">
                ✓ Water/shadow ambiguity tested via NDWI — only {d.AMBIGUOUS_DARK_SURFACE_HIDDEN_WATER_PCT}% of pixels showed a hidden-water signal
            </span>
            <span style="background:rgba(244,183,64,0.15); border:1px solid {YELLOW}; color:{YELLOW};
                         padding:0.35rem 0.8rem; border-radius:999px; font-size:0.82rem; font-weight:700;">
                ! A third year (2005) was attempted and abandoned as unusable — study scope reduced from 3 years to 2, disclosed rather than hidden
            </span>
            <span style="background:rgba(244,183,64,0.15); border:1px solid {YELLOW}; color:{YELLOW};
                         padding:0.35rem 0.8rem; border-radius:999px; font-size:0.82rem; font-weight:700;">
                ! Common-mask check uses nearest-neighbor resampling, not a native 30 m re-classification — a residual resolution effect can't be fully excluded
            </span>
        </div>
    </div>
    """,
    unsafe_allow_html=True,
)

c1, c2, c3 = st.columns(3)
c1.metric("NoData Masked, 2015", f"{d.NODATA_PCT_2015}%", help="Of district area — cloud-masked pixels")
c2.metric("NoData Masked, 2025", f"{d.NODATA_PCT_2025}%", help="Of district area — cloud-masked pixels")
c3.metric("Common-Mask Analysis Area", f"{d.COMMON_MASK_AREA_KM2:,.0f} sq km", help=f"Of ~{d.COMMON_MASK_FULL_DISTRICT_KM2:,.0f} sq km full district")

st.markdown("## 2015 → 2025 Land-Cover Comparison")
st.markdown(
    "Raw (non-common-masked) areas for the five categories present in both years, plus each year's "
    "unmatched category — kept separate rather than forced into a false correspondence."
)

table_rows = list(zip(d.CATEGORIES, d.AREA_2015_KM2, d.AREA_2025_KM2, d.CHANGE_KM2, d.CHANGE_PCT))
table_rows.append(("Mixed Impervious-Bare (2025 only)", None, d.MIXED_IMPERVIOUS_BARE_2025_KM2, None, None))
table_rows.append(("Ambiguous Dark Surface (2015 only)", d.AMBIGUOUS_DARK_SURFACE_2015_KM2, None, None, None))

df = pd.DataFrame(table_rows, columns=["Category", "2015 (sq km)", "2025 (sq km)", "Change (sq km)", "Change (%)"])
st.dataframe(df, use_container_width=True, hide_index=True)

fig = go.Figure()
fig.add_trace(go.Bar(name=f"{d.YEAR_1}", x=d.CATEGORIES, y=d.AREA_2015_KM2, marker_color=BLUE))
fig.add_trace(go.Bar(name=f"{d.YEAR_2}", x=d.CATEGORIES, y=d.AREA_2025_KM2, marker_color=RED))
fig.update_layout(
    barmode="group",
    plot_bgcolor=BG_CARD,
    paper_bgcolor=BG_CARD,
    font=dict(color=CREAM, family="Inter"),
    xaxis=dict(gridcolor="#2A3244", tickfont=dict(size=10)),
    yaxis=dict(title="Area (sq km)", gridcolor="#2A3244"),
    legend=dict(bgcolor="rgba(0,0,0,0)"),
    margin=dict(l=10, r=10, t=30, b=10),
    height=440,
)
st.plotly_chart(fig, width='stretch')

card(
    "Reading the Change",
    f"""
    <p>Sparse-vegetation/fallow fringe land lost roughly <b>{d.SPARSE_VEG_NET_LOSS_KM2} sq km</b> over the
    decade &mdash; but it did not go to one destination. Urban built-up gained <b>{d.URBAN_NET_GAIN_KM2} sq
    km</b> and dense vegetation gained <b>{d.DENSE_VEG_NET_GAIN_KM2} sq km</b>, roughly evenly split. This is
    consistent with peri-urban development on one side and tree-cover maturation/greening on the other &mdash;
    not a simple "green space paved over" story.</p>
    """,
    badge="Interpretation",
)

st.markdown("## Is the Water & Vegetation Increase a Resolution Artefact?")
st.markdown(
    f"2015 uses 30 m Landsat, 2025 uses 10 m Sentinel-2 &mdash; finer resolution could inflate small "
    f"water bodies and fine tree-cover patches. To test this, 2025 was resampled to the 2015 grid and both "
    f"years restricted to an identical {d.COMMON_MASK_AREA_KM2:,.0f} sq km analyzable area."
)

fig2 = go.Figure()
fig2.add_trace(go.Bar(
    name="Raw comparison", x=d.COMMON_MASK_CATEGORIES, y=d.COMMON_MASK_CHANGE_PCT_RAW,
    marker_color=BLUE,
    text=[f"{v:+.1f}%" for v in d.COMMON_MASK_CHANGE_PCT_RAW], textposition="outside",
))
fig2.add_trace(go.Bar(
    name="Resolution-matched (common mask)", x=d.COMMON_MASK_CATEGORIES, y=d.COMMON_MASK_CHANGE_PCT_MASKED,
    marker_color=YELLOW,
    text=[f"{v:+.1f}%" for v in d.COMMON_MASK_CHANGE_PCT_MASKED], textposition="outside",
))
fig2.update_layout(
    barmode="group",
    plot_bgcolor=BG_CARD,
    paper_bgcolor=BG_CARD,
    font=dict(color=CREAM, family="Inter"),
    xaxis=dict(gridcolor="#2A3244", tickfont=dict(size=10)),
    yaxis=dict(title="Change, 2015→2025 (%)", gridcolor="#2A3244"),
    legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=1.12),
    margin=dict(l=10, r=10, t=50, b=10),
    height=440,
)
st.plotly_chart(fig2, width='stretch')
st.caption(
    "If the original increases were primarily a resolution artefact, resolution-matching should have "
    "reduced the gap — instead the water-body (+114.6% → +131.6%) and dense vegetation (+52.4% → +119.0%) "
    "increases strengthened, while urban built-up and sparse vegetation stayed roughly stable."
)

card(
    "Honest Limitation",
    f"""
    <p>The persistence and strengthening of the water and vegetation trends under a stricter test weakens
    the pure resolution-artefact explanation, but does not fully close it: this is a nearest-neighbor
    <i>resampling</i>-based test, not a native 30 m re-classification of the 2025 imagery, so a residual
    resolution effect cannot be completely excluded. A third year (2005) was also attempted for a longer
    time-series and abandoned &mdash; the underlying imagery lacked discernible spatial structure at 30 m,
    an assessed data-quality limitation rather than a labeling failure &mdash; so the study scope was
    revised from three years to two on the grounds that a defensible two-year study beats a three-year
    study built on one unreliable year.</p>
    """,
    badge="Methodological Limitation",
)
