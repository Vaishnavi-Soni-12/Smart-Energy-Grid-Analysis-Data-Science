import datetime

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns
import streamlit as st

from src.analysis import clean_data, cleaning_summary, feature_engineering, load_data, rank_hours, transform


st.set_page_config(layout="wide", page_title="Smart Energy Grid Dashboard")

sns.set_theme(style="whitegrid", context="notebook")

PRIMARY = "#1D4E89"
SECONDARY = "#2A9D8F"
HIGHLIGHT = "#E76F51"
SOFT = "#A7C7E7"
HEATMAP_CMAP = "YlOrRd"


st.markdown(
    """
    <style>
    div[data-testid="stMetric"] {
        background: linear-gradient(180deg, #18202B 0%, #111827 100%);
        border: 1px solid rgba(167, 199, 231, 0.18);
        border-radius: 14px;
        padding: 16px 18px;
        box-shadow: 0 10px 24px rgba(0, 0, 0, 0.22);
        min-height: 108px;
    }
    div[data-testid="stMetricValue"] {
        font-size: 2rem;
        color: #F8FAFC;
        line-height: 1.2;
    }
    div[data-testid="stMetricLabel"] p {
        color: #CBD5E1;
        font-weight: 600;
        letter-spacing: 0.01em;
    }
    div[data-testid="stMetricDelta"] {
        color: #94A3B8;
    }
    div[data-testid="stMetric"] > label {
        color: #CBD5E1;
    }
    </style>
    """,
    unsafe_allow_html=True,
)

st.title("Smart Energy Grid Dashboard")
st.caption(
    "A professional overview of energy usage patterns, peak demand windows, voltage behavior, "
    "distribution shape, and anomaly signals."
)


@st.cache_data(show_spinner=False)
def load_prepared_data():
    raw = load_data("data/dataset.csv")
    prepared = feature_engineering(transform(clean_data(raw.copy())))
    return raw, prepared


def sample_for_plot(dataframe, max_points=50000):
    if len(dataframe) <= max_points:
        return dataframe
    return dataframe.sample(max_points, random_state=42).sort_index()


def format_hour_label(hour_value):
    return f"{int(hour_value):02d}:00"


def render_chart_description(title, what_it_shows, why_it_matters):
    st.header(title)
    st.markdown(f"**What this shows:** {what_it_shows}")
    st.caption(f"Why it matters: {why_it_matters}")


raw_df, df = load_prepared_data()

st.sidebar.header("Filters")
st.sidebar.caption("Use these controls to narrow the analysis window.")

hour = st.sidebar.slider("Filter Hour", 0, 23, (0, 23))


def _to_date_safe(value):
    if pd.isna(value):
        return datetime.date.today()
    if isinstance(value, datetime.date):
        return value
    try:
        return pd.to_datetime(value).to_pydatetime().date()
    except Exception:
        return datetime.date.today()


try:
    date_min = _to_date_safe(df.index.dropna().min())
    date_max = _to_date_safe(df.index.dropna().max())
except Exception:
    try:
        date_min = _to_date_safe(pd.to_datetime(raw_df["Date"]).min())
        date_max = _to_date_safe(pd.to_datetime(raw_df["Date"]).max())
    except Exception:
        date_min = datetime.date.today()
        date_max = datetime.date.today()

date_range = st.sidebar.date_input("Filter Date Range", (date_min, date_max))

df = df[(df["hour"] >= hour[0]) & (df["hour"] <= hour[1])]
if len(date_range) == 2:
    start_date, end_date = date_range
    df = df[(df.index.date >= start_date) & (df.index.date <= end_date)]

if df.empty:
    st.warning("No data is available for the current filter selection. Adjust the date range or hour window.")
    st.stop()

plot_df = sample_for_plot(df)

cs = cleaning_summary(df)
st.sidebar.markdown("**Data Cleaning Summary**")
st.sidebar.write(f"Rows before: {cs.get('rows_before', '-')}")
st.sidebar.write(f"Rows after: {cs.get('rows_after', '-')}")
st.sidebar.write(f"Rows removed: {cs.get('rows_removed', '-')}")
st.sidebar.write(f"Active rows in current view: {len(df):,}")

col1, col2, col3 = st.columns(3)
if "Global_active_power" in df.columns and df["Global_active_power"].notna().any():
    avg_power = f"{df['Global_active_power'].mean():.2f} kW"
    max_power = f"{df['Global_active_power'].max():.2f} kW"
else:
    avg_power = "N/A"
    max_power = "N/A"

anomalies_count = int(df[df.get("z_score", 0).abs() > 2].shape[0]) if "z_score" in df.columns else 0

col1.metric("Average Load", avg_power)
col2.metric("Peak Load", max_power)
col3.metric("Potential Anomalies", f"{anomalies_count:,}")

render_chart_description(
    "Ranking Analysis",
    "The five hours with the highest average energy consumption in the filtered data.",
    "This helps identify repeatable peak-demand periods for staffing, scheduling, and capacity planning.",
)

top_hours = rank_hours(df, top_n=5)
if not top_hours.empty:
    ranking_chart_col, ranking_table_col = st.columns([2, 1])

    ranking_series = top_hours.sort_values()
    ranking_labels = [format_hour_label(hour_value) for hour_value in ranking_series.index]

    with ranking_chart_col:
        fig, ax = plt.subplots(figsize=(9, 4.5))
        palette = sns.color_palette("Blues", len(ranking_series))
        ax.barh(ranking_labels, ranking_series.values, color=palette, edgecolor="none")
        ax.set_title("Top Hours by Average Consumption", fontsize=14, pad=14)
        ax.set_xlabel("Average global active power")
        ax.set_ylabel("Hour of day")
        ax.grid(axis="x", alpha=0.2)
        sns.despine(ax=ax, left=False, bottom=True)
        st.pyplot(fig, width="stretch")

    with ranking_table_col:
        ranking_df = top_hours.reset_index().rename(
            columns={"hour": "Hour", "Global_active_power": "Average Power"}
        )
        ranking_df["Hour"] = ranking_df["Hour"].map(format_hour_label)
        ranking_df["Average Power"] = ranking_df["Average Power"].map(lambda value: f"{value:.2f} kW")
        st.dataframe(ranking_df, hide_index=True, width="stretch")
else:
    st.warning("Ranking analysis is unavailable because the active power column is missing.")

render_chart_description(
    "1. Time Series",
    "Hourly average consumption across the selected time window, with a smoothed 24-hour trend line.",
    "Use this to separate short-lived spikes from sustained demand shifts.",
)
if "Global_active_power" in df.columns:
    hourly_power = df["Global_active_power"].resample("h").mean()
    rolling_power = hourly_power.rolling(window=24, min_periods=1).mean()

    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(hourly_power.index, hourly_power.values, color=PRIMARY, alpha=0.25, linewidth=1.2, label="Hourly average")
    ax.plot(rolling_power.index, rolling_power.values, color=SECONDARY, linewidth=2.4, label="24-hour trend")
    ax.fill_between(rolling_power.index, rolling_power.values, color=SECONDARY, alpha=0.08)
    ax.set_title("Energy Trend Over Time", fontsize=14, pad=14)
    ax.set_ylabel("Global active power")
    ax.set_xlabel("Time")
    ax.legend(frameon=False)
    ax.grid(alpha=0.2)
    sns.despine(ax=ax)
    st.pyplot(fig, width="stretch")
    st.caption("Look for periods where the dark trend line stays elevated, which suggests sustained heavy usage.")
else:
    st.warning("Global_active_power column not found - time series unavailable.")

render_chart_description(
    "2. Scatter Plot",
    "The relationship between voltage and power usage, based on a representative sample for readability.",
    "This helps reveal whether higher demand tends to coincide with voltage changes or operational instability.",
)
scatter_df = plot_df[["Voltage", "Global_active_power"]].dropna() if {"Voltage", "Global_active_power"}.issubset(plot_df.columns) else pd.DataFrame()
scatter_df = sample_for_plot(scatter_df, max_points=12000)
if not scatter_df.empty:
    fig, ax = plt.subplots(figsize=(9, 5))
    sns.scatterplot(
        data=scatter_df,
        x="Voltage",
        y="Global_active_power",
        ax=ax,
        color=PRIMARY,
        alpha=0.18,
        s=22,
        edgecolor=None,
    )
    sns.regplot(
        data=scatter_df,
        x="Voltage",
        y="Global_active_power",
        ax=ax,
        scatter=False,
        ci=None,
        color=HIGHLIGHT,
        line_kws={"linewidth": 2},
    )
    ax.set_title("Voltage vs Power Usage", fontsize=14, pad=14)
    ax.set_xlabel("Voltage")
    ax.set_ylabel("Global active power")
    ax.grid(alpha=0.2)
    sns.despine(ax=ax)
    st.pyplot(fig, width="stretch")
    st.caption("A tight diagonal pattern means the variables move together; a diffuse cloud suggests a weaker relationship.")
else:
    st.warning("Voltage or Global_active_power missing - scatter plot unavailable.")

render_chart_description(
    "3. Histogram",
    "The distribution of active power readings, including the overall shape and concentration of typical values.",
    "This is useful for spotting skew, heavy tails, and whether the system spends most of its time at low or high demand.",
)
if "Global_active_power" in plot_df.columns:
    histogram_series = plot_df["Global_active_power"].dropna()
    mean_power = histogram_series.mean()
    median_power = histogram_series.median()

    fig, ax = plt.subplots(figsize=(9, 4.8))
    sns.histplot(histogram_series, bins=40, kde=True, color=PRIMARY, ax=ax)
    ax.axvline(mean_power, color=HIGHLIGHT, linestyle="--", linewidth=2, label=f"Mean: {mean_power:.2f}")
    ax.axvline(median_power, color=SECONDARY, linestyle="-.", linewidth=2, label=f"Median: {median_power:.2f}")
    ax.set_title("Distribution of Power Consumption", fontsize=14, pad=14)
    ax.set_xlabel("Global active power")
    ax.set_ylabel("Frequency")
    ax.legend(frameon=False)
    ax.grid(alpha=0.15)
    sns.despine(ax=ax)
    st.pyplot(fig, width="stretch")
    st.caption("If the histogram leans strongly to one side, the system is spending disproportionate time in either low or high consumption states.")
else:
    st.warning("Global_active_power missing - histogram unavailable.")

render_chart_description(
    "4. Box Plot",
    "The spread of hourly consumption levels, showing median, quartiles, and typical range for each hour of the day.",
    "This view highlights which hours are consistently high and which ones are volatile or unstable.",
)
if "Global_active_power" in plot_df.columns and "hour" in plot_df.columns:
    hourly_summary = df.groupby("hour", as_index=False)["Global_active_power"].median()

    fig, ax = plt.subplots(figsize=(12, 5))
    sns.boxplot(
        data=plot_df,
        x="hour",
        y="Global_active_power",
        ax=ax,
        color=SOFT,
        showfliers=False,
        width=0.7,
    )
    sns.pointplot(
        data=hourly_summary,
        x="hour",
        y="Global_active_power",
        ax=ax,
        color=PRIMARY,
        markers="D",
        linestyles="-",
        errorbar=None,
    )
    ax.set_title("Hourly Consumption Distribution", fontsize=14, pad=14)
    ax.set_xlabel("Hour of day")
    ax.set_ylabel("Global active power")
    ax.grid(axis="y", alpha=0.15)
    sns.despine(ax=ax)
    st.pyplot(fig, width="stretch")
    st.caption("Taller boxes mean more variability. Higher median markers indicate hours that remain consistently demanding.")
else:
    st.warning("Required columns missing for box plot.")

render_chart_description(
    "5. Heatmap",
    "Average consumption intensity by hour of day and day of week.",
    "This makes recurring high-load periods easy to spot at a glance and is more useful operationally than scanning a raw table.",
)
if "Global_active_power" in df.columns:
    weekday_order = [
        "Monday",
        "Tuesday",
        "Wednesday",
        "Thursday",
        "Friday",
        "Saturday",
        "Sunday",
    ]
    heatmap_df = df[["Global_active_power"]].copy()
    heatmap_df["hour"] = df.index.hour
    heatmap_df["weekday"] = pd.Categorical(df.index.day_name(), categories=weekday_order, ordered=True)
    pivot = heatmap_df.pivot_table(
        values="Global_active_power",
        index="hour",
        columns="weekday",
        aggfunc="mean",
    ).reindex(columns=weekday_order)

    fig, ax = plt.subplots(figsize=(10, 6))
    sns.heatmap(
        pivot,
        cmap=HEATMAP_CMAP,
        linewidths=0.4,
        linecolor="white",
        cbar_kws={"label": "Average global active power"},
        ax=ax,
    )
    ax.set_title("Consumption Intensity by Hour and Weekday", fontsize=14, pad=14)
    ax.set_xlabel("Day of week")
    ax.set_ylabel("Hour of day")
    st.pyplot(fig, width="stretch")
    st.caption("Brighter cells mark repeated high-demand windows that deserve attention in planning or automation.")
else:
    st.warning("Required columns missing for heatmap.")

render_chart_description(
    "6. Correlation Matrix",
    "How strongly the numeric variables move together, shown as a clean matrix without unreadable cell numbers.",
    "Use this for feature screening: strong positive or negative blocks can indicate useful predictors or redundant fields.",
)
numeric_df = df.select_dtypes(include="number")
if not numeric_df.empty:
    corr = numeric_df.corr()
    mask = np.triu(np.ones_like(corr, dtype=bool))

    fig, ax = plt.subplots(figsize=(9, 7))
    sns.heatmap(
        corr,
        mask=mask,
        cmap="RdBu_r",
        center=0,
        vmin=-1,
        vmax=1,
        square=True,
        linewidths=0.5,
        cbar_kws={"label": "Correlation strength"},
        ax=ax,
    )
    ax.set_title("Correlation Matrix", fontsize=14, pad=14)
    st.pyplot(fig, width="stretch")
    st.caption("Darker reds and blues indicate stronger relationships. Blank upper cells are intentionally hidden to improve readability.")
else:
    st.warning("No numeric columns available for correlation matrix.")

render_chart_description(
    "7. Anomaly Detection",
    "The baseline hourly load trend, with red markers showing readings whose z-score exceeds the alert threshold.",
    "This surfaces unusual spikes that may deserve inspection, maintenance follow-up, or rule-based alerting.",
)
if "Global_active_power" in df.columns and "z_score" in df.columns:
    hourly_trend = df["Global_active_power"].resample("h").mean()
    anomaly_points = sample_for_plot(df[df["z_score"].abs() > 2], max_points=2500)

    fig, ax = plt.subplots(figsize=(12, 4.8))
    ax.plot(hourly_trend.index, hourly_trend.values, color=PRIMARY, linewidth=1.8, label="Hourly average")
    if not anomaly_points.empty:
        ax.scatter(
            anomaly_points.index,
            anomaly_points["Global_active_power"],
            color=HIGHLIGHT,
            s=28,
            alpha=0.6,
            label="Potential anomaly (|z| > 2)",
        )
    ax.set_title("Anomaly Overview", fontsize=14, pad=14)
    ax.set_xlabel("Time")
    ax.set_ylabel("Global active power")
    ax.legend(frameon=False)
    ax.grid(alpha=0.2)
    sns.despine(ax=ax)
    st.pyplot(fig, width="stretch")
    st.caption("Clusters of red points usually matter more than isolated ones, because they suggest repeated operational stress.")
else:
    st.warning("Global_active_power or z_score missing - anomaly plot unavailable.")
