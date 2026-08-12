import streamlit as st
import os
from style import inject_css, card, page_title, map_image, RED, BLUE, YELLOW, BG_CARD, BG_PANEL, CREAM
import data as d

st.set_page_config(
    page_title="The Fringe Effect | Bengaluru Land-Cover Case Study",
    page_icon="🌆",
    layout="wide",
    initial_sidebar_state="expanded",
)
inject_css()

st.markdown(
    f"""
    <div style="text-align:center; padding: 1.2rem 0 0.4rem 0;">
        <div class="fe-badge" style="font-size:0.85rem;">REMOTE SENSING · LAND-COVER CHANGE · URBAN GEOGRAPHY</div>
        <div class="fe-hero-title">THE FRINGE EFFECT</div>
        <p style="color:{YELLOW}; font-family:'Montserrat',sans-serif; font-weight:700; font-size:1.15rem; margin-top:0.2rem;">
            A Decade of Land-Cover Transition and Cross-Resolution Bias Audit in Bengaluru ({d.YEAR_1}&ndash;{d.YEAR_2})
        </p>
        <p style="color:#9AA5B8; font-size:0.95rem;">Sakshi D. Maske &nbsp;·&nbsp; Bengaluru, Karnataka, India &nbsp;·&nbsp; Remote Sensing Case Study 01</p>
    </div>
    """,
    unsafe_allow_html=True,
)

st.markdown("---")

col1, col2, col3, col4 = st.columns(4)
col1.metric("Water Bodies", f"+{d.CHANGE_PCT[0]}%", help=f"{d.AREA_2015_KM2[0]} → {d.AREA_2025_KM2[0]} sq km")
col2.metric("Dense Vegetation", f"+{d.CHANGE_PCT[1]}%", help=f"{d.AREA_2015_KM2[1]} → {d.AREA_2025_KM2[1]} sq km")
col3.metric("Dense Urban Built-up", f"+{d.CHANGE_PCT[2]}%", help=f"{d.AREA_2015_KM2[2]} → {d.AREA_2025_KM2[2]} sq km")
col4.metric("Sparse Veg / Fallow", f"{d.CHANGE_PCT[3]}%", help=f"{d.AREA_2015_KM2[3]} → {d.AREA_2025_KM2[3]} sq km")

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# THREE CARDS
# ============================================================
card(
    "The Question",
    """
    <p>The conventional Bengaluru narrative is simple: urban sprawl is paving over the city's green
    peri-urban fringe. This case study tests that story carefully, using two independently classified
    satellite layers a decade apart, rather than assuming the answer. Does the data show a clean
    "green cover lost to concrete" story &mdash; or something more complicated, where measurement
    method and real land-cover change are tangled together and need to be pulled apart?</p>
    """,
    badge="Research Question",
)

card(
    "The Approach",
    f"""
    <p>Independent unsupervised K-means classification of {d.SENSOR_1} ({d.YEAR_1}) and {d.SENSOR_2}
    ({d.YEAR_2}) imagery, each decoded by manually cross-referencing cluster IDs against true-color
    basemaps at multiple locations per cluster &mdash; not assumed from color alone. Ambiguous clusters
    were resolved using NDVI/NDWI spectral evidence rather than forced into a clean label. Because the
    two years use different sensor resolutions (30 m vs. 10 m), a second resolution-matched "common
    mask" pipeline was built specifically to test whether the headline trends are real or a resolution
    artefact.</p>
    """,
    badge="Methodology",
)

card(
    "Headline Finding",
    f"""
    <p style="font-size:1.4rem; color:{YELLOW}; font-weight:800; margin-bottom:0.2rem;">
        ~{d.SPARSE_VEG_NET_LOSS_KM2} sq km lost
    </p>
    <p style="color:#9AA5B8; margin-top:0;">from sparse-vegetation/fallow fringe land, {d.YEAR_1}&ndash;{d.YEAR_2}</p>
    <hr>
    <p style="font-size:1.4rem; color:{YELLOW}; font-weight:800; margin-bottom:0.2rem;">
        +{d.URBAN_NET_GAIN_KM2} sq km urban &nbsp;|&nbsp; +{d.DENSE_VEG_NET_GAIN_KM2} sq km dense vegetation
    </p>
    <p style="color:#9AA5B8; margin-top:0;">the lost fringe land split between two very different outcomes, not one</p>
    <hr>
    <p style="font-size:1.4rem; color:{YELLOW}; font-weight:800; margin-bottom:0.2rem;">
        Not a resolution artefact
    </p>
    <p style="color:#9AA5B8; margin-top:0;">a resolution-matched robustness check strengthens, not weakens, the water-body and vegetation increases</p>
    """,
    badge="At A Glance",
)

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# CARTOGRAPHY PREVIEW
# ============================================================
st.markdown(
    f"""
    <p style="text-align: center; color:{YELLOW}; font-weight:700; font-size:1.1rem; margin-bottom:0.3rem;">
        Cartography Preview
    </p>
    <p style="text-align: center; color:#9AA5B8; font-size:0.88rem; margin-bottom:0.8rem;">
        Full-resolution posters are in the Project Report and GitHub repository.
    </p>
    """,
    unsafe_allow_html=True,
)

img_col1, img_col2 = st.columns(2)
with img_col1:
    st.image(map_image("bengaluru_thumb.jpg"), use_container_width=True,
              caption="True Color + Land Cover Classification")
with img_col2:
    st.image(map_image("bengaluru_ndvi_thumb.jpg"), use_container_width=True,
              caption="NDVI & NDWI — Vegetation & Water Dynamics")

st.markdown("<br>", unsafe_allow_html=True)
st.markdown(
    f"""
    <p style="text-align:center; color:#9AA5B8; font-size:0.9rem;">
        Use the sidebar to navigate — Findings &amp; Robustness has the full comparison table, charts,
        and the resolution-bias check. (Author and GitHub link are at the bottom of this page.)
    </p>
    """,
    unsafe_allow_html=True,
)

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# DOCUMENTATION — Executive Summary + Project Report only
# ============================================================
BASE_DIR = os.path.dirname(os.path.abspath(__file__))   # .../dashboard
ROOT_DIR = os.path.dirname(BASE_DIR)                     # repo root

st.markdown(
    f"""
    <p style="text-align: center; color:{YELLOW}; font-weight:700; font-size:1.1rem; margin-bottom:0.5rem;">
        Documentation
    </p>
    """,
    unsafe_allow_html=True,
)

doc_col1, doc_col2 = st.columns(2)

with doc_col1:
    pdf_path = os.path.join(ROOT_DIR, "FE_Executive_Summary.pdf")
    try:
        with open(pdf_path, "rb") as f:
            st.download_button(
                label="⚡ Executive Summary",
                data=f,
                file_name="FE_Executive_Summary.pdf",
                mime="application/pdf",
                use_container_width=True
            )
    except FileNotFoundError:
        st.warning("FE_Executive_Summary.pdf not found.")

with doc_col2:
    pdf_path = os.path.join(ROOT_DIR, "FE_Project_Report.pdf")
    try:
        with open(pdf_path, "rb") as f:
            st.download_button(
                label="📄 Project Report",
                data=f,
                file_name="FE_Project_Report.pdf",
                mime="application/pdf",
                use_container_width=True
            )
    except FileNotFoundError:
        st.warning("FE_Project_Report.pdf not found.")

# ============================================================
# FOOTER
# ============================================================
st.markdown(
    f"""
    <div style='
        background-color:rgba(228, 87, 46, 0.08);
        border: 2px solid {RED};
        border-radius: 14px;
        padding: 28px 32px;
        margin-top: 2.5rem;
        text-align: center;
    '>
        <p style='font-size:2rem; font-weight:800; color:{YELLOW}; margin-bottom:4px;'>
            Sakshi D. Maske
        </p>
        <p style='font-size:1.05rem; color:#9AA5B8; margin-top:0; margin-bottom:18px;'>
            Independent Geospatial Researcher
        </p>
        <a href='https://github.com/sakshimaske303-commits/THE-FRINGE-EFFECT' target='_blank' class='fe-footer-link' style='
            display:inline-block;
            background-color:{RED};
            padding:12px 26px;
            border-radius:8px;
            text-decoration:none;
        '>
            <span style='color:{CREAM} !important; font-weight:700; font-size:1rem;'>
                🔗 View Full Project on GitHub
            </span>
        </a>
    </div>
    """,
    unsafe_allow_html=True,
)
