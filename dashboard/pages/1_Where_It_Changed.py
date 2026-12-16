import pandas as pd
import plotly.graph_objects as go
import streamlit as st

import data as d
from style import BG_CARD, CLASS_COLORS, CREAM, GAIN, LOSS, card, inject_css, output_image, page_title

st.set_page_config(page_title="Where it changed | The Fringe Effect", page_icon="🗺️", layout="wide")
inject_css()
page_title("🗺️ WHERE IT CHANGED", "Greenness loss and gain by distance from the city centre")
R, V, S = d.RINGS, d.VARIANTS, d.S

v = V[V.variant != "stricter band (1-99%)"].groupby("ring_km", sort=False).loss_pct.agg(["min", "max"]).reindex(R.ring_km)
fig = go.Figure([
    go.Bar(name="Greenness loss", x=R.ring_km, y=R.loss_pct, marker_color=LOSS,
           error_y=dict(type="data", symmetric=False, array=v["max"].values - R.loss_pct, arrayminus=R.loss_pct - v["min"].values)),
    go.Bar(name="Greenness gain", x=R.ring_km, y=R.gain_pct, marker_color=GAIN),
])
fig.add_hline(y=2.5, line_dash="dot", line_color=CREAM, annotation_text="expected by chance (2.5%)")
fig.update_layout(barmode="group", plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD, font=dict(color=CREAM),
                  xaxis_title="km from the centre", yaxis_title="% of ring", height=440, margin=dict(l=10, r=10, t=30, b=10))
st.plotly_chart(fig, width="stretch")
st.caption("The whiskers show the range over three method variants (with or without radiometric matching, 5 or 7.5 km core).")

st.dataframe(R.rename(columns={
    "ring_km": "Ring (km)", "area_km2": "Area (km²)", "median_dndvi": "Median NDVI change", "loss_pct": "Loss (%)",
    "loss_km2": "Loss (km²)", "gain_pct": "Gain (%)", "gain_km2": "Gain (km²)",
    "loss_built_up_2025_pct": "Loss now built-up (%)", "gain_trees_2025_pct": "Gain now trees (%)"}),
    use_container_width=True, hide_index=True)

comp = pd.DataFrame({"Greenness loss": S["loss_now_by_dynamic_world"], "Greenness gain": S["gain_now_by_dynamic_world"]})
fig2 = go.Figure([go.Bar(name=c, x=comp.columns, y=100 * comp.loc[c].values, marker_color=CLASS_COLORS[c]) for c in comp.index])
fig2.update_layout(barmode="stack", plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD, font=dict(color=CREAM),
                   yaxis_title="% of changed pixels", title="What the changed ground is in 2025 (Dynamic World)", height=420)
st.plotly_chart(fig2, width="stretch")

c1, c2 = st.columns(2)
c1.image(output_image("greenness_change_map.png"), use_container_width=True)
c2.image(output_image("ndvi_change_map.png"), use_container_width=True)
st.image(output_image("water_map.png"), caption=f"Open water: {S['water_km2_2015']} km² in Jan–Apr 2015, "
         f"{S['water_km2_2025']} km² in Jan–Apr 2025", use_container_width=True)
card("Reading the rings", f"""<p>The inner 5 km sits at the chance level, as it should. Loss climbs to
{R.loss_pct.max()}% in the {S['peak_loss_ring']} km ring, where most of the ground that lost greenness is built-up
by 2025, and falls off further out. The 15–20 km ring is highest, but its interval overlaps the 10–15 km ring, so the
peak is a 10–20 km band. Beyond 20 km gains outweigh losses. That is the least certain part of the result,
because vegetation responds to rainfall more than the built-up core used to set the noise band.</p>""", badge="Interpretation")
