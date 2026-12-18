import os

import streamlit as st

import data as d
from doc_viewer import render_doc_viewer
from style import BG_CARD, BG_PANEL, BLUE, CREAM, RED, YELLOW, card, inject_css, output_image

st.set_page_config(page_title="The Fringe Effect | Bangalore Urban 2015-2025", page_icon="🌆", layout="wide",
                   initial_sidebar_state="expanded")
inject_css()
S = d.S

st.markdown(
    f"""
    <div style="text-align:center; padding: 1.2rem 0 0.4rem 0;">
        <div class="fe-badge" style="font-size:0.85rem;">REMOTE SENSING · LANDSAT 8 · CHANGE DETECTION</div>
        <div class="fe-hero-title">THE FRINGE EFFECT</div>
        <p style="color:{YELLOW}; font-weight:700; font-size:1.15rem; margin-top:0.2rem;">
            Where Bangalore Urban district lost and gained greenness, 2015&ndash;2025</p>
        <p style="color:#9AA5B8; font-size:0.95rem;">Sakshi D. Maske &nbsp;·&nbsp; Bangalore Urban district, {S['district_km2']:,} km²</p>
    </div>
    """,
    unsafe_allow_html=True,
)
st.markdown("---")

c1, c2, c3, c4 = st.columns(4)
c1.metric("Net change in greenness", f"{S['net_change_km2']} km²", help=f"Loss {S['loss_km2']} km², gain {S['gain_km2']} km², beyond the noise band of the built-up core")
c2.metric("Loss 10–25 km from the centre", f"{S['loss_share_10_25km']:.0%}")
c3.metric(f"Highest ring ({S['peak_loss_ring']} km)", f"{S['peak_loss_pct']}%", help="Share of the ring that lost greenness, 95% interval 9.7–13.5%. 2.5% is expected by chance")
c4.metric("Open water, Jan–Apr", f"{S['water_km2_2015']} → {S['water_km2_2025']} km²")

st.markdown("<br>", unsafe_allow_html=True)
card("The question", """<p>Between January–April 2015 and January–April 2025, where did the land of Bangalore Urban district
lose greenness, where did it gain it, and how does that change with distance from the city centre? And where does the loss
fall against the municipal boundary?</p>""", badge="Question")
card("How I measured it", f"""<p>Landsat 8 surface reflectance for January–April of both years, with the same cloud
mask and median composite. I matched 2015 to 2025 on solidly built-up pixels in the inner 5 km and used NDVI change in
those same pixels as the noise level. 95% of them lie between {S['core_band'][0]:+.2f} and {S['core_band'][1]:+.2f}.
Only change outside that band counts. Dynamic World describes what the changed ground is in 2025.</p>""", badge="Method")
card("The answer", f"""<p>The loss is concentrated in a band 10–20 km from the centre. The {S['peak_loss_ring']} km ring
lost greenness on {S['peak_loss_pct']}% of its land and the 10–15 km ring on 10.2%, against 2.5% by chance. The band
sits at the same distance for three centre points and four ring widths, and it is strongest to the east and north-east.
The inner city barely changed. Beyond 20 km gains are larger than losses, but those rings are only partly inside the
district. Loss and gain nearly cancel overall (net {S['net_change_km2']} km²).</p>""", badge="Finding")
card("What it cannot say", f"""<ul>
<li>How large the loss is depends on the noise level. With a band set on cropland pixels ({S['cropland_band'][0]:+.2f} to
{S['cropland_band'][1]:+.2f}) the shares fall by about 60%. The band stays where it is.</li>
<li>{S['loss_now_by_dynamic_world']['Built-up']:.0%} of the ground that lost greenness is built-up in 2025, but
{S['built_up_share_of_district_2025']:.0%} of the whole district is too. Without a 2015 label this does not show that
the loss was building.</li>
<li>Two dry seasons, not a trend, and no accuracy assessment against high-resolution imagery yet.</li></ul>""", badge="Limits")

st.image(output_image("fringe_effect_poster.png"), width="stretch")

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
