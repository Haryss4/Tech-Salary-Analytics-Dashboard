import streamlit as st
import pandas as pd
import plotly.express as px

# Konfigurasi Halaman Streamlit
st.set_page_config(
    page_title="Tech Salary Analytics Dashboard",
    page_icon="📊",
    layout="wide"
)

# Load Dataset dengan Caching
@st.cache_data
def load_data():
    df = pd.read_csv("data/ds_salaries.csv")
    # Mapping Experience Level agar mudah dibaca
    exp_map = {
        "EN": "Entry-Level",
        "MI": "Mid-Level",
        "SE": "Senior-Level",
        "EX": "Executive-Level"
    }
    df["experience_level"] = df["experience_level"].map(exp_map)
    return df

try:
    df = load_data()
except Exception as e:
    st.error(f"Gagal memuat dataset: {e}")
    st.stop()

# Header Dashboard
st.title("📊 Tech & Data Salary Insights Dashboard")
st.markdown("Visualisasi interaktif tren gaji profesional teknologi berdasarkan level pengalaman, posisi, dan ukuran perusahaan.")

# Sidebar Filter
st.sidebar.header("🎯 Filter Data")

selected_years = st.sidebar.multiselect(
    "Tahun Kerja:",
    options=sorted(df["work_year"].unique()),
    default=sorted(df["work_year"].unique())
)

selected_exp = st.sidebar.multiselect(
    "Level Pengalaman:",
    options=df["experience_level"].unique(),
    default=df["experience_level"].unique()
)

selected_jobs = st.sidebar.multiselect(
    "Posisi Pekerjaan:",
    options=df["job_title"].unique(),
    default=df["job_title"].unique()
)

# Apply Filters
filtered_df = df[
    (df["work_year"].isin(selected_years)) &
    (df["experience_level"].isin(selected_exp)) &
    (df["job_title"].isin(selected_jobs))
]

if filtered_df.empty:
    st.warning("⚠️ Tidak ada data yang sesuai dengan filter terpilih.")
    st.stop()

# Metric Cards / Top KPI
col1, col2, col3, col4 = st.columns(4)

with col1:
    avg_salary = filtered_df["salary_in_usd"].mean()
    st.metric(label="Rata-rata Gaji (USD)", value=f"${avg_salary:,.0f}")

with col2:
    max_salary = filtered_df["salary_in_usd"].max()
    st.metric(label="Gaji Tertinggi (USD)", value=f"${max_salary:,.0f}")

with col3:
    total_records = len(filtered_df)
    st.metric(label="Total Data Terfilter", value=f"{total_records}")

with col4:
    top_role = filtered_df["job_title"].mode()[0] if not filtered_df.empty else "-"
    st.metric(label="Posisi Dominan", value=top_role)

st.markdown("---")

# Row 1 Charts
c1, c2 = st.columns(2)

with c1:
    st.subheader("💰 Rata-rata Gaji per Posisi Pekerjaan")
    avg_by_job = filtered_df.groupby("job_title")["salary_in_usd"].mean().reset_index()
    fig_job = px.bar(
        avg_by_job.sort_values(by="salary_in_usd", ascending=True),
        x="salary_in_usd",
        y="job_title",
        orientation="h",
        color="salary_in_usd",
        color_continuous_scale="Viridis",
        labels={"salary_in_usd": "Gaji (USD)", "job_title": "Posisi"}
    )
    st.plotly_chart(fig_job, use_container_width=True)

with c2:
    st.subheader("📈 Distribusi Gaji per Level Pengalaman")
    fig_box = px.box(
        filtered_df,
        x="experience_level",
        y="salary_in_usd",
        color="experience_level",
        labels={"salary_in_usd": "Gaji (USD)", "experience_level": "Level Pengalaman"}
    )
    st.plotly_chart(fig_box, use_container_width=True)

# Row 2 Chart & Raw Data
c3, c4 = st.columns([1, 1])

with c3:
    st.subheader("🏢 Proporsi Ukuran Perusahaan")
    size_map = {"S": "Small", "M": "Medium", "L": "Large"}
    filtered_df_copy = filtered_df.copy()
    filtered_df_copy["company_size_label"] = filtered_df_copy["company_size"].map(size_map)
    
    fig_pie = px.pie(
        filtered_df_copy,
        names="company_size_label",
        title="Distribusi Ukuran Perusahaan",
        hole=0.4
    )
    st.plotly_chart(fig_pie, use_container_width=True)

with c4:
    st.subheader("📋 Data Mentah")
    st.dataframe(filtered_df, use_container_width=True, height=300)