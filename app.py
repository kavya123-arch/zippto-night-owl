import json
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# ZIPPTO NIGHT OWL — MIDNIGHT EXECUTIVE DASHBOARD
# Reads the verified Q1–Q12 CSV outputs from analysis_results/
# ============================================================

st.set_page_config(
    page_title="ZIPPTO NIGHT OWL | Midnight Intelligence",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

RESULTS_DIR = Path("analysis_results")

# ------------------------- THEME -----------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Space+Grotesk:wght@500;600;700&display=swap');

    html, body, [class*="css"] {
        font-family: 'DM Sans', sans-serif;
    }
    .stApp {
        background:
          radial-gradient(circle at 85% 0%, rgba(91, 62, 190, .16), transparent 28%),
          linear-gradient(135deg, #070B18 0%, #0B1020 55%, #10152A 100%);
        color: #F4F5FB;
    }
    [data-testid="stSidebar"] {
        background: #090E1D;
        border-right: 1px solid rgba(148, 163, 184, .13);
    }
    [data-testid="stSidebar"] * { color: #DCE2F3; }
    h1, h2, h3 {
        font-family: 'Space Grotesk', sans-serif !important;
        color: #F8FAFF !important;
        letter-spacing: -0.4px;
    }
    p, label, .stMarkdown { color: #C5CEE2; }
    .eyebrow {
        color: #A78BFA; text-transform: uppercase; letter-spacing: 2px;
        font-size: 11px; font-weight: 700; margin-bottom: 6px;
    }
    .hero-title {
        font-family: 'Space Grotesk', sans-serif;
        font-size: 38px; font-weight: 700; line-height: 1.1;
        color: #F8FAFF; margin: 0;
    }
    .hero-sub {
        color: #9AA8C4; font-size: 14px; margin-top: 9px;
    }
    .metric-card {
        background: linear-gradient(145deg, rgba(24, 33, 59, .96), rgba(13, 20, 39, .96));
        border: 1px solid rgba(148, 163, 184, .17);
        border-radius: 16px; padding: 18px 19px; min-height: 118px;
        box-shadow: 0 12px 28px rgba(0,0,0,.16);
    }
    .metric-label {
        color: #94A3B8; font-size: 11px; font-weight: 700;
        text-transform: uppercase; letter-spacing: 1.1px;
    }
    .metric-value {
        color: #F8FAFC; font-family: 'Space Grotesk', sans-serif;
        font-size: 29px; font-weight: 700; margin-top: 9px;
    }
    .metric-note { color: #8F9DB8; font-size: 11px; margin-top: 4px; }
    .panel {
        background: rgba(15, 23, 42, .78);
        border: 1px solid rgba(148, 163, 184, .14);
        border-radius: 16px; padding: 18px 20px;
    }
    .insight {
        border-left: 3px solid #8B5CF6;
        background: rgba(124, 90, 220, .10);
        border-radius: 0 12px 12px 0;
        padding: 13px 16px; color: #DCE4F8; margin: 8px 0;
    }
    .positive { color: #34D399 !important; }
    .negative { color: #FB7185 !important; }
    div[data-testid="stDataFrame"] { border: 1px solid rgba(148,163,184,.15); }
    .stSelectbox label, .stRadio label { color: #CBD5E1 !important; }
    hr { border-color: rgba(148,163,184,.15); }
    </style>
    """,
    unsafe_allow_html=True,
)

# ------------------------- DATA ------------------------------

@st.cache_data
def load_csv(filename):
    path = RESULTS_DIR / filename
    if not path.exists():
        return pd.DataFrame()
    return pd.read_csv(path)

def first_value(df, column, default=0):
    if df.empty or column not in df.columns:
        return default
    return df.iloc[0][column]

def money(value, decimals=2):
    return f"₹{value:,.{decimals}f}"

def metric_card(label, value, note=""):
    st.markdown(
        f"""
        <div class="metric-card">
            <div class="metric-label">{label}</div>
            <div class="metric-value">{value}</div>
            <div class="metric-note">{note}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )

q1 = load_csv("Q1_result.csv")
q2 = load_csv("Q2_result.csv")
q3 = load_csv("Q3_result.csv")
q4 = load_csv("Q4_result.csv")
q5 = load_csv("Q5_result.csv")
q6 = load_csv("Q6_result.csv")
q7 = load_csv("Q7_result.csv")
q8 = load_csv("Q8_result.csv")
q9 = load_csv("Q9_result.csv")
q10 = load_csv("Q10_result.csv")
q11 = load_csv("Q11_result.csv")
q12 = load_csv("Q12_result.csv")

required = {
    "Q1_result.csv": q1, "Q2_result.csv": q2, "Q3_result.csv": q3,
    "Q4_result.csv": q4, "Q5_result.csv": q5, "Q6_result.csv": q6,
    "Q7_result.csv": q7, "Q8_result.csv": q8, "Q9_result.csv": q9,
    "Q10_result.csv": q10, "Q11_result.csv": q11, "Q12_result.csv": q12,
}
missing = [name for name, frame in required.items() if frame.empty]
if missing:
    st.error(
        "Some analysis result files are missing. Run main_analysis.py first. "
        "Missing: " + ", ".join(missing)
    )
    st.stop()

# ------------------------- CHART STYLE -----------------------

PLOT_BG = "rgba(0,0,0,0)"
GRID = "rgba(148,163,184,.13)"
TEXT = "#C5CEE2"
VIOLET = "#A78BFA"
CYAN = "#22D3EE"
PINK = "#FB7185"
GREEN = "#34D399"

def style_fig(fig, height=330):
    fig.update_layout(
        height=height,
        paper_bgcolor=PLOT_BG,
        plot_bgcolor=PLOT_BG,
        font=dict(family="DM Sans", color=TEXT, size=11),
        margin=dict(l=12, r=12, t=30, b=12),
        legend=dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=TEXT),
        ),
        xaxis=dict(gridcolor=GRID, zerolinecolor=GRID, title_font_color=TEXT),
        yaxis=dict(gridcolor=GRID, zerolinecolor=GRID, title_font_color=TEXT),
    )
    return fig

# ------------------------- SIDEBAR ---------------------------

with st.sidebar:
    st.markdown("## 🌙 ZIPPTO")
    st.markdown("<div class='eyebrow'>NIGHT OWL INTELLIGENCE</div>", unsafe_allow_html=True)
    st.caption("MIDNIGHT COMMERCE PLATFORM")
    st.divider()
    page = st.radio(
        "NAVIGATION",
        [
            "Executive Command Center",
            "City Profitability",
            "Day vs Night",
            "Experiment Intelligence",
            "Data Quality",
        ],
        label_visibility="visible",
    )
    st.divider()
    st.markdown("**ANALYSIS WINDOW**")
    st.caption("28 Sep – 23 Nov 2026")
    st.caption("Night definition · 00:00–03:59 IST")
    st.divider()
    st.caption("Source: verified Q1–Q12 analysis outputs")

# ------------------------- HEADER ----------------------------

st.markdown("<div class='eyebrow'>MIDNIGHT COMMERCE INTELLIGENCE PLATFORM</div>", unsafe_allow_html=True)
st.markdown("<div class='hero-title'>ZIPPTO NIGHT OWL</div>", unsafe_allow_html=True)
st.markdown(
    "<div class='hero-sub'>Executive decision system · 4 cities · Midnight delivery performance</div>",
    unsafe_allow_html=True,
)
st.write("")

total_delivered = int(first_value(q1, "total_delivered_orders"))
night_share = float(first_value(q3, "night_order_share_percent"))
night_cm = float(q6.loc[q6["period"] == "Night", "contribution_margin_per_order"].iloc[0])
day_cm = float(q6.loc[q6["period"] == "Day", "contribution_margin_per_order"].iloc[0])
repeat_rate = float(first_value(q8, "night_repeat_rate_percent"))

# ------------------------- PAGE 1 ----------------------------

if page == "Executive Command Center":
    st.markdown("### Executive overview")
    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Delivered orders", f"{total_delivered:,}", "Across the full cleaned dataset")
    with c2:
        metric_card("Night order share", f"{night_share:.2f}%", "Of delivered orders since launch")
    with c3:
        metric_card("Night contribution / order", money(night_cm), "After allocated night-store costs")
    with c4:
        metric_card("Night repeat rate", f"{repeat_rate:.2f}%", "Customers with 2+ night orders")

    st.write("")
    left, right = st.columns([1.25, 1])
    with left:
        st.markdown("### City net GMV")
        city = q2.sort_values("net_gmv", ascending=True)
        fig = px.bar(
            city, x="net_gmv", y="city", orientation="h",
            text=city["net_gmv"].map(lambda x: f"₹{x/1e6:.2f}M"),
            color="net_gmv",
            color_continuous_scale=["#4338CA", "#A78BFA", "#22D3EE"],
        )
        fig.update_traces(textposition="outside", cliponaxis=False)
        fig.update_coloraxes(showscale=False)
        fig.update_xaxes(title="Net GMV (INR)", tickprefix="₹", tickformat="~s")
        fig.update_yaxes(title="")
        st.plotly_chart(style_fig(fig, 350), use_container_width=True)
    with right:
        st.markdown("### Day vs night contribution")
        cm = q6.copy()
        fig = px.bar(
            cm, x="period", y="contribution_margin_per_order",
            color="period", text=cm["contribution_margin_per_order"].map(lambda x: f"₹{x:.2f}"),
            color_discrete_map={"Day": CYAN, "Night": PINK},
        )
        fig.update_traces(textposition="outside")
        fig.add_hline(y=0, line_dash="dash", line_color="#94A3B8")
        fig.update_yaxes(title="Contribution per order (INR)", tickprefix="₹")
        fig.update_xaxes(title="")
        st.plotly_chart(style_fig(fig, 350), use_container_width=True)

    st.markdown("### Executive signals")
    st.markdown(
        "<div class='insight'><b>Profitability gap:</b> Day delivery contributes "
        f"{money(day_cm)} per order, while night delivery loses {money(abs(night_cm))} per order "
        "after fixed night-store costs.</div>",
        unsafe_allow_html=True,
    )
    worst = q7.iloc[0]
    st.markdown(
        "<div class='insight'><b>Priority city:</b> "
        f"{worst['city']} has the weakest night contribution at "
        f"{money(worst['contribution_margin_per_night_order'])} per night order.</div>",
        unsafe_allow_html=True,
    )
    st.markdown(
        "<div class='insight'><b>Demand signal:</b> "
        f"{repeat_rate:.2f}% of customers who placed a night order returned for at least one more.</div>",
        unsafe_allow_html=True,
    )

# ------------------------- PAGE 2 ----------------------------

elif page == "City Profitability":
    st.markdown("### City profitability intelligence")
    st.caption("Net GMV ranking and fully allocated night contribution per order.")
    left, right = st.columns(2)
    with left:
        st.markdown("#### Net GMV by city")
        city = q2.sort_values("net_gmv", ascending=False)
        fig = px.bar(
            city, x="city", y="net_gmv", text="net_gmv",
            color="net_gmv", color_continuous_scale=["#4338CA", "#A78BFA", "#22D3EE"],
        )
        fig.update_traces(texttemplate="₹%{y:,.0f}", textposition="outside")
        fig.update_coloraxes(showscale=False)
        fig.update_yaxes(title="Net GMV (INR)", tickprefix="₹")
        fig.update_xaxes(title="")
        st.plotly_chart(style_fig(fig, 370), use_container_width=True)
    with right:
        st.markdown("#### Night contribution by city")
        city_cm = q7.sort_values("contribution_margin_per_night_order", ascending=True)
        fig = px.bar(
            city_cm, x="contribution_margin_per_night_order", y="city",
            orientation="h", text="contribution_margin_per_night_order",
            color="contribution_margin_per_night_order",
            color_continuous_scale=["#FB7185", "#A78BFA", "#34D399"],
        )
        fig.update_traces(texttemplate="₹%{x:.2f}", textposition="outside")
        fig.update_coloraxes(showscale=False)
        fig.add_vline(x=0, line_dash="dash", line_color="#94A3B8")
        fig.update_xaxes(title="Contribution per night order (INR)", tickprefix="₹")
        fig.update_yaxes(title="")
        st.plotly_chart(style_fig(fig, 370), use_container_width=True)

    st.markdown("#### City scorecard")
    merged = q2.merge(q7, on="city", how="left")
    merged = merged.rename(columns={
        "net_gmv": "Net GMV (₹)",
        "city_rank": "GMV rank",
        "night_orders": "Night orders",
        "contribution_margin_per_night_order": "Night CM / order (₹)",
    })
    st.dataframe(
        merged[["GMV rank", "city", "Net GMV (₹)", "Night orders", "Night CM / order (₹)"]]
        .sort_values("GMV rank"),
        use_container_width=True,
        hide_index=True,
    )
    st.info(
        "Decision lens: Hyderabad and Gurugram are the first cities to investigate for "
        "night cost-to-serve and order-density improvements. Bengaluru is closest to night break-even."
    )

# ------------------------- PAGE 3 ----------------------------

elif page == "Day vs Night":
    st.markdown("### Day vs night operating performance")
    aov = q4.set_index("period")
    ontime = q5.set_index("period")
    refunds = q9.set_index("period")
    comparison = pd.DataFrame({
        "Period": ["Day", "Night"],
        "Orders": [int(aov.loc["Day", "order_count"]), int(aov.loc["Night", "order_count"])],
        "AOV (₹)": [float(aov.loc["Day", "average_order_value"]), float(aov.loc["Night", "average_order_value"])],
        "On-time (%)": [float(ontime.loc["Day", "on_time_percent"]), float(ontime.loc["Night", "on_time_percent"])],
        "Refund rate (%)": [float(refunds.loc["Day", "refund_rate_percent"]), float(refunds.loc["Night", "refund_rate_percent"])],
        "Contribution/order (₹)": [day_cm, night_cm],
    })
    st.dataframe(comparison, use_container_width=True, hide_index=True)

    cols = st.columns(2)
    with cols[0]:
        st.markdown("#### Average order value")
        fig = px.bar(
            comparison, x="Period", y="AOV (₹)", color="Period",
            text="AOV (₹)", color_discrete_map={"Day": CYAN, "Night": VIOLET},
        )
        fig.update_traces(texttemplate="₹%{y:,.2f}", textposition="outside")
        fig.update_yaxes(title="Average GMV per order (₹)", tickprefix="₹")
        fig.update_xaxes(title="")
        st.plotly_chart(style_fig(fig, 330), use_container_width=True)
    with cols[1]:
        st.markdown("#### On-time delivery")
        fig = px.bar(
            comparison, x="Period", y="On-time (%)", color="Period",
            text="On-time (%)", color_discrete_map={"Day": CYAN, "Night": VIOLET},
        )
        fig.update_traces(texttemplate="%{y:.2f}%", textposition="outside")
        fig.update_yaxes(title="On-time orders (%)", ticksuffix="%", range=[0, 100])
        fig.update_xaxes(title="")
        st.plotly_chart(style_fig(fig, 330), use_container_width=True)

    st.markdown("#### Refund rate")
    fig = px.bar(
        comparison, x="Period", y="Refund rate (%)", color="Period",
        text="Refund rate (%)", color_discrete_map={"Day": CYAN, "Night": PINK},
    )
    fig.update_traces(texttemplate="%{y:.2f}%", textposition="outside")
    fig.update_yaxes(title="Refunded GMV / delivered GMV", ticksuffix="%")
    fig.update_xaxes(title="")
    st.plotly_chart(style_fig(fig, 300), use_container_width=True)

    st.markdown(
        "<div class='insight'><b>Interpretation:</b> Night delivery is more on-time in this dataset, "
        "but has lower AOV and a higher refund rate. Better delivery speed alone does not make the "
        "night service profitable.</div>",
        unsafe_allow_html=True,
    )

# ------------------------- PAGE 4 ----------------------------

elif page == "Experiment Intelligence":
    st.markdown("### Free-delivery experiment intelligence")
    st.caption("Night orders per assigned user, as reported by Q12.")
    control = q12[q12["experiment_group"] == "control"].iloc[0]
    treatment = q12[q12["experiment_group"] == "free_delivery"].iloc[0]
    lift = float(treatment["free_delivery_lift_percent"])

    c1, c2, c3 = st.columns(3)
    with c1:
        metric_card("Control orders / user", f"{control['night_orders_per_user']:.4f}", f"{int(control['assigned_users']):,} assigned users")
    with c2:
        metric_card("Free-delivery orders / user", f"{treatment['night_orders_per_user']:.4f}", f"{int(treatment['assigned_users']):,} assigned users")
    with c3:
        metric_card("Observed relative lift", f"+{lift:.2f}%", "Free delivery vs control")

    exp = q12.copy()
    exp["Group"] = exp["experiment_group"].map({
        "control": "Control",
        "free_delivery": "Free delivery",
    })
    fig = px.bar(
        exp, x="Group", y="night_orders_per_user", color="Group",
        text="night_orders_per_user",
        color_discrete_map={"Control": CYAN, "Free delivery": VIOLET},
    )
    fig.update_traces(texttemplate="%{y:.4f}", textposition="outside")
    fig.update_yaxes(title="Night orders per assigned user")
    fig.update_xaxes(title="")
    st.plotly_chart(style_fig(fig, 350), use_container_width=True)

    st.markdown(
        "<div class='insight'><b>Interpretation:</b> The free-delivery group recorded more night "
        "orders per assigned user. This is an observed association in the exported analysis. "
        "Validate random assignment and confirm order timestamps occur after assignment before "
        "presenting this as a causal effect.</div>",
        unsafe_allow_html=True,
    )
    st.dataframe(
        q12.rename(columns={
            "experiment_group": "Experiment group",
            "assigned_users": "Assigned users",
            "night_orders": "Night orders",
            "night_orders_per_user": "Night orders / user",
            "free_delivery_lift_percent": "Lift (%)",
        }),
        use_container_width=True,
        hide_index=True,
    )

# ------------------------- PAGE 5 ----------------------------

elif page == "Data Quality":
    st.markdown("### Data quality & preparation controls")
    dupes = int(first_value(q10, "duplicate_order_rows_removed"))
    utc_rows = int(first_value(q11, "raw_utc_timestamp_rows"))
    repeat_customers = int(first_value(q8, "repeat_night_customers"))
    night_customers = int(first_value(q8, "customers_with_night_orders"))

    c1, c2, c3, c4 = st.columns(4)
    with c1:
        metric_card("Delivered orders", f"{total_delivered:,}", "Cleaned delivered dataset")
    with c2:
        metric_card("Duplicate rows removed", f"{dupes:,}", "After excluding test orders")
    with c3:
        metric_card("UTC timestamp rows", f"{utc_rows:,}", "Raw timestamps ending in Z")
    with c4:
        metric_card("Night repeat customers", f"{repeat_customers:,}", f"Out of {night_customers:,} night customers")

    st.markdown("#### Data-quality definitions")
    st.markdown(
        """
        - **Delivered-only business metrics:** operational and profitability metrics use delivered orders.
        - **Duplicate handling:** duplicate order rows are counted after excluding test orders.
        - **Timezone normalisation:** order timestamps are interpreted in IST before applying the 00:00–04:00 night window.
        - **Refund linkage:** refund rows ending in `-R` are linked to the original order and attributed to its day/night period.
        - **Store fixed costs:** all night-enabled store-nights are included, including nights with zero night orders.
        """
    )
    st.markdown("#### Audit values")
    audit = pd.DataFrame([
        ["Cleaned delivered orders", total_delivered],
        ["Duplicate order rows removed", dupes],
        ["Raw UTC timestamp rows", utc_rows],
        ["Customers with night orders", night_customers],
        ["Repeat night customers", repeat_customers],
        ["Calendar nights in fixed-cost calculation", 57],
        ["Night-enabled stores", 16],
        ["Total fixed night-store cost (₹)", 2097600],
    ], columns=["Control", "Value"])
    st.dataframe(audit, use_container_width=True, hide_index=True)

# ------------------------- FOOTER -----------------------------

st.divider()
st.caption(
    "ZIPPTO NIGHT OWL · Midnight Commerce Intelligence · "
    "Metrics loaded from the project's exported Q1–Q12 analysis results."
)
