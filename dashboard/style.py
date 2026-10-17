# colours, CSS and small layout helpers for the dashboard
import os
import streamlit as st

# ---- Palette --------------------------------------------------------------
BG_PRIMARY = "#0B0E14"   # near-black — app background
BG_PANEL   = "#12161F"   # panel / sidebar background
BG_CARD    = "#1B212D"   # card background
RED        = "#E4572E"   # primary accent — built-up / alert
RED_LIGHT  = "#F2784F"   # hover / lighter accent
BLUE       = "#3A86C8"   # secondary accent — water / data
BLUE_LIGHT = "#8FC3E8"   # tint of blue — for category palettes
YELLOW     = "#F4B740"   # tertiary accent — headings / highlight
YELLOW_DARK = "#C98F1E"  # shade of yellow — for category palettes
GREY       = "#8C8C99"   # neutral — unmatched / ambiguous categories
GREY_DARK  = "#5A5A66"   # neutral, darker
CREAM      = "#F2F0E8"   # primary text on dark background

CLASS_COLORS = {
    "Water": "#2f7fd1",
    "Trees": "#2e7d32",
    "Open vegetation and cropland": "#c9d36a",
    "Built-up": "#d7301f",
    "Bare ground": "#b08d63",
}
LOSS = "#E4572E"
GAIN = "#2E9E5B"


def inject_css():
    st.markdown(
        f"""
        <style>
        .stApp {{
            background-color: {BG_PRIMARY};
        }}
        .block-container {{
            padding-top: 1.8rem !important;
        }}
        section[data-testid="stSidebar"] {{
            background-color: {BG_PANEL};
        }}
        h1, h2, h3, h4, h5, h6 {{
            color: {CREAM} !important;
            font-family: 'Montserrat', sans-serif;
        }}
        p, li, span, div {{
            font-family: 'Inter', sans-serif;
        }}
        .fe-badge {{
            display: inline-block;
            background-color: {RED};
            color: {CREAM} !important;
            font-family: 'Montserrat', sans-serif;
            font-weight: 800;
            font-size: 0.75rem;
            letter-spacing: 0.8px;
            text-transform: uppercase;
            padding: 0.3rem 0.9rem;
            border-radius: 999px;
            margin-bottom: 0.6rem;
        }}
        .fe-hero-title {{
            font-family: 'Montserrat', sans-serif;
            font-weight: 900;
            font-size: 3.2rem;
            letter-spacing: 1px;
            color: {CREAM};
            margin: 0.3rem 0 0.2rem 0;
            line-height: 1.05;
        }}
        .fe-page-title-wrap {{
            padding: 0.6rem 0 1rem 0;
        }}
        .fe-page-title {{
            font-family: 'Montserrat', sans-serif;
            font-weight: 900;
            font-size: 2.1rem;
            color: {CREAM};
        }}
        .fe-page-subtitle {{
            color: #A9B0BD;
            font-size: 1rem;
            margin-top: 0.2rem;
        }}
        .fe-card {{
            background: linear-gradient(145deg, {BG_CARD}, {BG_PANEL});
            border-left: 5px solid {RED};
            border-radius: 10px;
            padding: 1.2rem 1.5rem;
            margin-bottom: 1.2rem;
            box-shadow: 0 4px 18px rgba(0,0,0,0.35);
        }}
        .fe-card h3, .fe-card h4 {{ color: {YELLOW} !important; margin-top: 0; }}

        div[data-testid="stMetric"] {{
            background: linear-gradient(145deg, {BG_CARD}, {BG_PANEL});
            border: 1px solid #2A3244;
            border-radius: 10px;
            padding: 0.8rem 1rem;
        }}
        div[data-testid="stMetricLabel"] {{ color: #A9B0BD !important; }}
        div[data-testid="stMetricValue"] {{ color: {YELLOW} !important; }}

        div[data-testid="stDownloadButton"] button {{
            background-color: {BG_CARD} !important;
            color: {CREAM} !important;
            border: 1px solid {RED} !important;
            border-radius: 8px !important;
            font-weight: 700 !important;
        }}
        div[data-testid="stDownloadButton"] button:hover {{
            background-color: {RED} !important;
            border: 1px solid {RED} !important;
        }}

        [data-testid="stDataFrame"] {{
            border: 1px solid #2A3244;
            border-radius: 8px;
        }}

        a.fe-footer-link, a.fe-footer-link:visited, a.fe-footer-link:hover,
        a.fe-footer-link span {{
            color: {CREAM} !important;
        }}
        </style>
        """,
        unsafe_allow_html=True,
    )


def page_title(title: str, subtitle: str = None):
    subtitle_html = f'<div class="fe-page-subtitle">{subtitle}</div>' if subtitle else ""
    st.markdown(
        f"""
        <div class="fe-page-title-wrap">
            <div class="fe-page-title">{title}</div>
            {subtitle_html}
        </div>
        """,
        unsafe_allow_html=True,
    )


def card(title: str, body_html: str, badge: str = None):
    """Render a styled content card."""
    badge_html = f'<span class="fe-badge">{badge}</span><br>' if badge else ""
    st.markdown(
        f'<div class="fe-card">{badge_html}<h3>{title}</h3>{body_html}</div>',
        unsafe_allow_html=True,
    )


def output_image(filename):
    """path of a figure in the repository's outputs/ folder"""
    return os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "outputs", filename)
