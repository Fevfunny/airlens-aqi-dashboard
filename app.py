import streamlit as st
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt

st.set_page_config(page_title="Air Quality Dashboard", layout="wide")

plt.rcParams.update({
    "figure.facecolor": "#181a18",
    "axes.facecolor": "#232623",
    "axes.edgecolor": "#3a3f3a",
    "axes.labelcolor": "#e5e7eb",
    "xtick.color": "#cbd5e1",
    "ytick.color": "#cbd5e1",
    "text.color": "#f3f4f6",
    "grid.color": "#374151",
    "grid.alpha": 0.35,
})

st.markdown(
    """
    <style>
        .stApp {
            background-color: #111311;
            color: #f3f4f6;
        }
        section[data-testid="stSidebar"] {
            background-color: #161816;
            border-right: 1px solid #282c28;
        }
        /* Uniform sidebar buttons */
        section[data-testid="stSidebar"] .stButton > button {
            width: 100% !important;
            height: 46px !important;
            min-height: 46px !important;
            max-height: 46px !important;
            justify-content: flex-start !important;
            text-align: left !important;
            padding: 0 14px !important;
            margin: 0 0 6px 0 !important;
            border-radius: 10px !important;
            background-color: #1f231f !important;
            color: #f3f4f6 !important;
            border: 1px solid #2f352f !important;
            font-weight: 600 !important;
            font-size: 0.95rem !important;
            white-space: nowrap !important;
            overflow: hidden !important;
            text-overflow: ellipsis !important;
        }
        section[data-testid="stSidebar"] .stButton > button:hover {
            background-color: #282e28 !important;
            border-color: #a3e635 !important;
        }
        section[data-testid="stSidebar"] .stButton > button[kind="primary"] {
            background-color: #a3e635 !important;
            color: #111311 !important;
            border: 1px solid #a3e635 !important;
            font-weight: 700 !important;
        }
        /* Main area action buttons */
        .stMain .stButton > button {
            height: 38px !important;
            min-height: 38px !important;
            max-height: 38px !important;
            width: 100% !important;
            border-radius: 9px !important;
            font-weight: 600 !important;
            white-space: nowrap;
        }
        .top-meta {
            background: #1a1d1a;
            border: 1px solid #2b302b;
            border-radius: 14px;
            padding: 16px 20px;
            margin-bottom: 14px;
        }
        .top-meta h2 {
            margin: 0 0 6px 0;
            font-size: 1.45rem;
            color: #f9fafb;
        }
        .meta-sub {
            color: #9ca3af;
            font-size: 0.9rem;
        }
        .kpi-box {
            background: #1b1e1b;
            border: 1px solid #2d322d;
            border-radius: 14px;
            padding: 14px 16px;
        }
        .kpi-title {
            font-size: 0.78rem;
            color: #9ca3af;
            text-transform: uppercase;
            letter-spacing: 0.04em;
        }
        .kpi-num {
            font-size: 1.55rem;
            font-weight: 700;
            color: #a3e635;
            margin-top: 4px;
        }
        .ring-grid {
            display: grid;
            grid-template-columns: repeat(5, minmax(0, 1fr));
            gap: 12px;
            margin-top: 10px;
        }
        @media (max-width: 1000px) {
            .ring-grid { grid-template-columns: repeat(2, minmax(0, 1fr)); }
        }
        .ring-card {
            background: #181b18;
            border: 1px solid #2b302b;
            border-radius: 14px;
            padding: 12px;
            display: flex;
            align-items: center;
            gap: 10px;
            margin-bottom: 6px;
            height: 84px;
            box-sizing: border-box;
        }
        .ring-country {
            font-weight: 700;
            font-size: 0.95rem;
            color: #f9fafb;
        }
        .ring-meta {
            font-size: 0.78rem;
            color: #9ca3af;
        }
    </style>
    """,
    unsafe_allow_html=True,
)

@st.cache_data
def load_data():
    data = pd.read_csv("air_quality_dataset.csv")
    data["pm_ratio"] = (data["PM2_5"] / data["PM10"].replace(0, np.nan)).round(3)
    return data

df = load_data()

if "nav_page" not in st.session_state:
    st.session_state["nav_page"] = "Home"

if "spotlight_country" not in st.session_state:
    st.session_state["spotlight_country"] = "India"

def country_color(rank: int, total: int) -> str:
    if rank == 0:
        return "#ef4444"       # Highest AQI -> Red
    if rank == total - 1:
        return "#22c55e"   # Lowest AQI -> Green
    return "#eab308"            # Middle AQI -> Yellow

def render_country_rings(source_df: pd.DataFrame):
    stats = (
        source_df.groupby("Country")["AQI_Level"]
        .mean()
        .sort_values(ascending=False)
    )
    total_mean = stats.sum()
    n = len(stats)
    radius = 24
    circ = 2 * np.pi * radius

    cards = []
    for idx, (country_name, mean_aqi) in enumerate(stats.items()):
        share_pct = (mean_aqi / total_mean * 100) if total_mean else 0.0
        ring_fill = min(100.0, max(8.0, share_pct * 3.0))
        dash = circ * (ring_fill / 100.0)
        color = country_color(idx, n)
        tag = "Highest" if idx == 0 else ("Lowest" if idx == n - 1 else "Middle")

        card_html = (
            f'<div class="ring-card">'
            f'<svg width="60" height="60" viewBox="0 0 60 60">'
            f'<circle cx="30" cy="30" r="{radius}" fill="none" stroke="#2c312c" stroke-width="6"/>'
            f'<circle cx="30" cy="30" r="{radius}" fill="none" stroke="{color}" stroke-width="6" '
            f'stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-linecap="round" transform="rotate(-90 30 30)"/>'
            f'<text x="30" y="34" text-anchor="middle" fill="#f9fafb" font-size="11" font-weight="700">'
            f'{share_pct:.1f}%</text></svg>'
            f'<div><div class="ring-country">{country_name}</div>'
            f'<div class="ring-meta">Avg AQI: {mean_aqi:.1f} · {tag}</div></div>'
            f'</div>'
        )
        cards.append(card_html)

    st.markdown('<div class="ring-grid">' + "".join(cards) + "</div>", unsafe_allow_html=True)

def render_clickable_country_rings(source_df: pd.DataFrame):
    stats = (
        source_df.groupby("Country")["AQI_Level"]
        .mean()
        .sort_values(ascending=False)
    )
    total_mean = stats.sum()
    n = len(stats)
    radius = 24
    circ = 2 * np.pi * radius

    items = list(stats.items())
    for row_start in range(0, len(items), 5):
        cols = st.columns(5)
        for col, (country_name, mean_aqi) in zip(cols, items[row_start:row_start + 5]):
            idx = list(stats.index).index(country_name)
            share_pct = (mean_aqi / total_mean * 100) if total_mean else 0.0
            ring_fill = min(100.0, max(8.0, share_pct * 3.0))
            dash = circ * (ring_fill / 100.0)
            color = country_color(idx, n)
            tag = "Highest" if idx == 0 else ("Lowest" if idx == n - 1 else "Middle")
            is_selected = st.session_state["spotlight_country"] == country_name
            border_css = "border: 1.5px solid #a3e635;" if is_selected else "border: 1px solid #2b302b;"

            card_html = (
                f'<div class="ring-card" style="{border_css}">'
                f'<svg width="56" height="56" viewBox="0 0 60 60">'
                f'<circle cx="30" cy="30" r="{radius}" fill="none" stroke="#2c312c" stroke-width="6"/>'
                f'<circle cx="30" cy="30" r="{radius}" fill="none" stroke="{color}" stroke-width="6" '
                f'stroke-dasharray="{dash:.1f} {circ:.1f}" stroke-linecap="round" transform="rotate(-90 30 30)"/>'
                f'<text x="30" y="34" text-anchor="middle" fill="#f9fafb" font-size="11" font-weight="700">'
                f'{share_pct:.1f}%</text></svg>'
                f'<div><div class="ring-country">{country_name}</div>'
                f'<div class="ring-meta">AQI {mean_aqi:.1f} · {tag}</div></div>'
                f'</div>'
            )
            with col:
                st.markdown(card_html, unsafe_allow_html=True)
                if st.button(
                    "Selected" if is_selected else f"View {country_name}",
                    key=f"ring_btn_{country_name}",
                    use_container_width=True,
                ):
                    st.session_state["spotlight_country"] = country_name
                    st.rerun()

# Left Sidebar Menu (aligned buttons)
st.sidebar.markdown("### Air Quality")
st.sidebar.caption("Data Analysis Internship")

pages = [
    "Home",
    "Dataset Overview",
    "Country & City Spotlight",
    "Yearly Trends",
    "Sources & Status",
    "Pollutant Lab",
]

for p in pages:
    is_active = st.session_state["nav_page"] == p
    if st.sidebar.button(
        p,
        key=f"nav_{p}",
        type="primary" if is_active else "secondary",
        use_container_width=True,
    ):
        st.session_state["nav_page"] = p
        st.rerun()

page = st.session_state["nav_page"]

st.sidebar.divider()
countries = ["All"] + sorted(df["Country"].unique().tolist())
selected_country = st.sidebar.selectbox("Country Filter", countries)
yr_min, yr_max = int(df["Year"].min()), int(df["Year"].max())
yr_range = st.sidebar.slider("Year Range", yr_min, yr_max, (yr_min, yr_max))

view = df[(df["Year"] >= yr_range[0]) & (df["Year"] <= yr_range[1])].copy()
if selected_country != "All":
    view = view[view["Country"] == selected_country]

# Top Project Header
st.markdown(
    '<div class="top-meta">'
    '<h2>Project Overview — Air Quality</h2>'
    '<div class="meta-sub">Domain: Data Analysis &nbsp;|&nbsp; Stack: Pandas, Streamlit, Matplotlib &nbsp;|&nbsp; '
    'Student: Katheriya Nilesh Ramvir (BCA Hons, Sem VII, Rudra Goswami College of Computer Application, Monark University)</div>'
    '</div>',
    unsafe_allow_html=True,
)

if page == "Home":
    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f'<div class="kpi-box"><div class="kpi-title">Records</div><div class="kpi-num">{len(view):,}</div></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="kpi-box"><div class="kpi-title">Countries</div><div class="kpi-num">{view["Country"].nunique()}</div></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="kpi-box"><div class="kpi-title">Cities</div><div class="kpi-num">{view["City"].nunique()}</div></div>', unsafe_allow_html=True)
    k4.markdown(f'<div class="kpi-box"><div class="kpi-title">Mean AQI</div><div class="kpi-num">{view["AQI_Level"].mean():.1f}</div></div>', unsafe_allow_html=True)

    st.markdown("#### Yearly AQI Trend (Highest & Lowest Years)")
    yearly = df[(df["Year"] >= yr_range[0]) & (df["Year"] <= yr_range[1])].groupby("Year")["AQI_Level"].mean()
    hi_yr, hi_val = yearly.idxmax(), yearly.max()
    lo_yr, lo_val = yearly.idxmin(), yearly.min()

    fig, ax = plt.subplots(figsize=(11, 3.8))
    ax.plot(yearly.index, yearly.values, color="#9ca3af", linewidth=2.4, marker="o")
    ax.fill_between(yearly.index, yearly.values, yearly.min() - 2, color="#6b7280", alpha=0.22)
    ax.scatter([hi_yr], [hi_val], color="#ef4444", s=90, zorder=5)
    ax.scatter([lo_yr], [lo_val], color="#22c55e", s=90, zorder=5)
    ax.annotate(
        f"High: {hi_yr} ({hi_val:.1f})",
        xy=(hi_yr, hi_val),
        xytext=(hi_yr, hi_val + 1.2),
        ha="center",
        color="#fca5a5",
        fontsize=9,
        fontweight="bold",
    )
    ax.annotate(
        f"Low: {lo_yr} ({lo_val:.1f})",
        xy=(lo_yr, lo_val),
        xytext=(lo_yr, lo_val - 1.8),
        ha="center",
        color="#86efac",
        fontsize=9,
        fontweight="bold",
    )
    ax.set_ylabel("Mean AQI")
    ax.set_xticks(yearly.index)
    ax.spines["top"].set_visible(False)
    ax.spines["right"].set_visible(False)
    plt.tight_layout()
    st.pyplot(fig)

    st.markdown("#### 10 Countries AQI Share (Red = Highest, Yellow = Middle, Green = Lowest)")
    ring_source = df[(df["Year"] >= yr_range[0]) & (df["Year"] <= yr_range[1])]
    render_country_rings(ring_source)

elif page == "Dataset Overview":
    st.subheader("Dataset Overview")

    h1, h2, h3, h4, h5 = st.columns(5)
    h1.metric("Rows in View", f"{len(view):,}")
    h2.metric("Missing Values", int(view.isna().sum().sum()))
    h3.metric("Duplicates", int(df.duplicated().sum()))
    h4.metric("Avg PM2.5 / PM10", f"{view['pm_ratio'].mean():.2f}")
    h5.metric("Peak AQI", f"{view['AQI_Level'].max()}")

    if not view.empty:
        worst = view.loc[view["AQI_Level"].idxmax()]
        best = view.loc[view["AQI_Level"].idxmin()]
        st.caption(
            f"Worst record: {worst['City']}, {worst['Country']} ({worst['Year']}) — AQI {worst['AQI_Level']} ({worst['Air_Quality_Status']})  |  "
            f"Cleanest record: {best['City']}, {best['Country']} ({best['Year']}) — AQI {best['AQI_Level']} ({best['Air_Quality_Status']})"
        )

    f1, f2, f3 = st.columns([1.2, 1.2, 1.6])
    with f1:
        status_opts = ["All"] + sorted(view["Air_Quality_Status"].unique().tolist())
        status_pick = st.selectbox("Filter by Status", status_opts, key="ov_status")
    with f2:
        city_search = st.text_input("Search City", placeholder="e.g. Mumbai, London", key="ov_city").strip().lower()
    with f3:
        all_cols = list(view.columns)
        shown_cols = st.multiselect("Columns to Display", all_cols, default=all_cols, key="ov_cols")

    table_df = view.copy()
    if status_pick != "All":
        table_df = table_df[table_df["Air_Quality_Status"] == status_pick]
    if city_search:
        table_df = table_df[table_df["City"].str.lower().str.contains(city_search, na=False)]
    if not shown_cols:
        shown_cols = all_cols

    st.dataframe(
        table_df[shown_cols].head(100),
        use_container_width=True,
        height=320,
        column_config={
            "AQI_Level": st.column_config.ProgressColumn(
                "AQI_Level",
                min_value=0,
                max_value=500,
                format="%d",
            ),
            "PM2_5": st.column_config.NumberColumn("PM2_5", format="%.2f"),
            "PM10": st.column_config.NumberColumn("PM10", format="%.2f"),
            "pm_ratio": st.column_config.NumberColumn("pm_ratio", format="%.2f"),
        },
    )

    d_col, _ = st.columns([1, 3])
    with d_col:
        st.download_button(
            "Download Filtered CSV",
            data=table_df[shown_cols].to_csv(index=False).encode("utf-8"),
            file_name="air_quality_filtered.csv",
            mime="text/csv",
            use_container_width=True,
        )

    st.markdown("#### Distribution & Summary")
    left, right = st.columns([1.2, 1])

    with left:
        status_counts = (
            table_df["Air_Quality_Status"]
            .value_counts()
            .reindex(["Good", "Moderate", "Poor", "Very Poor", "Hazardous"])
            .dropna()
        )
        color_map = {
            "Good": "#22c55e",
            "Moderate": "#eab308",
            "Poor": "#f97316",
            "Very Poor": "#ef4444",
            "Hazardous": "#a855f7",
        }
        fig, ax = plt.subplots(figsize=(6.8, 3.4))
        bars = ax.barh(
            status_counts.index[::-1],
            status_counts.values[::-1],
            color=[color_map.get(k, "#9ca3af") for k in status_counts.index[::-1]],
        )
        for bar, val in zip(bars, status_counts.values[::-1]):
            ax.text(val + 40, bar.get_y() + bar.get_height() / 2, f"{int(val):,}", va="center", fontsize=9)
        ax.set_xlabel("Record Count")
        ax.set_title("Records by Air Quality Status")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)

    with right:
        num_cols = [c for c in ["AQI_Level", "PM2_5", "PM10", "NO2", "CO_Level", "pm_ratio"] if c in table_df.columns]
        st.dataframe(table_df[num_cols].describe().round(2), use_container_width=True, height=275)

elif page == "Country & City Spotlight":
    st.subheader("Country & City Spotlight")
    ring_df = df[(df["Year"] >= yr_range[0]) & (df["Year"] <= yr_range[1])]
    render_clickable_country_rings(ring_df)

    active_country = st.session_state["spotlight_country"]
    country_means = ring_df.groupby("Country")["AQI_Level"].mean().sort_values(ascending=False)
    if active_country not in country_means.index:
        active_country = country_means.index[0]
        st.session_state["spotlight_country"] = active_country

    rank_idx = list(country_means.index).index(active_country)
    bar_color = country_color(rank_idx, len(country_means))

    st.markdown(f"#### {active_country} — 5 Cities Pollution Breakdown")
    city_df = (
        ring_df[ring_df["Country"] == active_country]
        .groupby("City")
        .agg(
            Mean_AQI=("AQI_Level", "mean"),
            Mean_PM2_5=("PM2_5", "mean"),
            Mean_NO2=("NO2", "mean"),
            Status=("Air_Quality_Status", lambda s: s.mode()[0]),
            Top_Source=("Pollution_Source", lambda s: s.mode()[0]),
        )
        .sort_values("Mean_AQI", ascending=False)
        .round(1)
    )

    c_chart, c_table = st.columns([1.2, 1])
    with c_chart:
        plot_df = city_df.sort_values("Mean_AQI", ascending=True)
        fig, ax = plt.subplots(figsize=(7, 3.6))
        bars = ax.barh(plot_df.index, plot_df["Mean_AQI"], color=bar_color)
        for bar, val in zip(bars, plot_df["Mean_AQI"]):
            ax.text(val + 1.5, bar.get_y() + bar.get_height() / 2, f"{val:.1f}", va="center", fontsize=9)
        ax.set_xlabel("Mean AQI")
        ax.set_title(f"{active_country} Cities ({yr_range[0]}–{yr_range[1]})")
        plt.tight_layout()
        st.pyplot(fig)

    with c_table:
        st.dataframe(city_df, use_container_width=True)

elif page == "Yearly Trends":
    st.subheader("Yearly Trends")

    c1, c2, c3 = st.columns([1.2, 1.4, 1.4])
    with c1:
        metric = st.selectbox("Metric", ["AQI_Level", "PM2_5", "PM10", "NO2", "CO_Level"], key="yt_metric")
    with c2:
        show_iqr = st.checkbox("Show 25th–75th IQR Band", value=True, key="yt_iqr")
    with c3:
        compare_countries = st.multiselect(
            "Compare Countries (optional)",
            sorted(df["Country"].unique().tolist()),
            default=["India", "USA", "Australia"] if selected_country == "All" else [],
            key="yt_countries",
        )

    base_df = df[(df["Year"] >= yr_range[0]) & (df["Year"] <= yr_range[1])].copy()
    if selected_country != "All":
        base_df = base_df[base_df["Country"] == selected_country]

    yearly = base_df.groupby("Year")[metric].agg(
        mean="mean",
        median="median",
        q25=lambda s: s.quantile(0.25),
        q75=lambda s: s.quantile(0.75),
        records="count",
    )
    yearly["yoy_diff"] = yearly["mean"].diff()

    hi_yr, hi_val = int(yearly["mean"].idxmax()), float(yearly["mean"].max())
    lo_yr, lo_val = int(yearly["mean"].idxmin()), float(yearly["mean"].min())
    net_change = float(yearly["mean"].iloc[-1] - yearly["mean"].iloc[0]) if len(yearly) > 1 else 0.0
    max_jump_yr = int(yearly["yoy_diff"].abs().idxmax()) if yearly["yoy_diff"].notna().any() else hi_yr
    max_jump_val = float(yearly.loc[max_jump_yr, "yoy_diff"]) if pd.notna(yearly.loc[max_jump_yr, "yoy_diff"]) else 0.0

    m1, m2, m3, m4 = st.columns(4)
    m1.markdown(f'<div class="kpi-box"><div class="kpi-title">Highest Year</div><div class="kpi-num">{hi_yr} ({hi_val:.1f})</div></div>', unsafe_allow_html=True)
    m2.markdown(f'<div class="kpi-box"><div class="kpi-title">Lowest Year</div><div class="kpi-num">{lo_yr} ({lo_val:.1f})</div></div>', unsafe_allow_html=True)
    m3.markdown(f'<div class="kpi-box"><div class="kpi-title">Span Change</div><div class="kpi-num">{net_change:+.2f}</div></div>', unsafe_allow_html=True)
    m4.markdown(f'<div class="kpi-box"><div class="kpi-title">Biggest YoY Swing</div><div class="kpi-num">{max_jump_yr} ({max_jump_val:+.2f})</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    g_left, g_right = st.columns([1.45, 1])
    with g_left:
        fig, ax = plt.subplots(figsize=(8.2, 4.0))
        if show_iqr:
            ax.fill_between(yearly.index, yearly["q25"], yearly["q75"], color="#a3e635", alpha=0.14, label="IQR (Q25–Q75)")
        ax.plot(yearly.index, yearly["mean"], marker="o", linewidth=2.4, color="#a3e635", label="Mean")
        ax.plot(yearly.index, yearly["median"], marker="s", linestyle="--", linewidth=1.8, color="#eab308", label="Median")
        ax.scatter([hi_yr], [hi_val], color="#ef4444", s=85, zorder=6)
        ax.scatter([lo_yr], [lo_val], color="#22c55e", s=85, zorder=6)
        ax.set_title(f"{metric} Trend & Spread ({yr_range[0]}–{yr_range[1]})")
        ax.set_xticks(yearly.index)
        ax.legend(loc="upper left", frameon=False)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)

    with g_right:
        yoy_valid = yearly["yoy_diff"].dropna()
        fig, ax = plt.subplots(figsize=(5.6, 4.0))
        colors = ["#ef4444" if v >= 0 else "#22c55e" for v in yoy_valid.values]
        ax.bar(yoy_valid.index.astype(str), yoy_valid.values, color=colors, width=0.6)
        ax.axhline(0, color="#9ca3af", linewidth=1)
        ax.set_title(f"Year-over-Year Mean Change ({metric})")
        ax.tick_params(axis="x", rotation=45)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)

    if selected_country == "All" and compare_countries:
        st.markdown("#### Country Comparison Over Time")
        comp_df = (
            df[(df["Year"] >= yr_range[0]) & (df["Year"] <= yr_range[1]) & (df["Country"].isin(compare_countries))]
            .groupby(["Year", "Country"])[metric]
            .mean()
            .unstack()
        )
        fig, ax = plt.subplots(figsize=(11, 3.6))
        for col_name in comp_df.columns:
            ax.plot(comp_df.index, comp_df[col_name], marker="o", linewidth=2.2, label=col_name)
        ax.set_xticks(comp_df.index)
        ax.set_ylabel(metric)
        ax.legend(frameon=False)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)

    if selected_country == "All":
        st.markdown("#### Country × Year Heatmap")
        heat_df = (
            df[(df["Year"] >= yr_range[0]) & (df["Year"] <= yr_range[1])]
            .groupby(["Country", "Year"])[metric]
            .mean()
            .unstack()
        )
        fig, ax = plt.subplots(figsize=(11, 4.0))
        im = ax.imshow(heat_df.values, cmap="YlOrRd", aspect="auto")
        ax.set_xticks(range(len(heat_df.columns)))
        ax.set_xticklabels(heat_df.columns)
        ax.set_yticks(range(len(heat_df.index)))
        ax.set_yticklabels(heat_df.index)
        fig.colorbar(im, ax=ax, fraction=0.025, pad=0.02, label=metric)
        plt.tight_layout()
        st.pyplot(fig)

    st.dataframe(yearly.round(2), use_container_width=True)

elif page == "Sources & Status":
    st.subheader("Sources & Status")

    src_metric = st.selectbox(
        "Rank Pollution Sources By",
        ["AQI_Level", "PM2_5", "PM10", "NO2", "CO_Level"],
        key="src_metric",
    )

    src_stats = (
        view.groupby("Pollution_Source")
        .agg(
            Records=("AQI_Level", "count"),
            AQI_Level=("AQI_Level", "mean"),
            PM2_5=("PM2_5", "mean"),
            PM10=("PM10", "mean"),
            NO2=("NO2", "mean"),
            CO_Level=("CO_Level", "mean"),
        )
        .sort_values("AQI_Level", ascending=False)
    )

    status_order = ["Good", "Moderate", "Poor", "Very Poor", "Hazardous"]
    status_counts = view["Air_Quality_Status"].value_counts().reindex(status_order).fillna(0).astype(int)
    total_rows = max(len(view), 1)
    top_src = src_stats["AQI_Level"].idxmax()
    clean_src = src_stats["AQI_Level"].idxmin()
    common_status = status_counts.idxmax()
    haz_pct = status_counts["Hazardous"] / total_rows * 100

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f'<div class="kpi-box"><div class="kpi-title">Highest AQI Source</div><div class="kpi-num">{top_src}</div></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="kpi-box"><div class="kpi-title">Lowest AQI Source</div><div class="kpi-num">{clean_src}</div></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="kpi-box"><div class="kpi-title">Most Common Status</div><div class="kpi-num">{common_status}</div></div>', unsafe_allow_html=True)
    k4.markdown(f'<div class="kpi-box"><div class="kpi-title">Hazardous Share</div><div class="kpi-num">{haz_pct:.1f}%</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    c1, c2 = st.columns([1.05, 1.25])
    with c1:
        ranked = src_stats[src_metric].sort_values(ascending=True)
        fig, ax = plt.subplots(figsize=(6.4, 4.1))
        bar_colors = ["#ef4444" if i == len(ranked) - 1 else ("#22c55e" if i == 0 else "#eab308") for i in range(len(ranked))]
        bars = ax.barh(ranked.index, ranked.values, color=bar_colors)
        for bar, val in zip(bars, ranked.values):
            ax.text(val + ranked.max() * 0.015, bar.get_y() + bar.get_height() / 2, f"{val:.1f}", va="center", fontsize=8.5)
        ax.set_xlabel(f"Mean {src_metric}")
        ax.set_title(f"Sources Ranked by {src_metric}")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)

    with c2:
        ct = pd.crosstab(view["Pollution_Source"], view["Air_Quality_Status"]).reindex(columns=status_order, fill_value=0)
        ct_pct = ct.div(ct.sum(axis=1).replace(0, np.nan), axis=0).fillna(0) * 100
        ct_pct = ct_pct.loc[src_stats.index[::-1]]

        status_palette = {
            "Good": "#22c55e",
            "Moderate": "#eab308",
            "Poor": "#f97316",
            "Very Poor": "#ef4444",
            "Hazardous": "#a855f7",
        }
        fig, ax = plt.subplots(figsize=(7.2, 4.1))
        left_vals = np.zeros(len(ct_pct))
        for st_name in status_order:
            vals = ct_pct[st_name].values
            ax.barh(ct_pct.index, vals, left=left_vals, color=status_palette[st_name], label=st_name, height=0.65)
            left_vals += vals
        ax.set_xlim(0, 100)
        ax.set_xlabel("Share of Records (%)")
        ax.set_title("Status Mix Within Each Source (100% Stacked)")
        ax.legend(loc="upper center", bbox_to_anchor=(0.5, -0.18), ncol=5, frameon=False, fontsize=8.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)

    st.markdown("#### Pollutant Profile Heatmap by Source")
    heat_cols = ["AQI_Level", "PM2_5", "PM10", "NO2", "CO_Level"]
    heat_src = src_stats[heat_cols]
    norm_src = (heat_src - heat_src.min()) / (heat_src.max() - heat_src.min()).replace(0, 1)
    fig, ax = plt.subplots(figsize=(10.5, 3.3))
    ax.imshow(norm_src.values, cmap="YlOrRd", aspect="auto")
    ax.set_xticks(range(len(heat_cols)))
    ax.set_xticklabels(heat_cols)
    ax.set_yticks(range(len(heat_src.index)))
    ax.set_yticklabels(heat_src.index)
    for i in range(len(heat_src.index)):
        for j in range(len(heat_cols)):
            val = heat_src.iloc[i, j]
            ax.text(j, i, f"{val:.1f}", ha="center", va="center", color="#111311", fontsize=8.5, fontweight="bold")
    plt.tight_layout()
    st.pyplot(fig)

    st.markdown("#### Source Summary Table")
    st.dataframe(src_stats.round(2), use_container_width=True)

elif page == "Pollutant Lab":
    st.subheader("Pollutant Lab")

    pollutants = ["PM2_5", "PM10", "NO2", "CO_Level"]
    top_ctrl, _ = st.columns([1.2, 2.8])
    with top_ctrl:
        pollutant = st.selectbox("Primary Pollutant vs AQI_Level", pollutants, key="lab_pollutant")

    corr_series = view[pollutants].apply(lambda s: s.corr(view["AQI_Level"]))
    strongest_col = corr_series.idxmax()
    r_val = float(corr_series[pollutant])
    slope, intercept = np.polyfit(view[pollutant], view["AQI_Level"], 1)

    k1, k2, k3, k4 = st.columns(4)
    k1.markdown(f'<div class="kpi-box"><div class="kpi-title">Correlation (r)</div><div class="kpi-num">{r_val:.3f}</div></div>', unsafe_allow_html=True)
    k2.markdown(f'<div class="kpi-box"><div class="kpi-title">Strongest Driver</div><div class="kpi-num">{strongest_col}</div></div>', unsafe_allow_html=True)
    k3.markdown(f'<div class="kpi-box"><div class="kpi-title">Linear Slope</div><div class="kpi-num">{slope:+.2f}</div></div>', unsafe_allow_html=True)
    k4.markdown(f'<div class="kpi-box"><div class="kpi-title">Mean PM2.5/PM10</div><div class="kpi-num">{view["pm_ratio"].mean():.2f}</div></div>', unsafe_allow_html=True)

    st.markdown("<div style='height:10px'></div>", unsafe_allow_html=True)

    c1, c2 = st.columns([1.25, 1])
    with c1:
        sample = view.sample(min(1500, len(view)), random_state=42)
        status_palette = {
            "Good": "#22c55e",
            "Moderate": "#eab308",
            "Poor": "#f97316",
            "Very Poor": "#ef4444",
            "Hazardous": "#a855f7",
        }
        fig, ax = plt.subplots(figsize=(7.2, 4.2))
        for st_name, grp in sample.groupby("Air_Quality_Status"):
            ax.scatter(
                grp[pollutant],
                grp["AQI_Level"],
                alpha=0.5,
                s=18,
                color=status_palette.get(st_name, "#a3e635"),
                label=st_name,
            )
        xs = np.linspace(view[pollutant].min(), view[pollutant].max(), 100)
        ax.plot(xs, slope * xs + intercept, color="#f9fafb", linewidth=2.2, linestyle="--", label="Linear Fit")
        ax.set_xlabel(pollutant)
        ax.set_ylabel("AQI_Level")
        ax.set_title(f"{pollutant} vs AQI_Level by Status")
        ax.legend(frameon=False, fontsize=8, ncol=2, loc="upper left")
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)

    with c2:
        cols = ["AQI_Level", "PM2_5", "PM10", "NO2", "CO_Level"]
        corr_mat = view[cols].corr()
        fig, ax = plt.subplots(figsize=(6.0, 4.2))
        im = ax.imshow(corr_mat.values, cmap="coolwarm", vmin=-1, vmax=1)
        ax.set_xticks(range(len(cols)))
        ax.set_yticks(range(len(cols)))
        ax.set_xticklabels(cols, rotation=30, ha="right")
        ax.set_yticklabels(cols)
        for i in range(len(cols)):
            for j in range(len(cols)):
                ax.text(j, i, f"{corr_mat.iloc[i, j]:.2f}", ha="center", va="center", color="#111311", fontsize=8.5, fontweight="bold")
        fig.colorbar(im, ax=ax, fraction=0.045, pad=0.03)
        ax.set_title("Correlation Matrix")
        plt.tight_layout()
        st.pyplot(fig)

    r_col, est_col = st.columns([1.2, 1])
    with r_col:
        st.markdown("#### PM2.5 / PM10 Ratio Distribution")
        ratio_vals = view["pm_ratio"].dropna()
        fig, ax = plt.subplots(figsize=(6.8, 3.3))
        ax.hist(ratio_vals, bins=25, color="#a3e635", alpha=0.75, edgecolor="#181a18")
        ax.axvline(ratio_vals.mean(), color="#ef4444", linestyle="--", linewidth=1.8, label=f"Mean ({ratio_vals.mean():.2f})")
        ax.axvline(ratio_vals.median(), color="#eab308", linestyle=":", linewidth=1.8, label=f"Median ({ratio_vals.median():.2f})")
        ax.set_xlabel("PM2_5 / PM10")
        ax.set_ylabel("Records")
        ax.legend(frameon=False, fontsize=8.5)
        ax.spines["top"].set_visible(False)
        ax.spines["right"].set_visible(False)
        plt.tight_layout()
        st.pyplot(fig)

    with est_col:
        st.markdown("#### Quick Linear AQI Estimator")
        p_min, p_max = float(view[pollutant].min()), float(view[pollutant].max())
        p_default = float(np.clip(view[pollutant].median(), p_min, p_max))
        user_val = st.slider(f"Test {pollutant} value", min_value=round(p_min, 2), max_value=round(p_max, 2), value=round(p_default, 2), key="lab_slider")
        est_aqi = float(np.clip(slope * user_val + intercept, 0, 500))
        st.metric("Estimated AQI (Linear Fit)", f"{est_aqi:.1f}")
        st.caption(f"Formula: {slope:.2f} × {user_val:.2f} + {intercept:.2f} (from current filtered view).")