import os

import streamlit as st

import data as d
from doc_viewer import render_doc_viewer
from style import BG_CARD, BG_PANEL, BLUE, CREAM, RED, YELLOW, card, inject_css, output_image

st.set_page_config(page_title="The Fringe Effect | Bengaluru 2015-2025", page_icon="🌆", layout="wide",
                   initial_sidebar_state="expanded")
inject_css()
S = d.S

st.markdown(
    f"""
    <div style="text-align:center; padding: 1.2rem 0 0.4rem 0;">
        <div class="fe-badge" style="font-size:0.85rem;">REMOTE SENSING · LANDSAT 8 · CHANGE DETECTION</div>
        <div class="fe-hero-title">THE FRINGE EFFECT</div>
        <p style="color:{YELLOW}; font-weight:700; font-size:1.15rem; margin-top:0.2rem;">
            Where Bengaluru lost and gained greenness, 2015&ndash;2025</p>
        <p style="color:#9AA5B8; font-size:0.95rem;">Sakshi D. Maske &nbsp;·&nbsp; Bangalore Urban district, {S['district_km2']:,} km²</p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown("---")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Greenness loss", f"{S['loss_km2']} km²", help="Beyond the noise band of the unchanged city core")
c2.metric("Loss 10–25 km from the centre", f"{S['loss_share_10_25km']:.0%}")
c3.metric(f"Highest ring ({S['peak_loss_ring']} km)", f"{S['peak_loss_pct']}%", help="Share of the ring that lost greenness. 2.5% is expected by chance")
c4.metric("Open water, Jan–Apr", f"{S['water_km2_2015']} → {S['water_km2_2025']} km²")

st.markdown("<br>", unsafe_allow_html=True)
card("The question", """<p>Between 2015 and 2025, where did Bengaluru's land lose its green cover, where did it gain it,
and how does that change with distance from the city centre?</p>""", badge="Question")
card("How I measured it", f"""<p>Landsat 8 surface reflectance for January–April of both years, with the same cloud
mask and median composite. I matched 2015 to 2025 on solidly built-up pixels in the inner 5 km and used NDVI change in
those same unchanged pixels as the noise floor. 95% of them lie between {S['core_band'][0]:+.2f} and {S['core_band'][1]:+.2f}.
Only change outside that band counts. Dynamic World describes what the changed ground is in 2025.</p>""", badge="Method")
now = S["loss_now_by_dynamic_world"]
card("The answer", f"""<p>The loss forms a ring. {S['loss_share_10_25km']:.0%} of all greenness loss lies 10–25 km from the
centre. It is highest in a 10–20 km band, where the {S['peak_loss_ring']} km ring lost {S['peak_loss_pct']}% of its land,
against 2.5% by chance.
{now['Built-up']:.0%} of the ground that lost greenness is built-up in 2025. The inner city barely changed, and beyond
20 km gains outweigh losses.</p>""", badge="Finding")

st.image(output_image("fringe_effect_poster.png"), use_container_width=True)

st.markdown(f"<p style='text-align:center; color:{YELLOW}; font-weight:700; font-size:1.1rem;'>Documentation</p>",
            unsafe_allow_html=True)
BASE = os.path.dirname(os.path.abspath(__file__))
docs = [x for x in [{"label": "Project Report", "filename": "FE_Project_Report.pdf"}]
        if os.path.exists(os.path.join(BASE, "static", x["filename"]))]
if docs:
    render_doc_viewer(docs=docs, colors={"navy_dark": BG_PANEL, "navy_med": BG_CARD, "magenta": RED, "teal": BLUE,
                                         "text_light": CREAM})

st.markdown(
    f"""
    <div style='border: 2px solid {RED}; border-radius: 14px; padding: 24px; margin-top: 2rem; text-align: center;'>
        <p style='font-size:1.8rem; font-weight:800; color:{YELLOW}; margin-bottom:4px;'>Sakshi D. Maske</p>
        <a href='https://github.com/sakshimaske303-commits/THE-FRINGE-EFFECT' target='_blank' class='fe-footer-link'
           style='display:inline-block; background-color:{RED}; padding:10px 24px; border-radius:8px; text-decoration:none;'>
           <span style='color:{CREAM} !important; font-weight:700;'>Code and results on GitHub</span></a>
    </div>
    """,
    unsafe_allow_html=True,
)
