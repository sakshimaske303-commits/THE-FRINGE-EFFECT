import streamlit as st

import data as d
from style import card, inject_css, page_title

st.set_page_config(page_title="How I checked it | The Fringe Effect", page_icon="🔍", layout="wide")
inject_css()
page_title("🔍 HOW I CHECKED IT", "Radiometric matching, the noise floor, and four versions of the method")
S = d.S

card("Noise floor", f"""<p>Solidly built-up pixels in the inner 5 km should not change between two dry-season composites.
95% of them show an NDVI change between {S['core_band'][0]:+.3f} and {S['core_band'][1]:+.3f}. Only change outside that
band counts as loss or gain, so 2.5% of unchanged land falls on each side by chance.</p>""", badge="Check 1")
st.markdown("#### Matching 2015 to 2025 on the same pixels (reduced major axis)")
st.dataframe(d.NORMALISATION, use_container_width=True, hide_index=True)

st.markdown("#### Loss by ring under four versions of the method (% of ring)")
st.dataframe(d.VARIANTS.pivot(index="ring_km", columns="variant", values="loss_pct").reindex(d.RINGS.ring_km),
             use_container_width=True)
card("What the variants show", """<p>Without radiometric matching, or with a 7.5 km core, the ring profile barely moves.
With a stricter 1–99% band every value roughly halves, because chance is then 1%, but the peak stays at 15–20 km.</p>""",
     badge="Check 2")
card("Limits", """<ul>
<li>The noise band comes from built-up pixels. Vegetation varies more with rainfall, so gains in the outer rings are the least certain.</li>
<li>Two dates, not a trend. Open water depends on the preceding monsoon.</li>
<li>Dynamic World labels describe 2025 only, and there is no field validation.</li>
<li>30 m pixels mix small plots and narrow roads with their surroundings.</li></ul>""", badge="Limits")
card("My first version", """<p>It compared two separate K-means classifications from Landsat 8 (2015) and Sentinel-2
(2025). Most of its headline loss came from relabelling one 2015 cluster, cluster 0 was treated as cloud although it was
a real cluster, and its resolution check resampled the 10 m map instead of testing resolution. I replaced it with this
single-sensor design.</p>""", badge="Replaced")
