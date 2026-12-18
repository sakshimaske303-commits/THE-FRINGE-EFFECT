import plotly.graph_objects as go
import streamlit as st

import data as d
from style import BG_CARD, BLUE, CREAM, LOSS, RED, card, inject_css, output_image, page_title

st.set_page_config(page_title="The municipal edge | The Fringe Effect", page_icon="🏛️", layout="wide")
inject_css()
page_title("🏛️ THE MUNICIPAL EDGE", "How sure the band is, where the loss falls against the BBMP boundary, and what a no net loss rule would need to see")
S, P, CI, EDGE, SAME = d.S, d.P, d.RING_CI, d.BBMP_EDGE, d.BBMP_SAME

# ---- How sure the ring is --------------------------------------------------
st.markdown("### How sure the band is")
fig = go.Figure(go.Bar(
    x=CI.ring_km, y=CI.loss_pct, marker_color=LOSS, name="Greenness loss",
    error_y=dict(type="data", symmetric=False, array=CI.ci_high_joint - CI.loss_pct, arrayminus=CI.loss_pct - CI.ci_low_joint)))
fig.add_hline(y=2.5, line_dash="dot", line_color=CREAM, annotation_text="expected by chance (2.5%)")
fig.update_layout(plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD, font=dict(color=CREAM), xaxis_title="km from the centre",
                  yaxis_title="% of ring that lost greenness", height=420, margin=dict(l=10, r=10, t=30, b=10))
st.plotly_chart(fig, width="stretch")
st.caption("Whiskers: 95% interval, resampling 1.5 km blocks and the noise band together, 1,000 times.")

st.dataframe(CI.rename(columns={
    "ring_km": "Ring (km)", "loss_pct": "Loss (%)", "ci_low": "95% low, 1.5 km blocks", "ci_high": "95% high, 1.5 km blocks",
    "blocks": "Blocks, 1.5 km", "ci_low_3km": "95% low, 3 km blocks", "ci_high_3km": "95% high, 3 km blocks",
    "blocks_3km": "Blocks, 3 km", "ci_low_joint": "95% low, blocks and band", "ci_high_joint": "95% high, blocks and band"}),
    width="stretch", hide_index=True)

card("Reading the intervals", """<p>Neighbouring pixels are not independent. A new layout or a quarry covers many of them
at once, so counting 30 m pixels as separate draws makes the ring shares look far more precise than they are. So I resample
square blocks instead, and in each draw I set the noise band again from resampled reference pixels. The rings inside 10 km
and from 20 to 35 km are clearly below the 10–20 km band. The 15–20 km ring has the highest share, but its interval overlaps that of the 10–15 km ring. The data
support a peak band at 10–20 km, not a peak in one ring. With 3 km blocks the intervals widen a little and the reading does
not change. These intervals do not cover the choice of what the noise band is set on, which is the larger uncertainty.</p>""", badge="Check 4")

# ---- The municipal boundary ------------------------------------------------
st.markdown("### Loss by distance from the BBMP boundary")
c1, c2, c3 = st.columns(3)
c1.metric("BBMP share of the district", f"{P['bbmp_share_of_area']:.1%}", help="Land inside the 198-ward BBMP boundary, 2010–2023")
c2.metric("BBMP share of greenness loss", f"{P['bbmp_share_of_loss']:.1%}")
c3.metric("Loss within 4 km of the boundary", f"{P['band4_share_of_loss']:.0%}",
          help=f"This band covers {P['band4_share_of_area']:.0%} of the district")

err = dict(type="data", symmetric=False, array=EDGE.ci_high - EDGE.loss_pct, arrayminus=EDGE.loss_pct - EDGE.ci_low)
colors = [BLUE if s == "inside" else RED for s in EDGE.side]
fig2 = go.Figure(go.Bar(x=EDGE.band_km, y=EDGE.loss_pct, marker_color=colors, name="Greenness loss", error_y=err))
fig2.add_vline(x=5.5, line_dash="dot", line_color=CREAM, annotation_text="BBMP boundary")
fig2.update_layout(plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD, font=dict(color=CREAM),
                   xaxis_title="km from the BBMP boundary (negative is inside)", yaxis_title="% of land that lost greenness",
                   height=420, margin=dict(l=10, r=10, t=30, b=10))
st.plotly_chart(fig2, width="stretch")
st.caption("Blue bands are inside BBMP, red bands are outside. Whiskers: 95% interval, 1.5 km blocks.")

st.image(output_image("bbmp_edge.png"), width="stretch")

st.markdown("#### At the same distance from the centre")
st.dataframe(SAME.rename(columns={
    "centre_km": "km from the centre", "inside_km2": "Inside BBMP (km²)", "inside_loss_pct": "Loss inside (%)",
    "inside_ci": "95% interval inside", "outside_km2": "Outside BBMP (km²)", "outside_loss_pct": "Loss outside (%)",
    "outside_ci": "95% interval outside"}), width="stretch", hide_index=True)

inside2 = EDGE.loc[EDGE.band_km == '-2 to 0', 'loss_pct'].iloc[0]
card("What the boundary is, and what it shows", f"""<p>The Bruhat Bengaluru Mahanagara Palike (BBMP) was the municipal
corporation. It ran civic services inside its boundary but it was not the planning authority. Under the Karnataka Town and
Country Planning Act the Bangalore Development Authority (BDA) was the Local Planning Authority, and its local planning area
of about 1,219.5 km² covered BBMP and 251 villages around it. So this line separates municipal administration, not
planning.</p>
<p>Loss is highest in the 2 km just outside the boundary, {P['peak_edge_loss_pct']}% against {inside2}% in the 2 km just
inside, but the two intervals overlap. The boundary sits inside the high-loss band rather than marking its edge.
BBMP covers {P['bbmp_share_of_area']:.1%} of the district's land and holds the same {P['bbmp_share_of_loss']:.1%} of its
greenness loss, so the loss is spread across the line in proportion to area. At the same distance from the centre there is
no consistent jump at the boundary.</p>
<p>This is a comparison, not an estimate of what municipal status does, because the boundary was drawn around places that
were already urbanising. Since 15 May 2025 the Greater Bengaluru Governance Act, 2024 has replaced the BBMP Act, and on
2 September 2025 the former BBMP area was divided into five corporations under the Greater Bengaluru Authority. The BDA's
planning area is not in this study as a map. Comparing loss inside and outside it is the next step.</p>""", badge="Governance")

# ---- No net loss -----------------------------------------------------------
st.markdown("### Measuring a \"no net loss\" rule")
c1, c2 = st.columns(2)
c1.metric("Greenness loss", f"{S['loss_km2']} km²")
c2.metric("Greenness gain", f"{S['gain_km2']} km²")
card("What the measurement has to handle", f"""<p>The EU's Nature Restoration Regulation (Regulation (EU) 2024/1991,
Article 8) requires each Member State to have no net loss in the total national area of urban green space and of urban tree
canopy cover in urban ecosystem areas by 31 December 2030 compared with 2024. Urban green space there includes trees,
shrubs, grassland, ponds and watercourses. This case study is not that measure, but it shows three things such a measure
has to handle.</p>
<ul>
<li>A net figure hides where the change is. Here loss ({S['loss_km2']} km²) and gain ({S['gain_km2']} km²) leave a net change
of {S['net_change_km2']} km², while the 10–20 km band lost greenness on {S['band_10_20_loss_pct_of_land']}% of its land, which
is {S['band_10_20_loss_pct_of_vegetated_2015']}% of the land that was vegetated there in 2015.</li>
<li>The noise level decides the size. Set on built-up pixels or on cropland, the same data give shares that differ by more
than half. A monitoring rule has to say what its noise level is set on.</li>
<li>Definitions matter. NDVI greenness includes cropland, which the Regulation does not count, and lake beds that flooded
({S['loss_to_water_km2']} km² here) count as loss although open water is urban green space under the Regulation.</li>
</ul>""", badge="Policy")
