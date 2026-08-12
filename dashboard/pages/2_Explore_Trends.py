import streamlit as st
import plotly.graph_objects as go
from style import inject_css, card, page_title, RED, BLUE, YELLOW, BG_CARD, CREAM, CATEGORY_COLORS
import data as d

st.set_page_config(page_title="EXPLORE TRENDS | The Fringe Effect", page_icon="📈", layout="wide")
inject_css()

page_title("📈 EXPLORE TRENDS", "Interact with the 2015 → 2025 shift, category by category")

# ============================================================
# DATASET TOGGLE
# ============================================================
mode = st.radio(
    "Dataset",
    ["Raw Comparison", "Resolution-Matched (Common Mask)"],
    horizontal=True,
    help="Raw = full boundary-clipped areas. Common Mask = both years restricted to an "
         "identical, resolution-matched analyzable area (see Findings & Robustness for why).",
)
is_raw = mode == "Raw Comparison"

categories = d.CATEGORIES
area_2015 = d.AREA_2015_KM2 if is_raw else d.COMMON_MASK_AREA_2015_KM2
area_2025 = d.AREA_2025_KM2 if is_raw else d.COMMON_MASK_AREA_2025_KM2
change_pct = d.CHANGE_PCT if is_raw else d.COMMON_MASK_CHANGE_PCT_MASKED

all_categories = d.ALL_CATEGORIES
all_area_2015 = d.ALL_AREA_2015_KM2 if is_raw else d.ALL_COMMON_MASK_AREA_2015_KM2
all_area_2025 = d.ALL_AREA_2025_KM2 if is_raw else d.ALL_COMMON_MASK_AREA_2025_KM2

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# ALL CATEGORIES AT A GLANCE — DUMBBELL / SLOPE CHART
# ============================================================
st.markdown("## All Categories at a Glance")
st.markdown(
    f"Every category's {d.YEAR_1} value (blue) connected to its {d.YEAR_2} value (red) — sorted by the "
    f"size of the shift. The longer the line, the bigger the decade's move."
)

order = sorted(range(len(categories)), key=lambda i: abs(area_2025[i] - area_2015[i]), reverse=True)
sorted_cats = [categories[i] for i in order]
sorted_2015 = [area_2015[i] for i in order]
sorted_2025 = [area_2025[i] for i in order]

fig = go.Figure()
for cat, v15, v25 in zip(sorted_cats, sorted_2015, sorted_2025):
    fig.add_trace(go.Scatter(
        x=[v15, v25], y=[cat, cat], mode="lines",
        line=dict(color="#3A4256", width=3), showlegend=False, hoverinfo="skip",
    ))
fig.add_trace(go.Scatter(
    x=sorted_2015, y=sorted_cats, mode="markers+text", name=f"{d.YEAR_1}",
    marker=dict(color=BLUE, size=16, line=dict(color=CREAM, width=1)),
    text=[f"{v:,.0f}" for v in sorted_2015], textposition="middle left",
    textfont=dict(color=BLUE, size=11),
))
fig.add_trace(go.Scatter(
    x=sorted_2025, y=sorted_cats, mode="markers+text", name=f"{d.YEAR_2}",
    marker=dict(color=RED, size=16, line=dict(color=CREAM, width=1)),
    text=[f"{v:,.0f}" for v in sorted_2025], textposition="middle right",
    textfont=dict(color=RED, size=11),
))
fig.update_layout(
    plot_bgcolor=BG_CARD,
    paper_bgcolor=BG_CARD,
    font=dict(color=CREAM, family="Inter"),
    xaxis=dict(title="Area (sq km)", gridcolor="#2A3244"),
    yaxis=dict(gridcolor="#2A3244", autorange="reversed"),
    legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=1.1),
    margin=dict(l=10, r=10, t=50, b=10),
    height=420,
)
st.plotly_chart(fig, width='stretch')

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# COMPOSITION SHIFT — DONUT CHARTS
# ============================================================
st.markdown("## Composition Shift — Where Did the Area Go?")
st.markdown(
    "Same data, read as a share of total mapped area rather than absolute sq km — this is where a "
    "big percentage change on a small base (like Water Bodies) gets put back in proportion."
)

donut_col1, donut_col2 = st.columns(2)

with donut_col1:
    fig_2015 = go.Figure(go.Pie(
        labels=all_categories, values=all_area_2015, hole=0.55,
        marker=dict(colors=[CATEGORY_COLORS[c] for c in all_categories], line=dict(color=BG_CARD, width=2)),
        textinfo="percent", textfont=dict(color=CREAM, size=11),
        sort=False,
    ))
    fig_2015.update_layout(
        title=dict(text=f"{d.YEAR_1}", font=dict(color=CREAM, size=16)),
        plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD,
        font=dict(color=CREAM, family="Inter", size=10),
        showlegend=True, legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=9)),
        margin=dict(l=10, r=10, t=50, b=10), height=420,
    )
    st.plotly_chart(fig_2015, width='stretch')

with donut_col2:
    fig_2025 = go.Figure(go.Pie(
        labels=all_categories, values=all_area_2025, hole=0.55,
        marker=dict(colors=[CATEGORY_COLORS[c] for c in all_categories], line=dict(color=BG_CARD, width=2)),
        textinfo="percent", textfont=dict(color=CREAM, size=11),
        sort=False,
    ))
    fig_2025.update_layout(
        title=dict(text=f"{d.YEAR_2}", font=dict(color=CREAM, size=16)),
        plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD,
        font=dict(color=CREAM, family="Inter", size=10),
        showlegend=True, legend=dict(bgcolor="rgba(0,0,0,0)", font=dict(size=9)),
        margin=dict(l=10, r=10, t=50, b=10), height=420,
    )
    st.plotly_chart(fig_2025, width='stretch')

st.markdown("<br>", unsafe_allow_html=True)

# ============================================================
# DEEP-DIVE — PICK A CATEGORY
# ============================================================
st.markdown("## Deep-Dive: Pick a Category")

selected = st.selectbox("Category", categories, index=0)
idx = categories.index(selected)
v15, v25 = area_2015[idx], area_2025[idx]
pct = change_pct[idx]
direction = "grew" if pct > 0 else "shrank"

m1, m2, m3 = st.columns(3)
m1.metric(f"{d.YEAR_1}", f"{v15:,.1f} sq km")
m2.metric(f"{d.YEAR_2}", f"{v25:,.1f} sq km")
m3.metric("Change", f"{pct:+.1f}%", f"{v25 - v15:+,.1f} sq km")

fig_single = go.Figure()
fig_single.add_trace(go.Scatter(
    x=[v15, v25], y=[selected, selected], mode="lines",
    line=dict(color="#3A4256", width=4), showlegend=False, hoverinfo="skip",
))
fig_single.add_trace(go.Scatter(
    x=[v15], y=[selected], mode="markers", name=f"{d.YEAR_1}",
    marker=dict(color=BLUE, size=22, line=dict(color=CREAM, width=1)),
))
fig_single.add_trace(go.Scatter(
    x=[v25], y=[selected], mode="markers", name=f"{d.YEAR_2}",
    marker=dict(color=RED, size=22, line=dict(color=CREAM, width=1)),
))
fig_single.update_layout(
    plot_bgcolor=BG_CARD, paper_bgcolor=BG_CARD,
    font=dict(color=CREAM, family="Inter"),
    xaxis=dict(title="Area (sq km)", gridcolor="#2A3244"),
    yaxis=dict(gridcolor="#2A3244", showticklabels=False),
    legend=dict(bgcolor="rgba(0,0,0,0)", orientation="h", y=1.15),
    margin=dict(l=10, r=10, t=40, b=10),
    height=180,
)
st.plotly_chart(fig_single, width='stretch')

card(
    "Reading This",
    f"""
    <p><b>{selected}</b> {direction} by <b>{abs(pct):.1f}%</b> between {d.YEAR_1} and {d.YEAR_2} under the
    {"raw boundary-clipped comparison" if is_raw else "resolution-matched common-mask comparison"} — from
    {v15:,.1f} sq km to {v25:,.1f} sq km. Switch the dataset toggle above to see whether this holds up
    under the stricter, resolution-matched test, or head to Findings &amp; Robustness for the full
    methodology behind that check.</p>
    """,
    badge="Interactive",
)
