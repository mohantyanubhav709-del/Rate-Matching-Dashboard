import streamlit as st
import pandas as pd
import plotly.graph_objects as go
import plotly.express as px
from collections import Counter
import os

# ── Page Config ──────────────────────────────────────────────────────────────
st.set_page_config(
    page_title="Rate Matching Dashboard",
    page_icon="🏨",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Custom CSS ────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Inter', sans-serif;
}

/* Background */
.stApp {
    background: linear-gradient(135deg, #0f0c29 0%, #302b63 50%, #24243e 100%);
    min-height: 100vh;
}

/* Sidebar */
section[data-testid="stSidebar"] {
    background: rgba(255,255,255,0.04) !important;
    border-right: 1px solid rgba(255,255,255,0.08) !important;
    backdrop-filter: blur(20px);
}
section[data-testid="stSidebar"] * {
    color: #e0e0f0 !important;
}

/* Metric Cards */
div[data-testid="metric-container"] {
    background: rgba(255,255,255,0.06) !important;
    border: 1px solid rgba(255,255,255,0.1) !important;
    border-radius: 16px !important;
    padding: 20px !important;
    backdrop-filter: blur(12px);
    transition: all 0.3s ease;
}
div[data-testid="metric-container"]:hover {
    background: rgba(255,255,255,0.1) !important;
    border-color: rgba(120,80,255,0.5) !important;
    transform: translateY(-2px);
    box-shadow: 0 8px 32px rgba(120,80,255,0.2);
}
div[data-testid="metric-container"] label {
    color: #a0a0c0 !important;
    font-size: 0.78rem !important;
    font-weight: 600 !important;
    text-transform: uppercase !important;
    letter-spacing: 0.08em !important;
}
div[data-testid="metric-container"] [data-testid="stMetricValue"] {
    color: #ffffff !important;
    font-size: 1.8rem !important;
    font-weight: 700 !important;
}
div[data-testid="metric-container"] [data-testid="stMetricDelta"] {
    color: #7fffb2 !important;
}

/* Section headers */
.section-title {
    color: #c0b4ff;
    font-size: 1.1rem;
    font-weight: 700;
    letter-spacing: 0.06em;
    text-transform: uppercase;
    margin-bottom: 12px;
    padding-bottom: 8px;
    border-bottom: 1px solid rgba(192,180,255,0.2);
}

/* Dataframe */
.stDataFrame {
    border-radius: 12px !important;
    overflow: hidden;
}

/* Title bar */
.main-title {
    font-size: 2.2rem;
    font-weight: 800;
    background: linear-gradient(90deg, #a78bfa, #60a5fa, #34d399);
    -webkit-background-clip: text;
    -webkit-text-fill-color: transparent;
    background-clip: text;
    margin-bottom: 4px;
}
.sub-title {
    color: #8080a0;
    font-size: 0.95rem;
    margin-bottom: 24px;
}

/* Divider */
hr {
    border: none;
    border-top: 1px solid rgba(255,255,255,0.08) !important;
    margin: 24px 0 !important;
}

/* Multiselect tags */
span[data-baseweb="tag"] {
    background: rgba(120,80,255,0.3) !important;
    border: 1px solid rgba(120,80,255,0.5) !important;
}

/* Scrollbar */
::-webkit-scrollbar { width: 6px; height: 6px; }
::-webkit-scrollbar-track { background: rgba(255,255,255,0.03); }
::-webkit-scrollbar-thumb { background: rgba(120,80,255,0.4); border-radius: 3px; }
</style>
""", unsafe_allow_html=True)

# ── Load Data ─────────────────────────────────────────────────────────────────
# Use relative path so it works on any machine / Streamlit Cloud
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
FILE_PATH = os.path.join(BASE_DIR, "data.xlsx")

@st.cache_data
def load_data():
    df = pd.read_excel(FILE_PATH, sheet_name="DOD Data")
    df.columns = df.columns.str.strip()
    df["Date"] = pd.to_datetime(df["Date"])
    return df

df_raw = load_data()

OTA_COLS = ["MMT", "Yatra", "Ixigo", "Goibibo", "Agoda", "Booking . com", "EaseMyTrip", "Cleartrip"]
OTA_LABELS = {
    "MMT": "MakeMyTrip",
    "Yatra": "Yatra",
    "Ixigo": "Ixigo",
    "Goibibo": "Goibibo",
    "Agoda": "Agoda",
    "Booking . com": "Booking.com",
    "EaseMyTrip": "EaseMyTrip",
    "Cleartrip": "Cleartrip",
}

# ── SIDEBAR ───────────────────────────────────────────────────────────────────
with st.sidebar:
    st.markdown("## 🎛️ Filters")
    st.markdown("---")

    # OTA Filter
    st.markdown("**Filter by OTA Platform**")
    all_otas = list(OTA_LABELS.values())
    selected_otas_labels = st.multiselect(
        "Select OTAs to include:",
        options=all_otas,
        default=all_otas,
        help="Choose which OTA platforms to analyze"
    )
    label_to_col = {v: k for k, v in OTA_LABELS.items()}
    selected_ota_cols = [label_to_col[l] for l in selected_otas_labels]

    st.markdown("---")

    # Date Filter
    st.markdown("**Filter by Date Range**")
    min_date = df_raw["Date"].min().date()
    max_date = df_raw["Date"].max().date()
    date_range = st.date_input(
        "Select date range:",
        value=(min_date, max_date),
        min_value=min_date,
        max_value=max_date,
    )

    st.markdown("---")

    # Hotel Filter
    st.markdown("**Filter by Hotel**")
    all_hotels = sorted(df_raw["Hotel Name"].dropna().unique().tolist())
    selected_hotels = st.multiselect(
        "Select Hotels:",
        options=["All Hotels"] + all_hotels,
        default=["All Hotels"],
        help="Filter by specific hotels"
    )

    st.markdown("---")
    st.markdown(
        "<div style='color:#6060a0;font-size:0.75rem;'>📁 Rate Matching Tracker<br>🗓️ June 9 – June 22, 2026</div>",
        unsafe_allow_html=True
    )

# ── Apply Filters ─────────────────────────────────────────────────────────────
df = df_raw.copy()

if len(date_range) == 2:
    start_d, end_d = date_range
    df = df[(df["Date"].dt.date >= start_d) & (df["Date"].dt.date <= end_d)]

if "All Hotels" not in selected_hotels and selected_hotels:
    df = df[df["Hotel Name"].isin(selected_hotels)]

if not selected_ota_cols:
    st.warning("⚠️ Please select at least one OTA from the sidebar.")
    st.stop()

# ── HEADER ────────────────────────────────────────────────────────────────────
st.markdown('<div class="main-title">🏨 Rate Matching Dashboard</div>', unsafe_allow_html=True)
st.markdown(
    f'<div class="sub-title">Competitive OTA Analysis &nbsp;|&nbsp; {len(df):,} bookings &nbsp;|&nbsp; {df["Hotel Name"].nunique()} hotels</div>',
    unsafe_allow_html=True
)

# ── KPI METRICS ───────────────────────────────────────────────────────────────
total_cost = df["Total Cost"].sum()
total_delta = df["Delta"].dropna()
total_delta_num = pd.to_numeric(total_delta, errors="coerce").sum()

delta_numeric = pd.to_numeric(df["Delta"], errors="coerce")
parity_count = (delta_numeric == 0).sum()
total_with_delta = delta_numeric.notna().sum()
parity_rate = (parity_count / total_with_delta * 100) if total_with_delta > 0 else 0

avg_delta = delta_numeric.mean()
max_delta = delta_numeric.max()

col1, col2, col3, col4, col5 = st.columns(5)
with col1:
    st.metric("💰 Total MMT Spend", f"₹{total_cost:,.0f}")
with col2:
    st.metric("📉 Sum of Delta", f"₹{total_delta_num:,.2f}")
with col3:
    st.metric("✅ MMT Parity Rate", f"{parity_rate:.1f}%", delta=f"{parity_count} bookings matched")
with col4:
    st.metric("📊 Avg Delta / Booking", f"₹{avg_delta:,.2f}")
with col5:
    st.metric("⚠️ Max Delta", f"₹{max_delta:,.2f}")

st.markdown("---")

# ── Helper ────────────────────────────────────────────────────────────────────
def extract_ota_name(series):
    return series.dropna().apply(lambda x: str(x).split(" - ")[0].strip())

# ── ROW 1: Best Fare & Worst Fare Charts ──────────────────────────────────────
col_a, col_b = st.columns(2)

with col_a:
    st.markdown('<div class="section-title">🥇 Best Fare Source (Most Competitive OTA)</div>', unsafe_allow_html=True)
    bf_series = extract_ota_name(df["Best Fare From"])
    bf_series = bf_series.replace("Booking . com", "Booking.com")
    selected_display = [OTA_LABELS[c] for c in selected_ota_cols]
    bf_filtered = bf_series[bf_series.isin(selected_display)]
    bf_counts = bf_filtered.value_counts().reset_index()
    bf_counts.columns = ["OTA", "Count"]

    if not bf_counts.empty:
        colors_best = ["#7c3aed", "#4f46e5", "#0891b2", "#0d9488", "#059669", "#d97706", "#dc2626", "#9333ea"]
        fig_bf = go.Figure(go.Bar(
            x=bf_counts["OTA"], y=bf_counts["Count"],
            marker=dict(color=colors_best[:len(bf_counts)], line=dict(color="rgba(255,255,255,0.1)", width=1)),
            text=bf_counts["Count"], textposition="outside",
            textfont=dict(color="white", size=13, family="Inter"),
            hovertemplate="<b>%{x}</b><br>Count: %{y}<extra></extra>",
        ))
        fig_bf.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white", family="Inter"), margin=dict(l=10, r=10, t=10, b=40), height=320,
            xaxis=dict(tickfont=dict(color="#c0b4ff", size=12), gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(tickfont=dict(color="#a0a0c0", size=11), gridcolor="rgba(255,255,255,0.06)"),
            bargap=0.35,
        )
        st.plotly_chart(fig_bf, use_container_width=True)
    else:
        st.info("No data for selected OTAs.")

with col_b:
    st.markdown('<div class="section-title">🔴 Worst Fare Source (Most Expensive OTA)</div>', unsafe_allow_html=True)
    wf_series = extract_ota_name(df["Worst Fare From"])
    wf_series = wf_series.replace("Booking . com", "Booking.com")
    wf_filtered = wf_series[wf_series.isin(selected_display)]
    wf_counts = wf_filtered.value_counts().reset_index()
    wf_counts.columns = ["OTA", "Count"]

    if not wf_counts.empty:
        colors_worst = ["#ef4444", "#f97316", "#eab308", "#84cc16", "#22d3ee", "#a78bfa", "#f472b6", "#fb7185"]
        fig_wf = go.Figure(go.Bar(
            x=wf_counts["OTA"], y=wf_counts["Count"],
            marker=dict(color=colors_worst[:len(wf_counts)], line=dict(color="rgba(255,255,255,0.1)", width=1)),
            text=wf_counts["Count"], textposition="outside",
            textfont=dict(color="white", size=13, family="Inter"),
            hovertemplate="<b>%{x}</b><br>Count: %{y}<extra></extra>",
        ))
        fig_wf.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white", family="Inter"), margin=dict(l=10, r=10, t=10, b=40), height=320,
            xaxis=dict(tickfont=dict(color="#fca5a5", size=12), gridcolor="rgba(255,255,255,0.05)"),
            yaxis=dict(tickfont=dict(color="#a0a0c0", size=11), gridcolor="rgba(255,255,255,0.06)"),
            bargap=0.35,
        )
        st.plotly_chart(fig_wf, use_container_width=True)
    else:
        st.info("No data for selected OTAs.")

st.markdown("---")

# ── ROW 2: NF / RNF / Live Rate ───────────────────────────────────────────────
st.markdown('<div class="section-title">📡 OTA Availability — Not Found (NF) & Rate Not Found (RNF)</div>', unsafe_allow_html=True)

nf_data, rnf_data, numeric_data = [], [], []
for col in selected_ota_cols:
    col_vals = df[col]
    nf = (col_vals == "NF").sum()
    rnf = (col_vals == "RNF").sum()
    num = pd.to_numeric(col_vals, errors="coerce").notna().sum()
    label = OTA_LABELS[col]
    nf_data.append({"OTA": label, "Count": nf})
    rnf_data.append({"OTA": label, "Count": rnf})
    numeric_data.append({"OTA": label, "Count": num})

nf_df = pd.DataFrame(nf_data).sort_values("Count", ascending=False)
rnf_df = pd.DataFrame(rnf_data).sort_values("Count", ascending=False)
num_df = pd.DataFrame(numeric_data).sort_values("Count", ascending=False)

col_nf, col_rnf, col_avail = st.columns(3)

def make_horizontal_bar(df_plot, color_start, color_end, title_color):
    fig = go.Figure(go.Bar(
        y=df_plot["OTA"], x=df_plot["Count"], orientation="h",
        marker=dict(color=df_plot["Count"], colorscale=[[0, color_start], [1, color_end]],
                    line=dict(color="rgba(255,255,255,0.05)", width=1)),
        text=df_plot["Count"], textposition="outside",
        textfont=dict(color="white", size=12, family="Inter"),
        hovertemplate="<b>%{y}</b><br>Count: %{x}<extra></extra>",
    ))
    fig.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white", family="Inter"), margin=dict(l=5, r=40, t=5, b=10), height=280,
        xaxis=dict(tickfont=dict(color="#a0a0c0", size=10), gridcolor="rgba(255,255,255,0.06)"),
        yaxis=dict(tickfont=dict(color=title_color, size=12), gridcolor="rgba(0,0,0,0)"),
        bargap=0.3,
    )
    return fig

with col_nf:
    st.markdown("**🚫 Not Found (NF) per OTA**")
    st.markdown("<small style='color:#a0a0c0'>Hotel not listed on this platform</small>", unsafe_allow_html=True)
    st.plotly_chart(make_horizontal_bar(nf_df, "#1e1b4b", "#7c3aed", "#c4b5fd"), use_container_width=True)

with col_rnf:
    st.markdown("**⚠️ Rate Not Found (RNF) per OTA**")
    st.markdown("<small style='color:#a0a0c0'>Listed but no rate available</small>", unsafe_allow_html=True)
    st.plotly_chart(make_horizontal_bar(rnf_df, "#431407", "#ea580c", "#fdba74"), use_container_width=True)

with col_avail:
    st.markdown("**✅ Has Live Rate per OTA**")
    st.markdown("<small style='color:#a0a0c0'>Active, bookable rates found</small>", unsafe_allow_html=True)
    st.plotly_chart(make_horizontal_bar(num_df, "#052e16", "#16a34a", "#86efac"), use_container_width=True)

st.markdown("---")

# ── ROW 3: Donut Charts ────────────────────────────────────────────────────────
col_d1, col_d2 = st.columns(2)

with col_d1:
    st.markdown('<div class="section-title">🍩 Best Fare Share by OTA</div>', unsafe_allow_html=True)
    if not bf_counts.empty:
        donut_colors = ["#7c3aed", "#4f46e5", "#0891b2", "#0d9488", "#059669", "#d97706", "#dc2626", "#9333ea"]
        fig_d1 = go.Figure(go.Pie(
            labels=bf_counts["OTA"], values=bf_counts["Count"], hole=0.55,
            marker=dict(colors=donut_colors[:len(bf_counts)], line=dict(color="#0f0c29", width=2)),
            textinfo="label+percent", textfont=dict(color="white", size=12, family="Inter"),
            hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Share: %{percent}<extra></extra>",
        ))
        fig_d1.add_annotation(
            text=f"<b>{bf_counts['Count'].sum()}</b><br><span style='font-size:11px'>bookings</span>",
            x=0.5, y=0.5, showarrow=False, font=dict(size=18, color="white", family="Inter"), align="center",
        )
        fig_d1.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white", family="Inter"), margin=dict(l=10, r=10, t=10, b=10), height=320,
            legend=dict(font=dict(color="white", size=11), bgcolor="rgba(0,0,0,0)"),
        )
        st.plotly_chart(fig_d1, use_container_width=True)

with col_d2:
    st.markdown('<div class="section-title">🍩 Worst Fare Share by OTA</div>', unsafe_allow_html=True)
    if not wf_counts.empty:
        donut_colors2 = ["#ef4444", "#f97316", "#eab308", "#84cc16", "#22d3ee", "#a78bfa", "#f472b6", "#fb7185"]
        fig_d2 = go.Figure(go.Pie(
            labels=wf_counts["OTA"], values=wf_counts["Count"], hole=0.55,
            marker=dict(colors=donut_colors2[:len(wf_counts)], line=dict(color="#0f0c29", width=2)),
            textinfo="label+percent", textfont=dict(color="white", size=12, family="Inter"),
            hovertemplate="<b>%{label}</b><br>Count: %{value}<br>Share: %{percent}<extra></extra>",
        ))
        fig_d2.add_annotation(
            text=f"<b>{wf_counts['Count'].sum()}</b><br><span style='font-size:11px'>bookings</span>",
            x=0.5, y=0.5, showarrow=False, font=dict(size=18, color="white", family="Inter"), align="center",
        )
        fig_d2.update_layout(
            paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
            font=dict(color="white", family="Inter"), margin=dict(l=10, r=10, t=10, b=10), height=320,
            legend=dict(font=dict(color="white", size=11), bgcolor="rgba(0,0,0,0)"),
        )
        st.plotly_chart(fig_d2, use_container_width=True)

st.markdown("---")

# ── ROW 4: Time Series ─────────────────────────────────────────────────────────
col_t1, col_t2 = st.columns(2)

daily = df.groupby(df["Date"].dt.date).agg(
    Avg_Delta=("Delta", lambda x: pd.to_numeric(x, errors="coerce").mean()),
    Total_Cost=("Total Cost", "sum"),
    Parity=("Delta", lambda x: (pd.to_numeric(x, errors="coerce") == 0).sum() / max(pd.to_numeric(x, errors="coerce").notna().sum(), 1) * 100),
    Bookings=("Booking ID", "count"),
).reset_index()
daily.columns = ["Date", "Avg_Delta", "Total_Cost", "Parity", "Bookings"]

with col_t1:
    st.markdown('<div class="section-title">📈 Daily Average Delta (Price Gap)</div>', unsafe_allow_html=True)
    fig_t1 = go.Figure()
    fig_t1.add_trace(go.Scatter(
        x=daily["Date"], y=daily["Avg_Delta"], mode="lines+markers",
        line=dict(color="#a78bfa", width=2.5),
        marker=dict(size=7, color="#7c3aed", line=dict(color="white", width=1.5)),
        fill="tozeroy", fillcolor="rgba(124,58,237,0.12)",
        hovertemplate="<b>%{x}</b><br>Avg Delta: ₹%{y:.2f}<extra></extra>",
    ))
    fig_t1.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white", family="Inter"), margin=dict(l=10, r=10, t=10, b=10), height=280,
        xaxis=dict(tickfont=dict(color="#a0a0c0", size=10), gridcolor="rgba(255,255,255,0.06)"),
        yaxis=dict(tickfont=dict(color="#a0a0c0", size=10), gridcolor="rgba(255,255,255,0.06)", tickprefix="₹"),
        showlegend=False,
    )
    st.plotly_chart(fig_t1, use_container_width=True)

with col_t2:
    st.markdown('<div class="section-title">✅ Daily MMT Parity Rate (%)</div>', unsafe_allow_html=True)
    fig_t2 = go.Figure()
    fig_t2.add_trace(go.Scatter(
        x=daily["Date"], y=daily["Parity"], mode="lines+markers",
        line=dict(color="#34d399", width=2.5),
        marker=dict(size=7, color="#059669", line=dict(color="white", width=1.5)),
        fill="tozeroy", fillcolor="rgba(52,211,153,0.10)",
        hovertemplate="<b>%{x}</b><br>Parity Rate: %{y:.1f}%<extra></extra>",
    ))
    fig_t2.add_hline(y=50, line_dash="dot", line_color="rgba(255,255,255,0.25)",
        annotation_text="50% Target", annotation_font_color="#a0a0c0")
    fig_t2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white", family="Inter"), margin=dict(l=10, r=10, t=10, b=10), height=280,
        xaxis=dict(tickfont=dict(color="#a0a0c0", size=10), gridcolor="rgba(255,255,255,0.06)"),
        yaxis=dict(tickfont=dict(color="#a0a0c0", size=10), gridcolor="rgba(255,255,255,0.06)", ticksuffix="%", range=[0, 105]),
        showlegend=False,
    )
    st.plotly_chart(fig_t2, use_container_width=True)

st.markdown("---")

# ── ROW 5: OTA Summary Table ──────────────────────────────────────────────────
st.markdown('<div class="section-title">📋 OTA Comprehensive Summary Table</div>', unsafe_allow_html=True)

summary_rows = []
for col in selected_ota_cols:
    vals = df[col]
    nf_c = (vals == "NF").sum()
    rnf_c = (vals == "RNF").sum()
    num_vals = pd.to_numeric(vals, errors="coerce").dropna()
    live_c = len(num_vals)
    avg_rate = num_vals.mean() if live_c > 0 else 0
    best_c = bf_filtered[bf_filtered == OTA_LABELS[col]].count() if OTA_LABELS[col] in bf_filtered.values else 0
    worst_c = wf_filtered[wf_filtered == OTA_LABELS[col]].count() if OTA_LABELS[col] in wf_filtered.values else 0
    summary_rows.append({
        "OTA Platform": OTA_LABELS[col],
        "Live Rates": live_c,
        "Not Found (NF)": nf_c,
        "Rate NF (RNF)": rnf_c,
        "Avg Rate (₹)": f"₹{avg_rate:,.2f}" if avg_rate else "—",
        "Best Fare (#)": best_c,
        "Worst Fare (#)": worst_c,
    })

summary_df = pd.DataFrame(summary_rows)
st.dataframe(
    summary_df, use_container_width=True, hide_index=True,
    column_config={
        "OTA Platform": st.column_config.TextColumn("🏷️ OTA Platform"),
        "Live Rates": st.column_config.NumberColumn("✅ Live Rates", format="%d"),
        "Not Found (NF)": st.column_config.NumberColumn("🚫 Not Found", format="%d"),
        "Rate NF (RNF)": st.column_config.NumberColumn("⚠️ Rate NF", format="%d"),
        "Avg Rate (₹)": st.column_config.TextColumn("💰 Avg Rate"),
        "Best Fare (#)": st.column_config.NumberColumn("🥇 Best Fare", format="%d"),
        "Worst Fare (#)": st.column_config.NumberColumn("🔴 Worst Fare", format="%d"),
    },
    height=320,
)

st.markdown("---")

# ── ROW 6: Top Hotels ─────────────────────────────────────────────────────────
col_h1, col_h2 = st.columns(2)

with col_h1:
    st.markdown('<div class="section-title">🏨 Top 10 Hotels — Highest Avg Delta</div>', unsafe_allow_html=True)
    hotel_delta = df.groupby("Hotel Name").agg(
        Avg_Delta=("Delta", lambda x: pd.to_numeric(x, errors="coerce").mean()),
        Bookings=("Booking ID", "count"),
    ).dropna().sort_values("Avg_Delta", ascending=False).head(10).reset_index()
    hotel_delta["Hotel Name"] = hotel_delta["Hotel Name"].str[:22] + "…"
    fig_h1 = go.Figure(go.Bar(
        x=hotel_delta["Avg_Delta"], y=hotel_delta["Hotel Name"], orientation="h",
        marker=dict(color=hotel_delta["Avg_Delta"], colorscale=[[0, "#312e81"], [1, "#7c3aed"]],
                    line=dict(color="rgba(255,255,255,0.05)", width=1)),
        text=[f"₹{v:.0f}" for v in hotel_delta["Avg_Delta"]], textposition="outside",
        textfont=dict(color="white", size=11),
        hovertemplate="<b>%{y}</b><br>Avg Delta: ₹%{x:.2f}<extra></extra>",
    ))
    fig_h1.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white", family="Inter"), margin=dict(l=10, r=60, t=5, b=10), height=340,
        xaxis=dict(tickfont=dict(color="#a0a0c0", size=10), gridcolor="rgba(255,255,255,0.06)", tickprefix="₹"),
        yaxis=dict(tickfont=dict(color="#c4b5fd", size=11), gridcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig_h1, use_container_width=True)

with col_h2:
    st.markdown('<div class="section-title">💰 Top 10 Hotels — Highest Total Spend</div>', unsafe_allow_html=True)
    hotel_spend = df.groupby("Hotel Name")["Total Cost"].sum().sort_values(ascending=False).head(10).reset_index()
    hotel_spend["Hotel Name"] = hotel_spend["Hotel Name"].str[:22] + "…"
    fig_h2 = go.Figure(go.Bar(
        x=hotel_spend["Total Cost"], y=hotel_spend["Hotel Name"], orientation="h",
        marker=dict(color=hotel_spend["Total Cost"], colorscale=[[0, "#064e3b"], [1, "#059669"]],
                    line=dict(color="rgba(255,255,255,0.05)", width=1)),
        text=[f"₹{v:,.0f}" for v in hotel_spend["Total Cost"]], textposition="outside",
        textfont=dict(color="white", size=11),
        hovertemplate="<b>%{y}</b><br>Total Spend: ₹%{x:,.2f}<extra></extra>",
    ))
    fig_h2.update_layout(
        paper_bgcolor="rgba(0,0,0,0)", plot_bgcolor="rgba(0,0,0,0)",
        font=dict(color="white", family="Inter"), margin=dict(l=10, r=80, t=5, b=10), height=340,
        xaxis=dict(tickfont=dict(color="#a0a0c0", size=10), gridcolor="rgba(255,255,255,0.06)", tickprefix="₹"),
        yaxis=dict(tickfont=dict(color="#86efac", size=11), gridcolor="rgba(0,0,0,0)"),
    )
    st.plotly_chart(fig_h2, use_container_width=True)

# ── FOOTER ────────────────────────────────────────────────────────────────────
st.markdown("---")
st.markdown(
    "<div style='text-align:center;color:#4040a0;font-size:0.75rem;'>Rate Matching Dashboard · Data: June 9–22, 2026 · Built with Streamlit & Plotly</div>",
    unsafe_allow_html=True,
)
