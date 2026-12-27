from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

# ============================================================
# ZIPPTO NIGHT OWL — REDESIGNED EXECUTIVE INTELLIGENCE
# Uses the verified Q1–Q12 CSV outputs in analysis_results/
# ============================================================

st.set_page_config(
    page_title="ZIPPTO NIGHT OWL | Midnight Intelligence",
    page_icon="🌙",
    layout="wide",
    initial_sidebar_state="expanded",
)

RESULTS_DIR = Path(__file__).resolve().parent / "analysis_results"

# ----------------------------- DESIGN SYSTEM -----------------------------

st.markdown(
    """
    <style>
    @import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700&family=Manrope:wght@400;500;600;700;800&display=swap');

    :root {
      --bg: #080B14;
      --surface: #111827;
      --surface2: #151E30;
      --line: rgba(173,190,220,.13);
      --text: #F4F7FF;
      --muted: #9AA8C0;
      --violet: #A78BFA;
      --cyan: #43D9E8;
      --pink: #FB7185;
      --green: #4ADEAA;
    }
    html, body, [class*="css"] { font-family: 'DM Sans', sans-serif; }
    .stApp {
      background:
        radial-gradient(ellipse at 78% 2%, rgba(124,58,237,.20), transparent 30%),
        radial-gradient(ellipse at 5% 35%, rgba(34,211,238,.08), transparent 28%),
        #080B14;
      color: var(--text);
    }
    [data-testid="stHeader"] { background: rgba(8,11,20,.82); }
    [data-testid="stSidebar"] {
      background: linear-gradient(180deg,#0C1220 0%,#090E19 100%);
      border-right: 1px solid var(--line);
    }
    [data-testid="stSidebar"] * { color: #DCE5F7; }
    h1,h2,h3,h4 { font-family: 'Manrope',sans-serif !important; color: var(--text) !important; letter-spacing: -.55px; }
    p, label, .stMarkdown { color: #C5D0E4; }
    .block-container { padding-top: 2rem; padding-bottom: 3rem; max-width: 1500px; }
    .brand {
      display:flex; align-items:center; gap:11px; padding:8px 0 18px;
      font-family:'Manrope',sans-serif; font-size:22px; font-weight:800; color:#F8FAFF;
    }
    .brand-mark {
      display:flex; align-items:center; justify-content:center; width:40px; height:40px;
      border-radius:13px; background:linear-gradient(135deg,#8B5CF6,#4F46E5);
      box-shadow:0 8px 25px rgba(124,58,237,.28); font-size:21px;
    }
    .side-kicker { color:#A78BFA; text-transform:uppercase; letter-spacing:2.1px; font-size:10px; font-weight:800; }
    .side-meta { color:#8795AE; font-size:11px; line-height:1.8; }
    .hero {
      position:relative; overflow:hidden; padding:30px 34px; border-radius:24px;
      background:linear-gradient(115deg,rgba(26,34,59,.98),rgba(22,25,51,.92) 55%,rgba(58,39,105,.78));
      border:1px solid rgba(167,139,250,.23);
      box-shadow:0 22px 60px rgba(0,0,0,.22);
      margin-bottom:27px;
    }
    .hero:after {
      content:""; position:absolute; width:290px; height:290px; right:-80px; top:-145px;
      border-radius:50%; background:rgba(167,139,250,.13); filter:blur(2px);
    }
    .hero-kicker { color:#C4B5FD; font-size:10px; letter-spacing:2.6px; font-weight:800; text-transform:uppercase; }
    .hero-title { font-family:'Manrope',sans-serif; font-size:clamp(30px,4vw,46px); line-height:1.08; font-weight:800; color:#FFFFFF; margin:10px 0 9px; }
    .hero-sub { color:#B6C2D8; font-size:14px; max-width:680px; line-height:1.65; }
    .hero-chip {
      display:inline-block; margin-top:18px; padding:7px 12px; border-radius:30px;
      color:#DCD3FF; background:rgba(167,139,250,.13); border:1px solid rgba(196,181,253,.2);
      font-size:11px; font-weight:700; letter-spacing:.4px;
    }
    .section-head { display:flex; align-items:center; gap:10px; margin:25px 0 14px; }
    .section-dot { width:8px; height:8px; border-radius:50%; background:#A78BFA; box-shadow:0 0 13px #A78BFA; }
    .section-title { font-family:'Manrope',sans-serif; color:#F4F7FF; font-size:19px; font-weight:800; }
    .section-caption { color:#8795AE; font-size:12px; margin-top:-7px; margin-bottom:15px; }
    .kpi {
      position:relative; overflow:hidden; min-height:145px; padding:20px 20px 17px;
      border-radius:18px; background:linear-gradient(145deg,rgba(23,33,55,.98),rgba(15,22,39,.98));
      border:1px solid rgba(160,177,211,.15); box-shadow:0 13px 32px rgba(0,0,0,.17);
    }
    .kpi:after { content:""; position:absolute; right:-32px; top:-42px; width:110px; height:110px; border-radius:50%; background:var(--glow,rgba(167,139,250,.13)); }
    .kpi-label { color:#A8B5CC; text-transform:uppercase; letter-spacing:1.2px; font-size:10px; font-weight:800; }
    .kpi-value { color:#FFFFFF; font-family:'Manrope',sans-serif; font-size:clamp(23px,2.4vw,32px); font-weight:800; margin-top:14px; line-height:1.15; }
    .kpi-note { color:#91A0B9; font-size:11px; margin-top:8px; line-height:1.45; }
    .panel {
      padding:19px 21px; border-radius:18px; background:rgba(17,24,39,.76);
      border:1px solid var(--line); box-shadow:0 12px 28px rgba(0,0,0,.12);
    }
    .signal {
      display:flex; gap:13px; align-items:flex-start; padding:15px 17px; margin:9px 0;
      background:rgba(20,29,48,.88); border:1px solid var(--line); border-radius:14px;
    }
    .signal-icon { width:30px; height:30px; flex:0 0 30px; display:flex; align-items:center; justify-content:center; border-radius:10px; background:rgba(167,139,250,.15); color:#C4B5FD; font-weight:800; }
    .signal-title { color:#F3F6FF; font-weight:800; font-size:13px; margin-bottom:3px; }
    .signal-text { color:#AAB7CD; font-size:12px; line-height:1.55; }
    .tag {
      display:inline-block; padding:5px 9px; border-radius:20px; font-size:10px;
      font-weight:800; letter-spacing:.5px; background:rgba(167,139,250,.13); color:#D6C9FF;
      border:1px solid rgba(167,139,250,.2);
    }
    div[data-testid="stDataFrame"] { border:1px solid var(--line); border-radius:13px; overflow:hidden; }
    .stSelectbox label,.stRadio label { color:#C8D3E6 !important; }
    div[role="radiogroup"] { gap:7px; }
    div[role="radiogroup"] label { background:rgba(255,255,255,.035); padding:8px 11px; border-radius:10px; border:1px solid var(--line); }
    div[role="radiogroup"] label[data-checked="true"] { background:rgba(139,92,246,.18); border-color:rgba(167,139,250,.55); }
    .stButton>button { border-radius:10px; border:1px solid rgba(167,139,250,.35); background:rgba(139,92,246,.15); color:#E9E3FF; }
    hr { border-color:var(--line); }
    footer { visibility:hidden; }
    </style>
    """,
    unsafe_allow_html=True,
)

# ----------------------------- DATA --------------------------------------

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

def section(title, caption=None):
    st.markdown(
        f"<div class='section-head'><span class='section-dot'></span><span class='section-title'>{title}</span></div>",
        unsafe_allow_html=True,
    )
    if caption:
        st.markdown(f"<div class='section-caption'>{caption}</div>", unsafe_allow_html=True)

def kpi(label, value, note="", glow="rgba(167,139,250,.16)"):
    st.markdown(
        f"""<div class="kpi" style="--glow:{glow}">
          <div class="kpi-label">{label}</div><div class="kpi-value">{value}</div>
          <div class="kpi-note">{note}</div></div>""",
        unsafe_allow_html=True,
    )

def signal(title, body, icon="✦"):
    st.markdown(
        f"""<div class="signal"><div class="signal-icon">{icon}</div>
        <div><div class="signal-title">{title}</div><div class="signal-text">{body}</div></div></div>""",
        unsafe_allow_html=True,
    )

q1, q2, q3, q4, q5, q6, q7, q8, q9, q10, q11, q12 = [
    load_csv(f"Q{i}_result.csv") for i in range(1, 13)
]
required = {f"Q{i}_result.csv": frame for i, frame in enumerate(
    [q1,q2,q3,q4,q5,q6,q7,q8,q9,q10,q11,q12], start=1
)}
missing = [name for name, frame in required.items() if frame.empty]
if missing:
    st.error("Analysis result files are missing. Run main_analysis.py first. Missing: " + ", ".join(missing))
    st.stop()

# ----------------------------- METRICS -----------------------------------

total_delivered = int(first_value(q1, "total_delivered_orders"))
night_share = float(first_value(q3, "night_order_share_percent"))
night_cm = float(q6.loc[q6["period"] == "Night", "contribution_margin_per_order"].iloc[0])
day_cm = float(q6.loc[q6["period"] == "Day", "contribution_margin_per_order"].iloc[0])
repeat_rate = float(first_value(q8, "night_repeat_rate_percent"))
night_orders = int(q3.loc[0, "night_orders"])
total_since_launch = int(q3.loc[0, "total_orders"])
night_refund = float(q9.loc[q9["period"] == "Night", "refund_rate_percent"].iloc[0])
day_refund = float(q9.loc[q9["period"] == "Day", "refund_rate_percent"].iloc[0])

# ----------------------------- SIDEBAR -----------------------------------

with st.sidebar:
    st.markdown(
        "<div class='brand'><span class='brand-mark'>☾</span><span>ZIPPTO</span></div>"
        "<div class='side-kicker'>NIGHT OWL INTELLIGENCE</div>",
        unsafe_allow_html=True,
    )
    st.markdown("<div class='side-meta'>MIDNIGHT COMMERCE PLATFORM<br>EXECUTIVE EDITION</div>", unsafe_allow_html=True)
    st.divider()
    page = st.radio(
        "WORKSPACE",
        ["Command Center", "City Intelligence", "Day vs Night", "Experiment Lab", "Data Integrity"],
        label_visibility="visible",
    )
    st.divider()
    st.markdown("<div class='side-kicker'>REPORTING WINDOW</div>", unsafe_allow_html=True)
    st.markdown("**28 SEP — 23 NOV 2026**")
    st.caption("Night window · 00:00–03:59 IST")
    st.divider()
    st.markdown("<div class='side-meta'>DATA STATUS<br>● VERIFIED Q1–Q12 OUTPUTS<br><br>PLATFORM<br>ZIP​​PTO · NIGHT OWL</div>", unsafe_allow_html=True)

# ----------------------------- HERO --------------------------------------

hero_subtitle = {
    "Command Center": "A decision-ready view of midnight commerce performance across four Indian cities.",
    "City Intelligence": "Compare market scale with fully allocated midnight contribution economics.",
    "Day vs Night": "Understand where night operations outperform daytime—and where they do not.",
    "Experiment Lab": "Measure the observed relationship between free delivery and midnight order activity.",
    "Data Integrity": "Trace the preparation controls and audit values behind every business conclusion.",
}
st.markdown(
    f"""<div class="hero">
      <div class="hero-kicker">MIDNIGHT COMMERCE · EXECUTIVE INTELLIGENCE</div>
      <div class="hero-title">ZIPPTO <span style="color:#B9A2FF">NIGHT OWL</span></div>
      <div class="hero-sub">{hero_subtitle[page]}</div>
      <div class="hero-chip">● LIVE LOCAL ANALYTICS &nbsp; / &nbsp; 4 CITIES &nbsp; / &nbsp; 16 WEEKS OF DATA</div>
    </div>""",
    unsafe_allow_html=True,
)

# ----------------------------- COMMAND CENTER ---------------------------

if page == "Command Center":
    section("Executive snapshot", "The few numbers that define the current midnight-delivery decision.")
    cols = st.columns(4, gap="medium")
    with cols[0]: kpi("Delivered orders", f"{total_delivered:,}", "Cleaned delivered orders · full dataset", "rgba(67,217,232,.17)")
    with cols[1]: kpi("Night order share", f"{night_share:.2f}%", f"{night_orders:,} of {total_since_launch:,} orders since launch", "rgba(167,139,250,.18)")
    with cols[2]: kpi("Night contribution / order", money(night_cm), "After allocated night-store fixed costs", "rgba(251,113,133,.17)")
    with cols[3]: kpi("Night repeat rate", f"{repeat_rate:.2f}%", "Night customers with 2+ night orders", "rgba(74,222,170,.15)")

    section("Performance at a glance", "Market revenue scale and contribution economics are shown side by side.")
    left, right = st.columns([1.12, 1], gap="large")
    with left:
        city = q2.sort_values("net_gmv", ascending=True)
        fig = px.bar(city, x="net_gmv", y="city", orientation="h",
                     text=city["net_gmv"].map(lambda x: f"₹{x/1e6:.2f}M"),
                     color="net_gmv", color_continuous_scale=["#5546C8","#9678F5","#43D9E8"])
        fig.update_traces(textposition="outside", cliponaxis=False, marker_line_width=0)
        fig.update_coloraxes(showscale=False)
        fig.update_xaxes(title="Net GMV", tickprefix="₹", tickformat="~s")
        fig.update_yaxes(title="")
        fig.update_layout(title="Net GMV by city", title_font_size=15)
        st.plotly_chart(fig.update_layout(height=340, paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                                          font_color="#C5D0E4", margin=dict(l=8,r=25,t=45,b=8),
                                          xaxis_gridcolor="rgba(173,190,220,.12)", yaxis_gridcolor="rgba(0,0,0,0)"),
                        use_container_width=True)
    with right:
        cm = q6.copy()
        fig = px.bar(cm, x="period", y="contribution_margin_per_order", color="period",
                     text=cm["contribution_margin_per_order"].map(lambda x:f"₹{x:.2f}"),
                     color_discrete_map={"Day":"#43D9E8","Night":"#FB7185"})
        fig.update_traces(textposition="outside")
        fig.add_hline(y=0, line_dash="dot", line_color="#9AA8C0")
        fig.update_yaxes(title="Contribution per order (₹)", tickprefix="₹")
        fig.update_xaxes(title="")
        fig.update_layout(title="Contribution per order", title_font_size=15, height=340,
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#C5D0E4", margin=dict(l=8,r=12,t=45,b=8),
                          xaxis_gridcolor="rgba(0,0,0,0)", yaxis_gridcolor="rgba(173,190,220,.12)")
        st.plotly_chart(fig, use_container_width=True)

    section("What leadership should notice", "Evidence-led signals from the verified analysis.")
    a, b = st.columns(2, gap="medium")
    worst = q7.sort_values("contribution_margin_per_night_order").iloc[0]
    with a:
        signal("Midnight unit economics remain negative",
               f"Day delivery contributes {money(day_cm)} per order. Night delivery loses {money(abs(night_cm))} per order after allocated store costs.",
               "−")
        signal("Investigate the weakest city first",
               f"{worst['city']} records the lowest night contribution at {money(worst['contribution_margin_per_night_order'])} per night order.",
               "⌖")
    with b:
        signal("Repeat behaviour is encouraging",
               f"{repeat_rate:.2f}% of customers with at least one night order placed two or more night orders.",
               "↻")
        signal("Night operations are not uniformly weak",
               f"Night on-time delivery is {float(q5.loc[q5.period=='Night','on_time_percent'].iloc[0]):.2f}%, above the day rate. Speed alone has not solved profitability.",
               "◷")
    st.caption("Decision framing: maintain a controlled operation while testing city-level order density and cost-to-serve improvements.")

# ----------------------------- CITY INTELLIGENCE -------------------------

elif page == "City Intelligence":
    section("Four-city profitability map", "A high-GMV city is not automatically a profitable midnight market.")
    city_options = ["All cities"] + q2["city"].tolist()
    selected_city = st.selectbox("Focus city", city_options)
    city_table = q2.merge(q7, on="city", how="left")
    if selected_city != "All cities":
        city_table = city_table[city_table.city == selected_city]
    left, right = st.columns(2, gap="large")
    with left:
        data = city_table.sort_values("net_gmv", ascending=True)
        fig = px.bar(data, x="net_gmv", y="city", orientation="h", text="net_gmv",
                     color="net_gmv", color_continuous_scale=["#5546C8","#9678F5","#43D9E8"])
        fig.update_traces(texttemplate="₹%{x:,.0f}", textposition="outside", cliponaxis=False)
        fig.update_coloraxes(showscale=False)
        fig.update_xaxes(title="Net GMV (₹)", tickprefix="₹")
        fig.update_yaxes(title="")
        fig.update_layout(title="Net GMV", height=360, paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)", font_color="#C5D0E4",
                          margin=dict(l=8,r=28,t=45,b=8), xaxis_gridcolor="rgba(173,190,220,.12)")
        st.plotly_chart(fig, use_container_width=True)
    with right:
        data = city_table.sort_values("contribution_margin_per_night_order", ascending=True)
        fig = px.bar(data, x="contribution_margin_per_night_order", y="city", orientation="h",
                     text="contribution_margin_per_night_order",
                     color="contribution_margin_per_night_order",
                     color_continuous_scale=["#FB7185","#A78BFA","#4ADEAA"])
        fig.update_traces(texttemplate="₹%{x:.2f}", textposition="outside", cliponaxis=False)
        fig.update_coloraxes(showscale=False)
        fig.add_vline(x=0, line_dash="dot", line_color="#AAB7CD")
        fig.update_xaxes(title="Contribution per night order (₹)")
        fig.update_yaxes(title="")
        fig.update_layout(title="Night contribution per order", height=360,
                          paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
                          font_color="#C5D0E4", margin=dict(l=8,r=28,t=45,b=8),
                          xaxis_gridcolor="rgba(173,190,220,.12)")
        st.plotly_chart(fig, use_container_width=True)

    section("City scorecard", "Net GMV ranking is retained separately from night profitability ranking.")
    display = city_table.rename(columns={"city_rank":"GMV rank","city":"City","net_gmv":"Net GMV (₹)",
                                        "night_orders":"Night orders",
                                        "contribution_margin_per_night_order":"Night CM / order (₹)"})
    st.dataframe(display[["GMV rank","City","Net GMV (₹)","Night orders","Night CM / order (₹)"]]
                 .sort_values("GMV rank"), use_container_width=True, hide_index=True)
    st.markdown("<div class='panel'><b>Decision lens</b><br><span style='color:#AAB7CD'>Hyderabad and Gurugram warrant the first cost-to-serve and demand-density investigations. Bengaluru is closest to night break-even.</span></div>", unsafe_allow_html=True)

# ----------------------------- DAY VS NIGHT ------------------------------

elif page == "Day vs Night":
    section("Operating performance comparison", "Read speed, basket value, refunds and contribution together—not in isolation.")
    aov = q4.set_index("period")
    ontime = q5.set_index("period")
    refunds = q9.set_index("period")
    comparison = pd.DataFrame({
        "Period":["Day","Night"],
        "Orders":[int(aov.loc["Day","order_count"]),int(aov.loc["Night","order_count"])],
        "AOV (₹)":[float(aov.loc["Day","average_order_value"]),float(aov.loc["Night","average_order_value"])],
        "On-time (%)":[float(ontime.loc["Day","on_time_percent"]),float(ontime.loc["Night","on_time_percent"])],
        "Refund rate (%)":[float(refunds.loc["Day","refund_rate_percent"]),float(refunds.loc["Night","refund_rate_percent"])],
        "Contribution/order (₹)":[day_cm,night_cm],
    })
    cols = st.columns(4, gap="medium")
    with cols[0]: kpi("Day AOV", money(comparison.loc[0,"AOV (₹)"]), "Average GMV per delivered day order", "rgba(67,217,232,.15)")
    with cols[1]: kpi("Night AOV", money(comparison.loc[1,"AOV (₹)"]), "Average GMV per delivered night order", "rgba(167,139,250,.17)")
    with cols[2]: kpi("Day on-time", f"{comparison.loc[0,'On-time (%)']:.2f}%", "Delivered within promised minutes", "rgba(67,217,232,.15)")
    with cols[3]: kpi("Night on-time", f"{comparison.loc[1,'On-time (%)']:.2f}%", "Delivered within promised minutes", "rgba(74,222,170,.15)")

    st.write("")
    left, right = st.columns(2, gap="large")
    for container, metric, title, suffix, colors in [
        (left,"AOV (₹)","Average order value","₹",{"Day":"#43D9E8","Night":"#A78BFA"}),
        (right,"On-time (%)","On-time delivery","%",{"Day":"#43D9E8","Night":"#A78BFA"}),
    ]:
        with container:
            fig = px.bar(comparison, x="Period", y=metric, color="Period", text=metric,
                         color_discrete_map=colors)
            if metric == "AOV (₹)":
                fig.update_traces(texttemplate="₹%{y:,.2f}",textposition="outside")
                fig.update_yaxes(title="Average GMV per order (₹)",tickprefix="₹")
            else:
                fig.update_traces(texttemplate="%{y:.2f}%",textposition="outside")
                fig.update_yaxes(title="Orders delivered within promise",ticksuffix="%",range=[0,100])
            fig.update_xaxes(title="")
            fig.update_layout(title=title,height=330,paper_bgcolor="rgba(0,0,0,0)",
                              plot_bgcolor="rgba(0,0,0,0)",font_color="#C5D0E4",
                              margin=dict(l=8,r=12,t=45,b=8),
                              xaxis_gridcolor="rgba(0,0,0,0)",yaxis_gridcolor="rgba(173,190,220,.12)")
            st.plotly_chart(fig,use_container_width=True)

    left, right = st.columns(2, gap="large")
    with left:
        fig = px.bar(comparison,x="Period",y="Refund rate (%)",color="Period",
                     text="Refund rate (%)",color_discrete_map={"Day":"#43D9E8","Night":"#FB7185"})
        fig.update_traces(texttemplate="%{y:.2f}%",textposition="outside")
        fig.update_yaxes(title="Refunded GMV / delivered GMV",ticksuffix="%")
        fig.update_xaxes(title="")
        fig.update_layout(title="Refund rate",height=320,paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)",font_color="#C5D0E4",
                          margin=dict(l=8,r=12,t=45,b=8),yaxis_gridcolor="rgba(173,190,220,.12)")
        st.plotly_chart(fig,use_container_width=True)
    with right:
        fig = px.bar(comparison,x="Period",y="Contribution/order (₹)",color="Period",
                     text="Contribution/order (₹)",color_discrete_map={"Day":"#43D9E8","Night":"#FB7185"})
        fig.update_traces(texttemplate="₹%{y:.2f}",textposition="outside")
        fig.add_hline(y=0,line_dash="dot",line_color="#AAB7CD")
        fig.update_yaxes(title="Contribution per order (₹)",tickprefix="₹")
        fig.update_xaxes(title="")
        fig.update_layout(title="Contribution per order",height=320,paper_bgcolor="rgba(0,0,0,0)",
                          plot_bgcolor="rgba(0,0,0,0)",font_color="#C5D0E4",
                          margin=dict(l=8,r=12,t=45,b=8),yaxis_gridcolor="rgba(173,190,220,.12)")
        st.plotly_chart(fig,use_container_width=True)
    st.dataframe(comparison,use_container_width=True,hide_index=True)
    signal("Operational interpretation",
           "Night delivery is more on-time in this dataset, but has lower AOV and a higher refund rate. Better delivery speed alone does not make the night service profitable.",
           "↔")

# ----------------------------- EXPERIMENT LAB ----------------------------

elif page == "Experiment Lab":
    section("Free-delivery experiment", "Outcome shown as night orders per assigned user in the exported Q12 analysis.")
    control = q12[q12["experiment_group"]=="control"].iloc[0]
    treatment = q12[q12["experiment_group"]=="free_delivery"].iloc[0]
    lift = float(treatment["free_delivery_lift_percent"])
    cols = st.columns(3,gap="medium")
    with cols[0]: kpi("Control",f"{control['night_orders_per_user']:.4f}",f"{int(control['assigned_users']):,} assigned users","rgba(67,217,232,.15)")
    with cols[1]: kpi("Free delivery",f"{treatment['night_orders_per_user']:.4f}",f"{int(treatment['assigned_users']):,} assigned users","rgba(167,139,250,.17)")
    with cols[2]: kpi("Observed lift",f"+{lift:.2f}%","Free delivery vs control","rgba(74,222,170,.15)")
    exp=q12.copy()
    exp["Group"]=exp["experiment_group"].map({"control":"Control","free_delivery":"Free delivery"})
    fig=px.bar(exp,x="Group",y="night_orders_per_user",color="Group",text="night_orders_per_user",
               color_discrete_map={"Control":"#43D9E8","Free delivery":"#A78BFA"})
    fig.update_traces(texttemplate="%{y:.4f}",textposition="outside")
    fig.update_yaxes(title="Night orders per assigned user")
    fig.update_xaxes(title="")
    fig.update_layout(height=380,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
                      font_color="#C5D0E4",margin=dict(l=8,r=12,t=35,b=8),
                      yaxis_gridcolor="rgba(173,190,220,.12)")
    st.plotly_chart(fig,use_container_width=True)
    signal("Interpretation: positive observed association",
           "The free-delivery group recorded more night orders per assigned user. Validate random assignment and confirm order timestamps occur after assignment before presenting this as a causal effect.",
           "!")
    st.dataframe(q12.rename(columns={"experiment_group":"Experiment group","assigned_users":"Assigned users",
                                     "night_orders":"Night orders","night_orders_per_user":"Night orders / user",
                                     "free_delivery_lift_percent":"Lift (%)"}),
                 use_container_width=True,hide_index=True)

# ----------------------------- DATA INTEGRITY ----------------------------

elif page == "Data Integrity":
    section("Data preparation audit", "The following controls are reflected in the exported Q1–Q12 results.")
    dupes=int(first_value(q10,"duplicate_order_rows_removed"))
    utc_rows=int(first_value(q11,"raw_utc_timestamp_rows"))
    repeat_customers=int(first_value(q8,"repeat_night_customers"))
    night_customers=int(first_value(q8,"customers_with_night_orders"))
    cols=st.columns(4,gap="medium")
    with cols[0]: kpi("Delivered orders",f"{total_delivered:,}","Cleaned delivered dataset","rgba(67,217,232,.15)")
    with cols[1]: kpi("Duplicate rows removed",f"{dupes:,}","After excluding test orders","rgba(167,139,250,.17)")
    with cols[2]: kpi("Raw UTC timestamps",f"{utc_rows:,}","Raw timestamps ending in Z","rgba(251,113,133,.15)")
    with cols[3]: kpi("Repeat night customers",f"{repeat_customers:,}",f"Out of {night_customers:,} night customers","rgba(74,222,170,.15)")

    section("Preparation rules")
    signal("Delivered-only metrics","Operational and profitability metrics use delivered orders.","01")
    signal("Duplicate handling","Duplicate order rows are counted after excluding test orders.","02")
    signal("Timezone normalisation","Order timestamps are interpreted in IST before applying the 00:00–04:00 night window.","03")
    signal("Refund linkage","Refund rows ending in -R are linked to the original order and attributed to its day/night period.","04")
    signal("Store fixed costs","All night-enabled store-nights are included, including nights with zero night orders.","05")

    audit=pd.DataFrame([
        ["Cleaned delivered orders",total_delivered],
        ["Duplicate order rows removed",dupes],
        ["Raw UTC timestamp rows",utc_rows],
        ["Customers with night orders",night_customers],
        ["Repeat night customers",repeat_customers],
        ["Calendar nights in fixed-cost calculation",57],
        ["Night-enabled stores",16],
        ["Total fixed night-store cost (₹)",2097600],
    ],columns=["Audit control","Verified value"])
    section("Audit values")
    st.dataframe(audit,use_container_width=True,hide_index=True)

# ----------------------------- FOOTER ------------------------------------

st.divider()
st.markdown(
    "<div style='display:flex;justify-content:space-between;gap:12px;flex-wrap:wrap;color:#77869F;font-size:11px'>"
    "<span><b style='color:#B8A4FF'>ZIPPTO NIGHT OWL</b> · Midnight Commerce Intelligence</span>"
    "<span>Verified Q1–Q12 outputs · Reporting window 28 Sep–23 Nov 2026</span></div>",
    unsafe_allow_html=True,
)
