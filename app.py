import streamlit as st
import pandas as pd
import altair as alt

st.set_page_config(page_title="e-Wallet Adoption Dashboard", layout="wide", initial_sidebar_state="expanded")
st.title("💳 Malaysian e-Wallet Usage & Adoption Dashboard")
st.markdown("Interactive analysis of user preferences, spending habits, and satisfaction across digital payment platforms.")

@st.cache_data
def load_data():
    return pd.read_csv("cleaned_ewallet_data.csv")

df = load_data()

# Palet Warna Ungu (Purple Palette)
purple_palette = ["#4C1D95", "#6D28D9", "#8B5CF6", "#A78BFA", "#C4B5FD"]

# Sidebar Filters
st.sidebar.header("Filter Data")
selected_gender = st.sidebar.multiselect("Select Gender:", options=df["Gender"].unique(), default=df["Gender"].unique())
selected_role = st.sidebar.multiselect("Select Occupation / Role:", options=df["Role"].unique(), default=df["Role"].unique())
selected_app = st.sidebar.multiselect("Select Favorite e-Wallet App:", options=df["FavApp"].unique(), default=df["FavApp"].unique())

df_filtered = df[
    (df["Gender"].isin(selected_gender)) &
    (df["Role"].isin(selected_role)) &
    (df["FavApp"].isin(selected_app))
]

if df_filtered.empty:
    st.warning("No data matches your current filter selection.")
    st.stop()

# KPI Metrics
col1, col2, col3, col4 = st.columns(4)
col1.metric("Total Respondents", len(df_filtered))
col2.metric("Avg. Trust Score (1-5)", f"{df_filtered['Trust'].mean():.2f}")
col3.metric("Avg. Reliability Score (1-5)", f"{df_filtered['Reliable'].mean():.2f}")
col4.metric("Avg. Recommendation (1-5)", f"{df_filtered['Recommendation'].mean():.2f}")

st.divider()

row1_col1, row1_col2 = st.columns(2)

# Chart 1: Most Preferred e-Wallet Platforms
with row1_col1:
    st.subheader("1. Most Preferred e-Wallet Platforms")
    app_counts = df_filtered.groupby("FavApp").size().reset_index(name="Users")
    chart1 = alt.Chart(app_counts).mark_bar(cornerRadiusTopLeft=5, cornerRadiusTopRight=5).encode(
        x=alt.X("FavApp:N", sort="-y", title="e-Wallet Platform"),
        y=alt.Y("Users:Q", title="Number of Users"),
        color=alt.Color("FavApp:N", scale=alt.Scale(range=purple_palette), legend=None),
        tooltip=["FavApp", "Users"]
    ).properties(title="Number of Users by Favorite e-Wallet App", height=350)
    st.altair_chart(chart1, use_container_width=True)

# Chart 2: Usage Frequency (Donut Chart)
with row1_col2:
    st.subheader("2. Usage Frequency")
    freq_counts = df_filtered.groupby("HowOften").size().reset_index(name="Respondents")
    chart2 = alt.Chart(freq_counts).mark_arc(innerRadius=60).encode(
        theta=alt.Theta("Respondents:Q"),
        color=alt.Color("HowOften:N", scale=alt.Scale(range=["#5B21B6", "#8B5CF6", "#DDD6FE"]), title="Frequency"),
        tooltip=["HowOften", "Respondents"]
    ).properties(title="How Often Users Transact via e-Wallet", height=350)
    st.altair_chart(chart2, use_container_width=True)

row2_col1, row2_col2 = st.columns(2)

# Chart 3: Monthly Spending by Role
with row2_col1:
    st.subheader("3. Monthly Spending by Role")
    spend_role = df_filtered.groupby(["MonthlySpending", "Role"]).size().reset_index(name="Users")
    chart3 = alt.Chart(spend_role).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
        x=alt.X("MonthlySpending:N", title="Monthly Spending Range (RM)"),
        y=alt.Y("Users:Q", title="Number of Users"),
        color=alt.Color("Role:N", scale=alt.Scale(range=["#5B21B6", "#C084FC"]), title="Role"),
        xOffset="Role:N",
        tooltip=["MonthlySpending", "Role", "Users"]
    ).properties(title="Monthly e-Wallet Spending Distribution across Roles", height=350)
    st.altair_chart(chart3, use_container_width=True)

# Chart 4: Platform Ratings Comparison
with row2_col2:
    st.subheader("4. Platform Ratings Comparison")
    rating_df = df_filtered.groupby("FavApp")[["Trust", "Reliable", "Recommendation"]].mean().reset_index()
    rating_melted = rating_df.melt(id_vars="FavApp", var_name="Metric", value_name="Average_Score")
    chart4 = alt.Chart(rating_melted).mark_bar(cornerRadiusTopLeft=4, cornerRadiusTopRight=4).encode(
        x=alt.X("FavApp:N", title="e-Wallet Platform"),
        y=alt.Y("Average_Score:Q", scale=alt.Scale(domain=[0, 5]), title="Average Score (1-5)"),
        color=alt.Color("Metric:N", scale=alt.Scale(range=["#4C1D95", "#7C3AED", "#C4B5FD"]), title="Rating Category"),
        xOffset="Metric:N",
        tooltip=["FavApp", "Metric", alt.Tooltip("Average_Score:Q", format=".2f")]
    ).properties(title="Average User Ratings by e-Wallet App", height=350)
    st.altair_chart(chart4, use_container_width=True)

with st.expander("View Filtered Raw Data"):
    st.dataframe(df_filtered, use_container_width=True)
