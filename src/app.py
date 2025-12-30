import streamlit as st
import pandas as pd
import plotly.express as px
from pathlib import Path

# -----------------------------
# 1. PAGE CONFIGURATION
# -----------------------------
st.set_page_config(
    page_title="Earth Observation KPI Dashboard",
    page_icon="🌍",
    layout="wide"
)

# -----------------------------
# 2. LOAD DATA (portable path)
# -----------------------------
DATA_PATH = Path(__file__).resolve().parent / "data" / "eo_full_kpi_logs.csv"

@st.cache_data
def load_data(csv_path: Path) -> pd.DataFrame:
    df = pd.read_csv(csv_path)
    df["date"] = pd.to_datetime(df["date"])
    return df

if not DATA_PATH.exists():
    st.error(f"CSV not found at: {DATA_PATH}")
    st.stop()

df = load_data(DATA_PATH)

# -----------------------------
# 3. SIDEBAR FILTERS
# -----------------------------
st.sidebar.title("🔍 Filters")

satellites = st.sidebar.multiselect(
    "Select Satellites",
    options=sorted(df["satellite"].dropna().unique()),
    default=sorted(df["satellite"].dropna().unique())
)

min_date = df["date"].min().date()
max_date = df["date"].max().date()

date_range = st.sidebar.date_input(
    "Select Date Range",
    value=(min_date, max_date),
    min_value=min_date,
    max_value=max_date
)

# date_input sometimes returns a single date instead of a tuple
if isinstance(date_range, tuple) and len(date_range) == 2:
    start_date, end_date = date_range
else:
    start_date = date_range
    end_date = date_range

df_filtered = df[
    (df["satellite"].isin(satellites)) &
    (df["date"] >= pd.to_datetime(start_date)) &
    (df["date"] <= pd.to_datetime(end_date))
].copy()

# -----------------------------
# 4. DASHBOARD HEADER
# -----------------------------
st.title("🌍 Earth Observation KPI Dashboard")
st.markdown("### Monitor EO pipeline KPIs interactively")

# -----------------------------
# 5. KPI CARDS (safe if empty)
# -----------------------------
total_scenes = len(df_filtered)

if total_scenes == 0:
    avg_processing = 0.0
    failure_rate = 0.0
    uptime_avg = 0.0
else:
    avg_processing = float(df_filtered["processing_time_sec"].mean())
    failure_rate = round(
        (df_filtered["status"].value_counts().get("failed", 0) / total_scenes) * 100, 2
    )
    uptime_avg = float(df_filtered["system_uptime_pct"].mean())

col1, col2, col3, col4 = st.columns(4)
col1.metric("📡 Total Scenes Processed", f"{total_scenes:,}")
col2.metric("⏱️ Avg. Processing Time", f"{avg_processing:.1f} sec")
col3.metric("❌ Failure Rate", f"{failure_rate}%")
col4.metric("⚡ Avg. System Uptime", f"{uptime_avg:.2f}%")

if total_scenes == 0:
    st.warning("No rows match the current filters. Please adjust satellites/date range.")
    st.stop()

# -----------------------------
# 6. CHARTS SECTION
# -----------------------------
st.subheader("📈 Scenes Processed Per Day (by Satellite)")
scenes_per_day = df_filtered.groupby(["date", "satellite"]).size().reset_index(name="scenes")
fig_scenes = px.line(scenes_per_day, x="date", y="scenes", color="satellite", markers=True)
st.plotly_chart(fig_scenes, use_container_width=True)

st.subheader("⏳ Average Processing Time Per Satellite")
avg_proc = df_filtered.groupby("satellite")["processing_time_sec"].mean().reset_index()
fig_proc = px.bar(avg_proc, x="satellite", y="processing_time_sec", color="satellite", text_auto=True)
st.plotly_chart(fig_proc, use_container_width=True)

st.subheader("✅ Success vs ❌ Failed Jobs")
status_counts = df_filtered["status"].value_counts().reset_index()
status_counts.columns = ["status", "count"]
fig_status = px.pie(status_counts, names="status", values="count", hole=0.4)
st.plotly_chart(fig_status, use_container_width=True)

st.subheader("⚡ System Uptime Trend")
uptime_trend = df_filtered.groupby("date")["system_uptime_pct"].mean().reset_index()
fig_uptime = px.line(uptime_trend, x="date", y="system_uptime_pct", markers=True)
st.plotly_chart(fig_uptime, use_container_width=True)

st.subheader("☁️ Cloud Cover Distribution")
fig_cloud = px.histogram(df_filtered, x="cloud_cover_pct", nbins=30, color="satellite")
st.plotly_chart(fig_cloud, use_container_width=True)

st.subheader("💾 Data Volume Processed Per Day")
data_per_day = df_filtered.groupby("date")["data_volume_mb"].sum().reset_index()
fig_data = px.area(data_per_day, x="date", y="data_volume_mb")
st.plotly_chart(fig_data, use_container_width=True)

st.subheader("🎯 Geolocation Accuracy & Radiometric Error")
fig_geo = px.scatter(
    df_filtered,
    x="geolocation_error_m",
    y="radiometric_error_pct",
    color="satellite",
    size="data_volume_mb",
    hover_name="scene_id",
    opacity=0.7
)
st.plotly_chart(fig_geo, use_container_width=True)

# -----------------------------
# 7. DOWNLOAD KPI DATA
# -----------------------------
st.markdown("### 📥 Download Filtered KPI Data")
st.download_button(
    label="Download CSV",
    data=df_filtered.to_csv(index=False).encode("utf-8"),
    file_name="filtered_eo_kpi_data.csv",
    mime="text/csv"
)

# -----------------------------
# 8. FOOTER
# -----------------------------
st.markdown("---")
st.markdown("Built with Streamlit & Plotly | Earth Observation KPI Dashboard")
