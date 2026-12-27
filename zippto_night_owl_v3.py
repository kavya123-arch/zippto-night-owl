from pathlib import Path
import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

st.set_page_config(page_title="NIGHT OWL | ZIPPTO", page_icon="🌙", layout="wide", initial_sidebar_state="expanded")
BASE = Path(__file__).resolve().parent
DATA = BASE / "analysis_results"

@st.cache_data
def load(name):
    p = DATA / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()

q = {i: load(f"Q{i}_result.csv") for i in range(1, 13)}
missing = [f"Q{i}_result.csv" for i, d in q.items() if d.empty]
if missing:
    st.error("Missing analysis output files: " + ", ".join(missing))
    st.info("Keep the analysis_results folder beside this app.py file.")
    st.stop()

def val(i, col, default=0):
    return float(q[i].iloc[0][col]) if col in q[i] else default

def fmt(n, decimals=2):
    return f"₹{n:,.{decimals}f}"

# Distinct editorial / neon dashboard design
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=DM+Sans:wght@400;500;600;700;800&family=Space+Grotesk:wght@400;500;600;700&display=swap');
:root{--bg:#080A12;--panel:#111522;--line:rgba(255,255,255,.09);--muted:#8992A8;--white:#F6F7FB}
html,body,[class*="css"]{font-family:'DM Sans',sans-serif}
.stApp{background:radial-gradient(ellipse at 90% 0%,rgba(111,64,255,.19),transparent 28%),radial-gradient(ellipse at 0% 45%,rgba(0,220,200,.08),transparent 27%),#080A12;color:var(--white)}
[data-testid="stSidebar"]{background:#0C101B;border-right:1px solid var(--line)}
[data-testid="stSidebar"] *{color:#DDE2F0}
.block-container{max-width:1540px;padding-top:2rem;padding-bottom:3rem}
h1,h2,h3,h4{font-family:'Space Grotesk',sans-serif!important;color:#F8FAFF!important}
p,label,.stMarkdown{color:#C5CCDA}
.hero{padding:30px 34px;border-radius:22px;background:linear-gradient(110deg,#171C31 0%,#202044 58%,#35205A 100%);border:1px solid rgba(176,145,255,.27);position:relative;overflow:hidden;margin-bottom:24px}
.hero:after{content:"";position:absolute;width:360px;height:360px;border:1px solid rgba(255,255,255,.10);border-radius:50%;right:-85px;top:-210px;box-shadow:0 0 0 35px rgba(255,255,255,.025),0 0 0 75px rgba(255,255,255,.02)}
.kicker{font-size:10px;letter-spacing:3px;color:#B9A4FF;font-weight:800}
.hero h1{font-size:43px;line-height:1.04;margin:10px 0 8px}
.hero p{color:#B8C0D4;font-size:14px;margin:0}
.hero-foot{margin-top:20px;color:#D9D0FF;font-size:10px;letter-spacing:1.5px;font-weight:700}
.metric{border-radius:17px;padding:18px 19px;background:linear-gradient(145deg,#171D2D,#101522);border:1px solid rgba(255,255,255,.09);min-height:130px;position:relative;overflow:hidden}
.metric:after{content:"";position:absolute;width:90px;height:90px;right:-30px;top:-35px;border-radius:50%;background:var(--accent);filter:blur(2px);opacity:.18}
.metric small{font-size:10px;letter-spacing:1.5px;color:#A4ADC0;font-weight:800;text-transform:uppercase}
.metric strong{display:block;font-family:'Space Grotesk';font-size:30px;color:white;margin-top:13px;line-height:1.1}
.metric span{display:block;color:#8995AB;font-size:11px;margin-top:8px}
.section{display:flex;align-items:center;gap:10px;margin:26px 0 13px}
.section b{font-family:'Space Grotesk';font-size:18px;color:#F4F5FA}
.section i{height:7px;width:7px;border-radius:50%;background:#B69BFF;box-shadow:0 0 12px #A78BFA}
.note{border:1px solid rgba(167,139,250,.22);background:linear-gradient(100deg,rgba(125,90,230,.12),rgba(15,22,37,.8));padding:16px 18px;border-radius:14px;color:#D6D9E5;font-size:13px;line-height:1.6}
.mini{color:#8995AB;font-size:11px}
div[data-testid="stDataFrame"]{border:1px solid var(--line);border-radius:12px;overflow:hidden}
.stRadio>label{font-size:10px!important;letter-spacing:1.5px;font-weight:800;color:#9EA8BC!important}
div[role="radiogroup"]{gap:6px}
div[role="radiogroup"] label{background:#151B2B;border:1px solid var(--line);padding:9px 11px;border-radius:9px}
div[role="radiogroup"] label[data-checked="true"]{background:#35265F;border-color:#A78BFA}
hr{border-color:var(--line)}
</style>
""", unsafe_allow_html=True)

# Derived metrics
delivered = int(val(1, "total_delivered_orders"))
night_share = val(3, "night_order_share_percent")
night_cm = float(q[6].loc[q[6].period=="Night","contribution_margin_per_order"].iloc[0])
day_cm = float(q[6].loc[q[6].period=="Day","contribution_margin_per_order"].iloc[0])
repeat = val(8, "night_repeat_rate_percent")
night_count = int(val(3, "night_orders"))
all_since = int(val(3, "total_orders"))
night_aov = float(q[4].loc[q[4].period=="Night","average_order_value"].iloc[0])
day_aov = float(q[4].loc[q[4].period=="Day","average_order_value"].iloc[0])
night_ontime = float(q[5].loc[q[5].period=="Night","on_time_percent"].iloc[0])
day_ontime = float(q[5].loc[q[5].period=="Day","on_time_percent"].iloc[0])

with st.sidebar:
    st.markdown("<div style='font-family:Space Grotesk;font-size:25px;font-weight:800'>☾ ZIPPTO</div><div style='font-size:9px;letter-spacing:2.5px;color:#A78BFA;font-weight:800'>NIGHT OWL / INTELLIGENCE</div>",unsafe_allow_html=True)
    st.divider()
    page = st.radio("CONTROL ROOM",["01  Overview","02  City pulse","03  Day / Night","04  Experiment","05  Data audit"],label_visibility="visible")
    st.divider()
    st.markdown("<div style='font-size:10px;letter-spacing:2px;color:#A78BFA;font-weight:800'>REPORTING PERIOD</div><b>28 SEP — 23 NOV 2026</b>",unsafe_allow_html=True)
    st.caption("Night window · 00:00–03:59 IST")
    st.markdown("<div style='margin-top:35px;font-size:10px;color:#6F7B91;line-height:1.8'>DATA SOURCE<br>VERIFIED Q1–Q12 EXPORTS<br><br>MODE<br>EXECUTIVE ANALYTICS</div>",unsafe_allow_html=True)

titles = {
"01  Overview":("MIDNIGHT COMMERCE / COMMAND VIEW","The business at a glance.","A sharper view of demand, unit economics and customer behaviour."),
"02  City pulse":("GEOGRAPHIC INTELLIGENCE / FOUR MARKETS","Where does midnight work?","Compare market scale with the economics underneath it."),
"03  Day / Night":("OPERATING RHYTHM / PERFORMANCE","Two operating windows. Two different stories.","See basket value, delivery reliability, refunds and contribution together."),
"04  Experiment":("GROWTH SCIENCE / FREE DELIVERY","Does removing the fee move demand?","Observed experiment results, with causal limitations clearly identified."),
"05  Data audit":("TRUST LAYER / DATA QUALITY","Confidence starts with clean data.","The preparation controls and audit trail behind the conclusions.")
}
kicker,title,subtitle=titles[page]
st.markdown(f"""<div class="hero"><div class="kicker">{kicker}</div><h1>{title}</h1><p>{subtitle}</p><div class="hero-foot">● VERIFIED ANALYSIS &nbsp;&nbsp; / &nbsp;&nbsp; 4 CITIES &nbsp;&nbsp; / &nbsp;&nbsp; 16 WEEKS</div></div>""",unsafe_allow_html=True)

def metric(label,value,desc,color):
    st.markdown(f"""<div class="metric" style="--accent:{color}"><small>{label}</small><strong>{value}</strong><span>{desc}</span></div>""",unsafe_allow_html=True)

def heading(text):
    st.markdown(f"<div class='section'><i></i><b>{text}</b></div>",unsafe_allow_html=True)

def plot_theme(fig,height=350):
    fig.update_layout(height=height,paper_bgcolor="rgba(0,0,0,0)",plot_bgcolor="rgba(0,0,0,0)",
        font=dict(family="DM Sans",color="#C5CCDA",size=11),margin=dict(l=12,r=20,t=55,b=15),
        title_font=dict(family="Space Grotesk",size=15,color="#F5F6FB"),
        xaxis=dict(gridcolor="rgba(255,255,255,.07)",zerolinecolor="rgba(255,255,255,.13)"),
        yaxis=dict(gridcolor="rgba(255,255,255,.07)",zerolinecolor="rgba(255,255,255,.13)"),
        legend=dict(bgcolor="rgba(0,0,0,0)"))
    return fig

if page=="01  Overview":
    heading("THE MIDNIGHT SCORECARD")
    c=st.columns(4,gap="medium")
    with c[0]: metric("Delivered orders",f"{delivered:,}","Cleaned delivered dataset","#37D6D0")
    with c[1]: metric("Night share",f"{night_share:.2f}%",f"{night_count:,} night orders","#A78BFA")
    with c[2]: metric("Night contribution",fmt(night_cm),"Per order after fixed store costs","#FF668A")
    with c[3]: metric("Repeat night rate",f"{repeat:.2f}%","Customers placing 2+ night orders","#F6B94A")

    heading("MARKET PERFORMANCE / NET GMV")
    cities=q[2].sort_values("net_gmv",ascending=True)
    fig=go.Figure(go.Bar(x=cities.net_gmv,y=cities.city,orientation="h",marker=dict(color=cities.net_gmv,colorscale=[[0,"#5542A8"],[.55,"#9A73F2"],[1,"#35D8D0"]],line=dict(width=0)),text=[f"₹{x/1e6:.2f}M" for x in cities.net_gmv],textposition="outside",hovertemplate="%{y}<br>₹%{x:,.0f}<extra></extra>"))
    fig.update_layout(title="City revenue ranking",xaxis_title="Net GMV (₹)",yaxis_title="",showlegend=False)
    st.plotly_chart(plot_theme(fig,320),use_container_width=True)

    heading("UNIT ECONOMICS / DAY VS NIGHT")
    left,right=st.columns([1.1,1],gap="large")
    with left:
        vals=[day_cm,night_cm]
        fig=go.Figure(go.Waterfall(x=["Day contribution","Night contribution"],y=vals,measure=["absolute","absolute"],increasing=dict(marker_color="#37D6D0"),decreasing=dict(marker_color="#FF668A"),totals=dict(marker_color="#A78BFA"),text=[fmt(x) for x in vals],textposition="outside"))
        fig.update_layout(title="Contribution per order",yaxis_title="INR / order",showlegend=False)
        st.plotly_chart(plot_theme(fig,300),use_container_width=True)
    with right:
        fig=go.Figure(go.Indicator(mode="gauge+number",value=night_share,number={"suffix":"%","font":{"size":34,"color":"#F8FAFF"}},title={"text":"Night order share","font":{"color":"#C5CCDA","size":14}},gauge={"axis":{"range":[0,100],"tickcolor":"#8792A7"},"bar":{"color":"#A78BFA"},"bgcolor":"#171D2C","borderwidth":0,"steps":[{"range":[0,20],"color":"#24213C"},{"range":[20,50],"color":"#202943"},{"range":[50,100],"color":"#18343B"}],"threshold":{"line":{"color":"#37D6D0","width":3},"thickness":.8,"value":20}}))
        fig.update_layout(paper_bgcolor="rgba(0,0,0,0)",height=300,margin=dict(l=25,r=25,t=55,b=15),font_color="#C5CCDA")
        st.plotly_chart(fig,use_container_width=True)
    heading("EXECUTIVE SIGNALS")
    worst=q[7].sort_values("contribution_margin_per_night_order").iloc[0]
    a,b=st.columns(2)
    with a:
        st.markdown(f"<div class='note'><b style='color:#FF819A'>01 / Profitability alert</b><br>Night delivery loses <b>{fmt(abs(night_cm))}</b> per order after allocated night-store costs. Day delivery contributes {fmt(day_cm)}.</div>",unsafe_allow_html=True)
    with b:
        st.markdown(f"<div class='note'><b style='color:#B9A4FF'>02 / City to investigate</b><br>{worst.city} has the weakest night contribution at <b>{fmt(worst.contribution_margin_per_night_order)}</b> per night order.</div>",unsafe_allow_html=True)
    st.caption("Recommendation: maintain controlled operations while testing demand density and cost-to-serve improvements.")

elif page=="02  City pulse":
    heading("CITY COMPARISON / SELECT A MARKET")
    selected=st.selectbox("Market focus",["All cities"]+q[2].city.tolist())
    d=q[2].merge(q[7],on="city")
    if selected!="All cities": d=d[d.city==selected]
    left,right=st.columns(2,gap="large")
    with left:
        fig=px.treemap(d,path=["city"],values="net_gmv",color="net_gmv",color_continuous_scale=["#493B8D","#8D6AE8","#32CFC5"],hover_data={"net_gmv":":,.0f"})
        fig.update_traces(texttemplate="<b>%{label}</b><br>₹%{value:,.0f}",textfont_size=14)
        fig.update_layout(title="Net GMV / market share",coloraxis_showscale=False)
        st.plotly_chart(plot_theme(fig,390),use_container_width=True)
    with right:
        d=d.sort_values("contribution_margin_per_night_order")
        fig=go.Figure(go.Bar(x=d.contribution_margin_per_night_order,y=d.city,orientation="h",marker_color=["#FF668A" if x<0 else "#37D6D0" for x in d.contribution_margin_per_night_order],text=[fmt(x) for x in d.contribution_margin_per_night_order],textposition="outside"))
        fig.add_vline(x=0,line_dash="dot",line_color="#AAB4C6")
        fig.update_layout(title="Night contribution / order",xaxis_title="₹ per night order",yaxis_title="")
        st.plotly_chart(plot_theme(fig,390),use_container_width=True)
    heading("CITY SCORECARD")
    st.dataframe(d.rename(columns={"city":"City","city_rank":"GMV rank","net_gmv":"Net GMV (₹)","night_orders":"Night orders","contribution_margin_per_night_order":"Night CM / order (₹)"})[["GMV rank","City","Net GMV (₹)","Night orders","Night CM / order (₹)"]].sort_values("GMV rank"),use_container_width=True,hide_index=True)
    st.markdown("<div class='note'>Hyderabad and Gurugram warrant the first cost-to-serve and demand-density investigations. Bengaluru is closest to night break-even.</div>",unsafe_allow_html=True)

elif page=="03  Day / Night":
    heading("OPERATING METRICS / THE TWO SHIFTS")
    aov=q[4].set_index("period"); ot=q[5].set_index("period"); rf=q[9].set_index("period")
    cols=st.columns(4)
    with cols[0]: metric("Day AOV",fmt(day_aov),"Average GMV per order","#37D6D0")
    with cols[1]: metric("Night AOV",fmt(night_aov),"Average GMV per order","#A78BFA")
    with cols[2]: metric("Day on-time",f"{day_ontime:.2f}%","Within promised minutes","#37D6D0")
    with cols[3]: metric("Night on-time",f"{night_ontime:.2f}%","Within promised minutes","#F6B94A")
    heading("PERFORMANCE PROFILE / NORMALISED")
    metrics=["AOV index","On-time delivery","Refund rate"]
    day_ref=float(rf.loc["Day","refund_rate_percent"]); night_ref=float(rf.loc["Night","refund_rate_percent"])
    radar=go.Figure()
    radar.add_trace(go.Scatterpolar(r=[day_aov/6,day_ontime,100-day_ref*10],theta=metrics,fill="toself",name="Day",line_color="#37D6D0",fillcolor="rgba(55,214,208,.14)"))
    radar.add_trace(go.Scatterpolar(r=[night_aov/6,night_ontime,100-night_ref*10],theta=metrics,fill="toself",name="Night",line_color="#B18AFF",fillcolor="rgba(177,138,255,.16)"))
    radar.update_layout(title="Relative operating profile (AOV scaled / 6)",polar=dict(bgcolor="rgba(0,0,0,0)",radialaxis=dict(visible=True,range=[0,100],gridcolor="rgba(255,255,255,.1)"),angularaxis=dict(gridcolor="rgba(255,255,255,.1)")))
    st.plotly_chart(plot_theme(radar,420),use_container_width=True)
    heading("REFUNDS & CONTRIBUTION")
    left,right=st.columns(2)
    with left:
        fig=go.Figure(go.Bar(x=["Day","Night"],y=[day_ref,night_ref],marker_color=["#37D6D0","#FF668A"],text=[f"{day_ref:.2f}%",f"{night_ref:.2f}%"],textposition="outside"))
        fig.update_layout(title="Refund rate",yaxis_title="Refunded GMV / delivered GMV (%)")
        st.plotly_chart(plot_theme(fig,300),use_container_width=True)
    with right:
        fig=go.Figure(go.Bar(x=["Day","Night"],y=[day_cm,night_cm],marker_color=["#37D6D0","#FF668A"],text=[fmt(day_cm),fmt(night_cm)],textposition="outside"))
        fig.add_hline(y=0,line_dash="dot",line_color="#AAB4C6")
        fig.update_layout(title="Contribution per order",yaxis_title="₹ / order")
        st.plotly_chart(plot_theme(fig,300),use_container_width=True)
    st.markdown("<div class='note'>Night delivery is more on-time in this dataset, but has lower AOV and a higher refund rate. Better delivery speed alone does not make the night service profitable.</div>",unsafe_allow_html=True)

elif page=="04  Experiment":
    heading("FREE-DELIVERY TEST / OBSERVED RESULTS")
    c=q[12].loc[q[12].experiment_group=="control"].iloc[0]; t=q[12].loc[q[12].experiment_group=="free_delivery"].iloc[0]
    lift=float(t.free_delivery_lift_percent)
    cols=st.columns(3)
    with cols[0]: metric("Control",f"{c.night_orders_per_user:.4f}","Night orders per assigned user","#37D6D0")
    with cols[1]: metric("Free delivery",f"{t.night_orders_per_user:.4f}","Night orders per assigned user","#A78BFA")
    with cols[2]: metric("Observed lift",f"+{lift:.2f}%","Relative difference vs control","#F6B94A")
    heading("EXPERIMENT DISTRIBUTION")
    fig=go.Figure()
    fig.add_trace(go.Bar(x=["Control","Free delivery"],y=[c.night_orders_per_user,t.night_orders_per_user],marker_color=["#37D6D0","#A78BFA"],text=[f"{c.night_orders_per_user:.4f}",f"{t.night_orders_per_user:.4f}"],textposition="outside",width=.48))
    fig.update_layout(title="Night orders per assigned user",yaxis_title="Orders / user")
    st.plotly_chart(plot_theme(fig,360),use_container_width=True)
    st.dataframe(q[12].rename(columns={"experiment_group":"Experiment group","assigned_users":"Assigned users","night_orders":"Night orders","night_orders_per_user":"Night orders / user","free_delivery_lift_percent":"Lift (%)"}),use_container_width=True,hide_index=True)
    st.markdown("<div class='note'><b>Interpretation guardrail</b><br>The free-delivery group recorded more night orders per assigned user. Validate random assignment and confirm order timestamps occur after assignment before presenting this as a causal effect.</div>",unsafe_allow_html=True)

elif page=="05  Data audit":
    heading("DATA QUALITY / TRUSTED INPUTS")
    dup=int(val(10,"duplicate_order_rows_removed")); utc=int(val(11,"raw_utc_timestamp_rows")); reps=int(val(8,"repeat_night_customers")); cust=int(val(8,"customers_with_night_orders"))
    cols=st.columns(4)
    with cols[0]: metric("Delivered orders",f"{delivered:,}","Cleaned delivered rows","#37D6D0")
    with cols[1]: metric("Duplicates removed",f"{dup:,}","After test-order exclusion","#A78BFA")
    with cols[2]: metric("Raw UTC timestamps",f"{utc:,}","Rows ending in Z","#FF668A")
    with cols[3]: metric("Repeat night users",f"{reps:,}",f"Out of {cust:,} night customers","#F6B94A")
    heading("PREPARATION CONTROLS")
    for n,(head,body) in enumerate([
        ("Delivered-only metrics","Operational and profitability metrics use delivered orders."),
        ("Duplicate handling","Duplicate order rows are counted after excluding test orders."),
        ("Timezone normalisation","Order timestamps are interpreted in IST before applying the 00:00–04:00 night window."),
        ("Refund linkage","Refund rows ending in -R are linked to the original order and attributed to its day/night period."),
        ("Store fixed costs","All night-enabled store-nights are included, including nights with zero night orders.")
    ],1):
        st.markdown(f"<div class='note' style='margin:9px 0'><b style='color:#B69BFF'>{n:02d} / {head}</b><br>{body}</div>",unsafe_allow_html=True)
    audit=pd.DataFrame([["Cleaned delivered orders",delivered],["Duplicate order rows removed",dup],["Raw UTC timestamp rows",utc],["Customers with night orders",cust],["Repeat night customers",reps],["Calendar nights in fixed-cost calculation",57],["Night-enabled stores",16],["Total fixed night-store cost (₹)",2097600]],columns=["Audit control","Verified value"])
    heading("AUDIT REGISTER")
    st.dataframe(audit,use_container_width=True,hide_index=True)

st.divider()
st.markdown("<div style='display:flex;justify-content:space-between;color:#758198;font-size:10px;letter-spacing:1px'><span>☾ ZIPPTO NIGHT OWL</span><span>MIDNIGHT COMMERCE INTELLIGENCE · 2026</span></div>",unsafe_allow_html=True)
