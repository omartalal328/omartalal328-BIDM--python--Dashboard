"""ASOS BI Dashboard - Executive Overview (entry point).

Run:  streamlit run app.py
"""
import math

import plotly.express as px
import plotly.graph_objects as go
import streamlit as st
from plotly.subplots import make_subplots

import bidm_core as core
import bidm_ui as ui

ui.setup_page("Executive Overview")

orders = ui.get_orders()
scope = ui.sidebar_filters(orders)
cur = scope.cur

st.title("ASOS Online Retail - Executive Overview")
k = ui.kpi_row(scope, ["net_revenue", "orders", "aov", "return_rate", "discount_rate", "active_customers"])

# ---- automated insight engine ------------------------------------------------
cat = core.summarize(cur, "category").sort_values("net_revenue", ascending=False)
top = cat.iloc[0]
pool = cat[cat["lines"] >= 100]
if pool.empty:                      # narrow filters: fall back to whatever categories remain
    pool = cat
risky = pool.sort_values("return_rate", ascending=False, na_position="last").iloc[0]
c1, c2 = st.columns(2)
with c1:
    ui.insight(f"Top earner: {top['category']} brings {ui.money(top['net_revenue'])} net "
               f"({top['net_revenue'] / k['net_revenue']:.0%} of revenue) with a {ui.pct(top['return_rate'])} return rate.", "good")
with c2:
    kind = "bad" if risky["return_rate"] > 0.30 else "warn"
    ui.insight(f"Return hotspot: {risky['category']} loses {ui.money(risky['returned_value'])} to returns "
               f"(return rate {ui.pct(risky['return_rate'])} vs {ui.pct(k['return_rate'])} overall).", kind)
# ---- BQ1: trend & seasonality --------------------------------------------------
st.subheader("Revenue trend and seasonality")
ui.bq("BQ1")
m = core.summarize(cur, "order_month_start").sort_values("order_month_start")

# axis limits follow the filtered data (fixed limits hid the lines/bars when a filter changed the scale)
y_top = max(float(m["net_revenue"].max()) * 1.15, 1.0)
_rr = m["return_rate"].dropna()
r_top = max(0.25, math.ceil(float(_rr.max()) * 1.15 / 0.05) * 0.05) if len(_rr) else 0.25
x_fmt = "%b %Y" if m["order_month_start"].nunique() > 12 else "%b"     # two years on one axis need the year

BAR_TOP, BAR_BOTTOM = "#38BDF8", "#1D4ED8"
LINE_COLOR = "#FBA31A"
GRID = "rgba(148,163,184,0.22)"

fig = make_subplots(specs=[[{"secondary_y": True}]])

fig.add_trace(go.Bar(
    x=m["order_month_start"], y=m["net_revenue"], name="Revenue (£)",
    marker=dict(
        color=m["net_revenue"],
        colorscale=[[0, BAR_BOTTOM], [1, BAR_TOP]],
        line=dict(color="rgba(56,189,248,0.6)", width=1),
    ),
    opacity=0.95,
    hovertemplate="£%{y:,.0f}<extra></extra>",
), secondary_y=False)

# soft glow behind the line
fig.add_trace(go.Scatter(
    x=m["order_month_start"], y=m["return_rate"], showlegend=False, hoverinfo="skip",
    mode="lines", line=dict(color="rgba(251,163,26,0.25)", width=12),
), secondary_y=True)

fig.add_trace(go.Scatter(
    x=m["order_month_start"], y=m["return_rate"], name="Return rate",
    mode="lines+markers",
    line=dict(color=LINE_COLOR, width=3, shape="spline"),
    marker=dict(size=10, color=LINE_COLOR, line=dict(color="#FFFFFF", width=1.5)),
    hovertemplate="%{y:.1%}<extra></extra>",
), secondary_y=True)

fig.update_layout(
    title=dict(
        text="Monthly net revenue and return rate",
        x=0.48, xanchor="right", y=0.98, yanchor="top", yref="container",
        font=dict(size=24, color="#FBA31A", family="Inter, sans-serif"),
    ),
    legend=dict(orientation="h", x=0.51, xanchor="left", y=0.98, yanchor="top", yref="container",
                bgcolor="rgba(0,0,0,0)", font=dict(size=24, color="#E2E8F0", family="Inter, sans-serif")),
    hovermode="x unified",
    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    bargap=0.35,
    showlegend=True,
    margin=dict(l=10, r=10, t=130, b=40),
)

fig.update_xaxes(tickformat=x_fmt, showgrid=True, gridcolor=GRID, griddash="dash",
                 tickfont=dict(color="#E2E8F0", size=17), linecolor=GRID)
fig.update_yaxes(title_text="Net revenue (£)", secondary_y=False, tickprefix="£",
                 tickformat="~s", range=[0, y_top], gridcolor=GRID, griddash="dash", zeroline=False,
                 title_font=dict(color="#38BDF8"), tickfont=dict(color="#38BDF8", size=15))
fig.update_yaxes(title_text="Return rate", secondary_y=True, tickformat=".0%",
                 range=[0, r_top], dtick=0.05 if r_top <= 0.5 else 0.1,
                 showgrid=False, zeroline=False,
                 title_font=dict(color=LINE_COLOR), tickfont=dict(color=LINE_COLOR, size=15))

st.plotly_chart(fig, use_container_width=True, key="home_trend")

if len(m) >= 2:
    best = m.loc[m["net_revenue"].idxmax()]
    ui.insight(f"Peak month in this view: {best['order_month_start']:%B %Y} with {ui.money(best['net_revenue'])} net revenue.")

# ---- BQ2/BQ3 snapshot ------------------------------------------------------------
st.subheader("Category snapshot: scale vs. return risk")
ui.bq("BQ2", "BQ3")
cat_plot = cat.sort_values("net_revenue")

WHITE = "#FFFFFF"
ORANGE = "#FBA31A"
CAT_SCALE = [[0, "#2563EB"], [0.35, "#1CC6E0"], [0.7, "#2DD4BF"], [1, "#FB923C"]]   # blue (low return) -> teal -> orange (high return)

fig = px.bar(cat_plot, x="net_revenue", y="category", orientation="h", color="return_rate",
             color_continuous_scale=CAT_SCALE, text_auto=".3s",
             labels={"net_revenue": "Net revenue (£)", "category": "", "return_rate": "Return rate"},
             title="Net revenue by category, coloured by return rate")

fig.update_traces(textfont=dict(color=WHITE, size=17), marker_line_width=0)
fig.update_coloraxes(colorbar_tickformat=".0%", colorbar_tickfont=dict(color=WHITE, size=14),
                     colorbar_title_font=dict(color=WHITE, size=15))
fig.update_layout(
    title=dict(font=dict(color=ORANGE, size=20), x=0, xanchor="left"),
    plot_bgcolor="rgba(0,0,0,0)", paper_bgcolor="rgba(0,0,0,0)",
    font=dict(color=WHITE),
    margin=dict(l=10, r=10, t=60, b=10),
)
fig.update_yaxes(tickfont=dict(color=WHITE, size=17), showgrid=False)
fig.update_xaxes(tickfont=dict(color=WHITE, size=16), title_font=dict(color=WHITE, size=16),
                 gridcolor="rgba(148,163,184,0.18)", zeroline=False)

st.plotly_chart(fig, use_container_width=True, key="home_cat")
# ---- navigation ------------------------------------------------------------------
st.subheader("Where to go next")
n1, n2 = st.columns(2)
with n1:
    st.page_link("pages/1_Merchandising_and_Returns.py", label="Sophie Bennett - Merchandising & Returns", icon="🧥")
    st.caption("BQ1-BQ5: seasonality, category/product performance, returns, discounts, bundles.")
    st.page_link("pages/3_Association_Rules.py", label="Association Rules (Apriori)", icon="🔗")
    st.page_link("pages/5_Return_Prediction.py", label="Return Prediction", icon="🎯")
with n2:
    st.page_link("pages/2_Customer_and_Market.py", label="Marcus Hale - Customer & Market", icon="🌍")
    st.caption("BQ6-BQ9: countries, devices, payments, segments, repeat purchase.")
    st.page_link("pages/4_RFM_Segmentation.py", label="RFM Segmentation (K-Means)", icon="👥")

# ---- export + data health ----------------------------------------------------------
st.divider()
cols = ["order_id", "order_date", "customer_id", "customer_country", "category", "sub_category",
        "product_name", "quantity", "discount_pct", "payment_method", "device", "order_status", "net_amount"]
ui.download_csv(cur[cols], "Download filtered order lines (CSV)", "asos_filtered_order_lines.csv", "dl_home")

with st.expander("Data health checks (reconciliation between orders, segments, predictions and rules)"):
    health = core.data_health(orders, ui.get_rules(), ui.get_segments(), ui.get_predictions())
    health["status"] = health["passed"].map({True: "PASS", False: "FAIL"})
    ui.table(health[["check", "status", "detail"]])
    if not health["passed"].all():
        st.error("At least one reconciliation check failed. Do not publish numbers until it is explained.")
