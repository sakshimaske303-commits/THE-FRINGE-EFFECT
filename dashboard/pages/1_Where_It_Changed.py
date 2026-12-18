import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import data as d
from style import BG_CARD, CLASS_COLORS, CREAM, GAIN, LOSS, card, inject_css, output_image, page_title

st.set_page_config(page_title="Where it changed | The Fringe Effect", page_icon="🗺️", layout="wide")
inject_css()
page_title("🗺️ WHERE IT CHANGED", "Greenness loss and gain by distance from the city centre")
R, V, S, CI = d.RINGS, d.VARIANTS, d.S, d.RING_CI

ci = CI.set_index("ring_km").reindex(R.ring_km)
fig = go.Figure([
    go.Bar(name="Greenness loss", x=R.ring_km, y=R.loss_pct, marker_color=LOSS,
           error_y=dict(type="data", symmetric=False, array=ci["ci_high_joint"].values - R.loss_pct,
                        arrayminus=R.loss_pct - ci["ci_low_joint"].values)),
    go.Bar(name="Greenness gain", x=R.ring_km, y=R.gain_pct, marker_color=GAIN),
])
for i, (k, cov) in enumerate(zip(R.ring_km, R.full_ring_covered_pct)):
    if cov < 95:
        fig.add_vrect(x0=i - 0.5, x1=i + 0.5, fillcolor="grey", opacity=0.18, line_width=0,
                      annotation_text=f"{cov:.0f}% in district", annotation_position="top")
fig.add_hline(y=2.5, line_dash="dot", line_color=CREAM, annotation_text="expected by chance (2.5%)")
fig.update_layout(barmode="group", plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD, font=dict(color=CREAM),
                  xaxis_title="km from the centre", yaxis_title="% of ring", height=440, margin=dict(l=10, r=10, t=30, b=10))
st.plotly_chart(fig, width="stretch")
st.caption("Whiskers: 95% interval, resampling 1.5 km blocks and the noise band together, 1,000 times. "
           "Grey: the district covers only part of the ring.")

st.dataframe(R.rename(columns={
    "ring_km": "Ring (km)", "area_km2": "Area (km²)", "median_dndvi": "Median NDVI change", "loss_pct": "Loss (%)",
    "loss_km2": "Loss (km²)", "gain_pct": "Gain (%)", "gain_km2": "Gain (km²)",
    "loss_built_up_2025_pct": "Loss now built-up (%)", "gain_trees_2025_pct": "Gain now trees (%)",
    "land_built_up_2025_pct": "All land now built-up (%)", "full_ring_covered_pct": "Full ring in district (%)",
    "loss_pct_of_vegetated_2015": "Loss, % of land vegetated in 2015", "loss_to_water_km2": "Loss now water (km²)"}),
    width="stretch", hide_index=True)

comp = pd.DataFrame({"Greenness loss": S["loss_now_by_dynamic_world"], "Greenness gain": S["gain_now_by_dynamic_world"]})
fig2 = go.Figure([go.Bar(name=c, x=comp.columns, y=100 * comp.loc[c].values, marker_color=CLASS_COLORS[c]) for c in comp.index])
fig2.update_layout(barmode="stack", plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD, font=dict(color=CREAM),
                   yaxis_title="% of changed pixels", title="What the changed ground is in 2025 (Dynamic World)", height=420)
st.plotly_chart(fig2, width="stretch")

c1, c2 = st.columns(2)
c1.image(output_image("greenness_change_map.png"), width="stretch")
c2.image(output_image("ndvi_change_map.png"), width="stretch")
st.image(output_image("water_map.png"), caption=f"Open water: {S['water_km2_2015']} km² in Jan–Apr 2015, "
         f"{S['water_km2_2025']} km² in Jan–Apr 2025", width="stretch")
st.markdown("#### Loss by direction (% of land in each ring and sector)")
st.dataframe(d.SECTORS.rename(columns={"ring_km": "Ring (km)"}), width="stretch", hide_index=True)
st.caption("Blank: under 5 km² of the district in that cell.")

card("Reading the rings", f"""<p>Loss climbs from the chance level in the inner 5 km to a band at 10–20 km, then falls off.
The 15–20 km ring is highest, but its interval overlaps the 10–15 km ring, so the data support a band, not a peak in one ring.
The band is not even. At 15–20 km it is 24.2% to the east and 5.9% to the south.</p>
<p>The 2025 land cover of the changed ground has to be read against the land around it. In the 10–15 km ring 80% of the
loss is built-up in 2025, but so is 84% of all land in that ring. {S['loss_to_water_km2']} km² of the loss is open water
in 2025, mostly lake beds that held vegetation in the 2015 dry season.</p>
<p>Beyond 20 km gains are larger than losses. Those rings are only partly inside the district, and vegetation there
follows the season's rain more than the built-up core used to set the noise band does.</p>""", badge="Interpretation")
