import streamlit as st

import data as d
from style import card, inject_css, page_title

st.set_page_config(page_title="How I checked it | The Fringe Effect", page_icon="🔍", layout="wide")
inject_css()
page_title("🔍 HOW I CHECKED IT", "Radiometric matching, the noise level, where the peak sits, and five versions of the method")
S = d.S

card("Noise level", f"""<p>Solidly built-up pixels in the inner 5 km should change little between two dry-season composites.
95% of them show an NDVI change between {S['core_band'][0]:+.3f} and {S['core_band'][1]:+.3f}. Only change outside that
band counts as loss or gain. These pixels are chosen from their 2025 label, so that they did not change is an assumption.
They also make up most of the inner 5 km ring, so its 2.5% is not an independent check.</p>""", badge="Check 1")
st.markdown("#### Matching 2015 to 2025 on the same pixels (reduced major axis)")
st.dataframe(d.NORMALISATION, width="stretch", hide_index=True)

st.markdown("#### Loss by ring under five versions of the method (% of ring)")
st.dataframe(d.VARIANTS.pivot(index="ring_km", columns="variant", values="loss_pct").reindex(d.RINGS.ring_km),
             width="stretch")
card("What the variants show", f"""<p>Without radiometric matching, or with a 7.5 km core, the ring profile barely moves.
With a stricter 1–99% band every value roughly halves, and the peak stays at 15–20 km. With the band set on cropland
pixels ({S['cropland_band'][0]:+.2f} to {S['cropland_band'][1]:+.2f}) the shares fall by about 60%, and the 10–20 km band
is still highest. That band is too wide, because some of those pixels really changed, so the true shares lie between the
two versions.</p>""", badge="Check 2")

st.markdown("#### Change among pixels of one class in 2025")
st.dataframe(d.CLASS_NOISE.rename(columns={"class_2025": "Class in 2025", "uniform_pixels": "Pixels",
             "loss_pct": "Below the band (%)", "gain_pct": "Above the band (%)", "median_dndvi": "Median NDVI change"}),
             width="stretch", hide_index=True)
card("Why the band is the weak point", """<p>Vegetation varies more between two seasons than concrete does. Among uniform
cropland and open vegetation, 7.1% falls below the band and 7.2% above it, not 2.5%. Uniform tree pixels got greener
(median +0.054), so 14.6% of them count as gain. This is the largest uncertainty in the study, larger than the sampling
intervals.</p>""", badge="Check 3")

st.markdown("#### Where the peak sits, by centre point and ring width")
st.dataframe(d.PEAKS.rename(columns={"centre": "Centre", "ring_width_km": "Ring width (km)", "peak_ring_km": "Highest ring (km)",
             "peak_loss_pct": "Loss there (%)"}), width="stretch", hide_index=True)
card("Limits", """<ul>
<li>Two dates, not a trend. Vegetation and open water follow the preceding monsoon.</li>
<li>No accuracy assessment against high-resolution imagery yet.</li>
<li>Dynamic World labels describe 2025 only.</li>
<li>The district cuts the city. Rings beyond 20 km are only partly inside it.</li>
<li>30 m pixels mix small plots and narrow roads with their surroundings.</li></ul>""", badge="Limits")
card("My first version", """<p>It compared two separate K-means classifications from Landsat 8 (2015) and Sentinel-2
(2025). Most of its headline loss came from relabelling one 2015 cluster, cluster 0 was treated as cloud although it was
a real cluster, and its resolution check resampled the 10 m map instead of testing resolution. I replaced it with this
single-sensor design.</p>""", badge="Replaced")
