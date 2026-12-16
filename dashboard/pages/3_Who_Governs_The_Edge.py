import plotly.graph_objects as go
import streamlit as st

import data as d
from style import BG_CARD, BLUE, CREAM, LOSS, RED, card, inject_css, output_image, page_title

st.set_page_config(page_title="Who governs the edge | The Fringe Effect", page_icon="🏛️", layout="wide")
inject_css()
page_title("🏛️ WHO GOVERNS THE EDGE", "How sure the ring is, where the municipal boundary falls, and what a no net loss rule would need to see")
S, P, CI, EDGE, SAME = d.S, d.P, d.RING_CI, d.BBMP_EDGE, d.BBMP_SAME

# ---- How sure the ring is --------------------------------------------------
st.markdown("### How sure the ring is")
fig = go.Figure(go.Bar(
    x=CI.ring_km, y=CI.loss_pct, marker_color=LOSS, name="Greenness loss",
    error_y=dict(type="data", symmetric=False, array=CI.ci_high - CI.loss_pct, arrayminus=CI.loss_pct - CI.ci_low)))
fig.add_hline(y=2.5, line_dash="dot", line_color=CREAM, annotation_text="expected by chance (2.5%)")
fig.update_layout(plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD, font=dict(color=CREAM), xaxis_title="km from the centre",
                  yaxis_title="% of ring that lost greenness", height=420, margin=dict(l=10, r=10, t=30, b=10))
st.plotly_chart(fig, width="stretch")
st.caption("The whiskers are 95% intervals from resampling 1.5 km blocks within each ring, 2,000 times.")

st.dataframe(CI.rename(columns={
    "ring_km": "Ring (km)", "loss_pct": "Loss (%)", "ci_low": "95% low, 1.5 km blocks", "ci_high": "95% high, 1.5 km blocks",
    "blocks": "Blocks, 1.5 km", "ci_low_3km": "95% low, 3 km blocks", "ci_high_3km": "95% high, 3 km blocks",
    "blocks_3km": "Blocks, 3 km"}), use_container_width=True, hide_index=True)

card("Reading the intervals", """<p>Neighbouring pixels are not independent. A new layout or a quarry covers many of them
at once, so counting 30 m pixels as separate draws makes the ring shares look far more precise than they are. So I resample
square blocks instead. The inner 5 km sits at the chance level, and the rings inside 10 km and beyond 20 km are clearly below
the 10–20 km band. The 15–20 km ring has the highest share, but its interval overlaps that of the 10–15 km ring. The data
support a peak band at 10–20 km, not a peak in one ring. With 3 km blocks the intervals widen a little and the reading does
not change.</p>""", badge="Check 3")

# ---- The municipal boundary ------------------------------------------------
st.markdown("### Loss by distance from the BBMP boundary")
c1, c2, c3 = st.columns(3)
c1.metric("BBMP share of the district", f"{P['bbmp_share_of_area']:.1%}", help="Land inside the 198-ward BBMP boundary, 2010–2023")
c2.metric("BBMP share of greenness loss", f"{P['bbmp_share_of_loss']:.1%}")
c3.metric("Loss within 4 km of the boundary", f"{P['band4_share_of_loss']:.0%}",
          help=f"This band covers {P['band4_share_of_area']:.0%} of the district")

colors = [BLUE if s == "inside" else RED for s in EDGE.side]
fig2 = go.Figure(go.Bar(x=EDGE.band_km, y=EDGE.loss_pct, marker_color=colors, name="Greenness loss"))
fig2.add_vline(x=5.5, line_dash="dot", line_color=CREAM, annotation_text="BBMP boundary")
fig2.update_layout(plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD, font=dict(color=CREAM),
                   xaxis_title="km from the BBMP boundary (negative is inside)", yaxis_title="% of land that lost greenness",
                   height=420, margin=dict(l=10, r=10, t=30, b=10))
st.plotly_chart(fig2, width="stretch")
st.caption("Blue bands are inside BBMP, red bands are outside.")

st.image(output_image("bbmp_edge.png"), use_container_width=True)

st.markdown("#### At the same distance from the centre")
st.dataframe(SAME.rename(columns={
    "centre_km": "km from the centre", "inside_km2": "Inside BBMP (km²)", "inside_loss_pct": "Loss inside (%)",
    "outside_km2": "Outside BBMP (km²)", "outside_loss_pct": "Loss outside (%)"}), use_container_width=True, hide_index=True)

card("Who governs the frontier", f"""<p>Distance from Vidhana Soudha is geography. The boundary of the municipal corporation,
the Bruhat Bengaluru Mahanagara Palike (BBMP), is governance. Inside it the corporation runs the city. Outside it the land falls
under village panchayats, smaller towns and other planning bodies.</p>
<p>Loss is highest in the 2 km just outside the boundary, {P['peak_edge_loss_pct']}% against {EDGE.loc[EDGE.band_km == '-2 to 0', 'loss_pct'].iloc[0]}% in the 2 km just inside.
BBMP covers {P['bbmp_share_of_area']:.1%} of the district's land and holds the same {P['bbmp_share_of_loss']:.1%} of its greenness
loss, so two-thirds of the loss lies outside the corporation. At the same distance from the centre there is no consistent jump
at the boundary. So the frontier straddles the municipal boundary rather than stopping at it.</p>
<p>This is a comparison, not an estimate of what municipal status does, because the boundary was drawn around places that
were already urbanising. Under the Greater Bengaluru Governance Act, 2024, in force from May 2025, the Greater Bengaluru
Authority takes over planning for the former BBMP area. A plan or a monitoring rule that stops at that line would leave out
two-thirds of the greenness loss measured here.</p>""", badge="Governance")

# ---- No net loss -----------------------------------------------------------
st.markdown("### Measuring a \"no net loss\" rule")
c1, c2 = st.columns(2)
c1.metric("Greenness loss", f"{S['loss_km2']} km²")
c2.metric("Greenness gain", f"{S['gain_km2']} km²")
card("What the measurement has to handle", f"""<p>The EU's Nature Restoration Regulation (Regulation (EU) 2024/1991)
requires member states to ensure no net loss of urban green space and urban tree canopy cover by 31 December 2030 compared
with 2024. A target like this is only as good as its measurement.</p>
<ul>
<li>Net figures hide where the change is. In this district loss ({S['loss_km2']} km²) and gain ({S['gain_km2']} km²) almost
cancel. A district-level check would pass, while the 10–20 km band lost more than a tenth of its green cover.</li>
<li>A noise floor is needed. Two composites of the same unchanged ground differ by up to about ±0.16 NDVI. Without a band set
on ground that did not change, that noise is counted as loss or gain.</li>
<li>Gains are the least certain part. Vegetation follows the season's rain, so a greener year can look like new green space.
{S['gain_now_by_dynamic_world']['Built-up']:.0%} of the gain pixels here are built-up in 2025.</li>
</ul>""", badge="Policy")
