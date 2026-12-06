"""Interactive Streamlit dashboard for AQI Insight."""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parent
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))

from src.aqi_analysis import (  # noqa: E402
    AQI_COLUMN,
    CITY_COLUMN,
    CITY_COORDINATES,
    POLLUTANTS,
    SEASON_ORDER,
    analyze,
    load_and_clean,
)

st.set_page_config(
    page_title="AQI Insight | Indian City Air Quality",
    page_icon=":material/analytics:",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_data(show_spinner="Loading and validating the included dataset...")
def load_data() -> tuple[pd.DataFrame, dict]:
    return load_and_clean(ROOT / "data" / "city_day.csv")


frame, quality = load_data()
st.title("AQI Insight", icon=":material/analytics:")
st.subheader("An Interactive Dashboard for Air Quality Trends Across Indian Cities")
st.caption(
    "Descriptive analysis of daily city-level observations from India's 2015–2020 "
    "air-quality dataset. Values are not station-level measurements; map markers "
    "indicate approximate city centres."
)

with st.sidebar:
    st.header("Explore the data")
    all_cities = sorted(frame[CITY_COLUMN].dropna().unique().tolist())
    selected_cities = st.multiselect("Cities", all_cities, default=all_cities)
    date_min = frame["Date"].min().date()
    date_max = frame["Date"].max().date()
    selected_dates = st.slider(
        "Date range",
        min_value=date_min,
        max_value=date_max,
        value=(date_min, date_max),
        format="YYYY-MM-DD",
    )
    available_pollutants = [
        column for column in POLLUTANTS if column in frame.columns
    ]
    selected_pollutant = st.selectbox(
        "Pollutant for comparison", available_pollutants, index=0
    )
    st.caption("Blank values remain missing; they are excluded only from calculations that need them.")

filtered = frame[
    frame[CITY_COLUMN].isin(selected_cities)
    & frame["Date"].dt.date.between(selected_dates[0], selected_dates[1])
].copy()

if filtered.empty:
    st.warning("No observations match the selected city and date filters.")
    st.stop()

aqi_values = filtered[AQI_COLUMN].dropna()
aqi_average = aqi_values.mean()
coverage_cities = int(filtered.loc[filtered[AQI_COLUMN].notna(), CITY_COLUMN].nunique())
filtered_summary = analyze(filtered, quality)

overview_columns = st.columns(3)
overview_columns[0].metric("Daily city records", f"{len(filtered):,}", border=True)
overview_columns[1].metric("Cities with AQI", f"{coverage_cities:,}", border=True)
overview_columns[2].metric(
    "Mean reported AQI",
    "—" if pd.isna(aqi_average) else f"{aqi_average:.1f}",
    border=True,
)
major_pollutants = ["PM2.5", "PM10", "NO2", "SO2", "CO", "O3"]
for start in range(0, len(major_pollutants), 3):
    pollutant_columns = st.columns(3)
    for column, pollutant in zip(
        pollutant_columns, major_pollutants[start : start + 3]
    ):
        average = filtered[pollutant].mean()
        column.metric(
            f"Mean {pollutant}",
            "—" if pd.isna(average) else f"{average:.2f}",
            border=True,
        )

st.caption(
    f"Filtered period: {selected_dates[0]} to {selected_dates[1]} · "
    f"{len(aqi_values):,} non-missing AQI observations"
)

left, right = st.columns([1.55, 1])
with left:
    st.subheader("AQI trend")
    daily = (
        filtered.dropna(subset=[AQI_COLUMN])
        .groupby("Date", as_index=False)
        .agg(mean_aqi=(AQI_COLUMN, "mean"))
    )
    fig = px.line(
        daily,
        x="Date",
        y="mean_aqi",
        labels={"Date": "Date", "mean_aqi": "Mean reported AQI"},
        title="Daily mean AQI for selected cities",
    )
    fig.update_traces(line_color="#176B87", line_width=2)
    fig.update_layout(margin=dict(l=10, r=10, t=55, b=10), hovermode="x unified")
    st.plotly_chart(
        fig,
        width="stretch",
        alt="Daily mean reported AQI across the selected cities and date range",
    )
with right:
    st.subheader("City ranking")
    ranking = (
        filtered.groupby(CITY_COLUMN, as_index=False)
        .agg(mean_aqi=(AQI_COLUMN, "mean"), observations=(AQI_COLUMN, "count"))
        .query("observations >= 30")
        .sort_values("mean_aqi", ascending=True)
    )
    if ranking.empty:
        st.info("At least 30 non-missing AQI observations per city are required for ranking.")
    else:
        rank_fig = px.bar(
            ranking,
            x="mean_aqi",
            y=CITY_COLUMN,
            orientation="h",
            hover_data={"observations": True, "mean_aqi": ":.1f"},
            labels={CITY_COLUMN: "City", "mean_aqi": "Mean AQI"},
            title="Mean reported AQI, including values above 500",
            color="mean_aqi",
            color_continuous_scale="YlOrRd",
        )
        rank_fig.update_layout(margin=dict(l=10, r=10, t=55, b=10), coloraxis_showscale=False)
        st.plotly_chart(
            rank_fig,
            width="stretch",
            alt="City mean reported AQI ranking; values above 500 remain included",
        )

left, right = st.columns(2)
with left:
    st.subheader("Selected pollutant over time")
    pollutant_daily = (
        filtered.dropna(subset=[selected_pollutant])
        .groupby("Date", as_index=False)
        .agg(mean_value=(selected_pollutant, "mean"))
    )
    pollutant_fig = px.line(
        pollutant_daily,
        x="Date",
        y="mean_value",
        labels={"Date": "Date", "mean_value": f"Mean {selected_pollutant}"},
        title=f"Daily mean {selected_pollutant}",
    )
    pollutant_fig.update_traces(line_color="#E76F51")
    pollutant_fig.update_layout(margin=dict(l=10, r=10, t=55, b=10), hovermode="x unified")
    st.plotly_chart(
        pollutant_fig,
        width="stretch",
        alt=f"Daily mean {selected_pollutant} across selected cities and dates",
    )
with right:
    st.subheader("Seasonal AQI")
    seasonal = (
        filtered.groupby("Season", as_index=False, observed=False)
        .agg(mean_aqi=(AQI_COLUMN, "mean"), observations=(AQI_COLUMN, "count"))
    )
    seasonal["Season"] = pd.Categorical(seasonal["Season"], SEASON_ORDER, ordered=True)
    seasonal = seasonal.sort_values("Season")
    seasonal_fig = px.bar(
        seasonal,
        x="Season",
        y="mean_aqi",
        hover_data={"observations": True},
        labels={"Season": "Season", "mean_aqi": "Mean reported AQI"},
        title="Mean AQI by season",
        color="mean_aqi",
        color_continuous_scale="YlOrRd",
    )
    seasonal_fig.update_layout(margin=dict(l=10, r=10, t=55, b=10), coloraxis_showscale=False)
    st.plotly_chart(
        seasonal_fig,
        width="stretch",
        alt="Mean reported AQI by winter, summer, monsoon, and post-monsoon seasons",
    )

st.subheader("Yearly AQI trend")
yearly = (
    filtered.dropna(subset=[AQI_COLUMN])
    .groupby("Year", as_index=False)
    .agg(mean_aqi=(AQI_COLUMN, "mean"), observations=(AQI_COLUMN, "count"))
)
yearly["Year"] = yearly["Year"].astype(str)
yearly_fig = px.line(
    yearly,
    x="Year",
    y="mean_aqi",
    markers=True,
    hover_data={"observations": True},
    labels={"Year": "Year", "mean_aqi": "Mean reported AQI"},
    title="Mean reported AQI by year",
)
st.plotly_chart(
    yearly_fig,
    width="stretch",
    alt="Annual mean reported AQI across the selected cities and date range",
)

left, right = st.columns(2)
with left:
    st.subheader("Pollutant correlation")
    correlation_variables = [
        column for column in [AQI_COLUMN] + available_pollutants if column in filtered.columns
    ]
    correlation = filtered[correlation_variables].corr(min_periods=30)
    heatmap = go.Figure(
        data=go.Heatmap(
            z=correlation.values,
            x=correlation.columns,
            y=correlation.index,
            zmin=-1,
            zmax=1,
            zmid=0,
            colorscale="RdBu",
            colorbar_title="Pearson r",
            hovertemplate="%{y} vs %{x}<br>r=%{z:.2f}<extra></extra>",
        )
    )
    heatmap.update_layout(
        title="Pairwise complete observations (minimum 30)",
        margin=dict(l=10, r=10, t=55, b=10),
        height=510,
    )
    st.plotly_chart(
        heatmap,
        width="stretch",
        alt="Pairwise Pearson correlations between reported AQI and pollutants",
    )
with right:
    st.subheader("City air quality map")
    map_data = (
        filtered.groupby(CITY_COLUMN, as_index=False)
        .agg(mean_aqi=(AQI_COLUMN, "mean"), observations=(AQI_COLUMN, "count"))
    )
    map_data = map_data[map_data[CITY_COLUMN].isin(CITY_COORDINATES)].copy()
    map_data["latitude"] = map_data[CITY_COLUMN].map(lambda city: CITY_COORDINATES[city][0])
    map_data["longitude"] = map_data[CITY_COLUMN].map(lambda city: CITY_COORDINATES[city][1])
    map_data = map_data.dropna(subset=["mean_aqi"])
    if map_data.empty:
        st.info("No city with available coordinates and AQI is present in this selection.")
    else:
        map_fig = px.scatter_geo(
            map_data,
            lat="latitude",
            lon="longitude",
            color="mean_aqi",
            size="observations",
            hover_name=CITY_COLUMN,
            hover_data={"mean_aqi": ":.1f", "observations": True},
            color_continuous_scale="YlOrRd",
            scope="asia",
            projection="mercator",
            labels={"mean_aqi": "Mean AQI", "observations": "AQI days"},
            title="Approximate city-centre coordinates — not monitoring stations",
        )
        map_fig.update_geos(
            lataxis_range=[5, 37],
            lonaxis_range=[67, 99],
            showcountries=True,
            showcoastlines=True,
            countrycolor="#aab7bf",
            coastlinecolor="#aab7bf",
        )
        map_fig.update_layout(margin=dict(l=0, r=0, t=55, b=0), height=510)
        st.plotly_chart(
            map_fig,
            width="stretch",
            alt="City mean AQI at approximate city-centre coordinates, not monitoring stations",
        )

left, right = st.columns([1, 1])
with left:
    st.subheader("AQI category distribution")
    categories = (
        filtered["AQI_Category"].value_counts(dropna=True).rename_axis("Category")
        .reset_index(name="Observations")
    )
    category_fig = px.pie(
        categories,
        names="Category",
        values="Observations",
        hole=0.42,
        title="CPCB AQI bands (source AQI values)",
        color_discrete_sequence=px.colors.qualitative.Safe,
    )
    category_fig.update_layout(margin=dict(l=10, r=10, t=55, b=10))
    st.plotly_chart(
        category_fig,
        width="stretch",
        alt="Share of non-missing reported AQI observations in each calculated AQI category",
    )
with right:
    st.subheader("Data quality and interpretation")
    st.write(
        f"Source file contains **{quality['source_shape'][0]:,} rows** and "
        f"**{quality['source_shape'][1]} columns**. After exact-duplicate removal and "
        f"date/city validation, **{quality['cleaned_shape'][0]:,} rows** remain."
    )
    st.write(
        f"Missing AQI in source: **{quality['source_missing_values'].get('AQI', 0):,}**; "
        f"station identifier/coordinates: **not supplied**."
    )
    st.write(
        f"Reported AQI values above 500: **{quality['non_missing_aqi_above_500']:,}**. "
        "They remain in the reported-value city averages and are separated in the category chart."
    )
    st.write(
        "Averages omit missing values for the variable being summarized. Correlations use "
        "pairwise complete observations and are descriptive, not causal."
    )
    st.write(
        f"City ranking in this filtered view requires at least 30 non-missing AQI records "
        "per city to reduce unstable rankings."
    )

st.subheader("Key findings for the current filters")
with st.container(border=True):
    st.caption(
        "These descriptive findings update with the city and date filters. Reported AQI "
        "values above 500 remain included in averages."
    )
    city_results = filtered_summary["city_ranking"]
    if city_results:
        highest, lowest = city_results[0], city_results[-1]
        st.write(
            f"**City comparison:** {highest['City']} has the highest mean reported AQI "
            f"({highest['mean_aqi']:.1f}; n={highest['aqi_observations']}); "
            f"{lowest['City']} has the lowest ({lowest['mean_aqi']:.1f}; "
            f"n={lowest['aqi_observations']})."
        )
    else:
        st.write("No city has 30 non-missing AQI values in this filtered period.")

    seasonal_results = [
        result
        for result in filtered_summary["seasonal_aqi"]
        if result["mean_aqi"] is not None
    ]
    if seasonal_results:
        high_season = max(seasonal_results, key=lambda result: result["mean_aqi"])
        low_season = min(seasonal_results, key=lambda result: result["mean_aqi"])
        st.write(
            f"**Seasonal comparison:** {high_season['Season']} is highest "
            f"({high_season['mean_aqi']:.1f}); {low_season['Season']} is lowest "
            f"({low_season['mean_aqi']:.1f})."
        )

    pollutant_correlations = filtered_summary["correlations_with_aqi"]
    if pollutant_correlations and pollutant_correlations[0]["correlation"] is not None:
        strongest = pollutant_correlations[0]
        pollutant = (
            strongest["variable_2"]
            if strongest["variable_1"] == AQI_COLUMN
            else strongest["variable_1"]
        )
        st.write(
            f"**Strongest measured AQI correlation:** {pollutant} "
            f"(Pearson r={strongest['correlation']:.3f}, "
            f"n={strongest['pair_count']:,} paired records). This is an association, "
            "not a causal result."
        )

st.subheader("Current filtered data snapshot")
snapshot = filtered.groupby(CITY_COLUMN, as_index=False).agg(
    mean_aqi=(AQI_COLUMN, "mean"),
    aqi_observations=(AQI_COLUMN, "count"),
    mean_pm25=("PM2.5", "mean"),
    mean_pm10=("PM10", "mean"),
)
st.dataframe(
    snapshot.sort_values("mean_aqi", ascending=False),
    hide_index=True,
    alt="Filtered city-level AQI and particulate matter averages",
)
st.caption(
    "Source: Rohan Rao, *Air Quality Data in India* (Kaggle). "
    "Daily city-level records; historical period is limited by the source file."
)
