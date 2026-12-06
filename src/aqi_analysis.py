"""Cleaning, descriptive analysis, and figure generation for AQI Insight."""

from __future__ import annotations

import json
import re
from pathlib import Path
from typing import Any

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import seaborn as sns

DATE_COLUMN = "Date"
CITY_COLUMN = "City"
AQI_COLUMN = "AQI"
POLLUTANTS = [
    "PM2.5",
    "PM10",
    "NO",
    "NO2",
    "NOx",
    "NH3",
    "CO",
    "SO2",
    "O3",
    "Benzene",
    "Toluene",
    "Xylene",
]
ANALYSIS_VARIABLES = [AQI_COLUMN] + POLLUTANTS
SEASON_ORDER = ["Winter", "Summer", "Monsoon", "Post-monsoon"]
MONTH_ORDER = list(range(1, 13))
MIN_CITY_OBSERVATIONS = 30

CITY_COORDINATES = {
    "Ahmedabad": (23.0225, 72.5714),
    "Aizawl": (23.7271, 92.7176),
    "Amaravati": (16.5062, 80.6480),
    "Amritsar": (31.6340, 74.8723),
    "Bengaluru": (12.9716, 77.5946),
    "Bhopal": (23.2599, 77.4126),
    "Brajrajnagar": (21.8167, 83.9167),
    "Chandigarh": (30.7333, 76.7794),
    "Chennai": (13.0827, 80.2707),
    "Coimbatore": (11.0168, 76.9558),
    "Delhi": (28.6139, 77.2090),
    "Ernakulam": (9.9816, 76.2999),
    "Gurugram": (28.4595, 77.0266),
    "Guwahati": (26.1445, 91.7362),
    "Hyderabad": (17.3850, 78.4867),
    "Jaipur": (26.9124, 75.7873),
    "Jorapokhar": (23.7556, 86.4125),
    "Kochi": (9.9312, 76.2673),
    "Kolkata": (22.5726, 88.3639),
    "Lucknow": (26.8467, 80.9462),
    "Mumbai": (19.0760, 72.8777),
    "Patna": (25.5941, 85.1376),
    "Shillong": (25.5788, 91.8933),
    "Talcher": (20.9497, 85.2335),
    "Thiruvananthapuram": (8.5241, 76.9366),
    "Visakhapatnam": (17.6868, 83.2185),
}
CITY_LABEL_OFFSETS = {
    "Delhi": (-18, 8),
    "Gurugram": (7, -13),
    "Ernakulam": (-34, -13),
    "Kochi": (8, 8),
    "Guwahati": (8, 7),
    "Shillong": (8, -11),
}


def _clean_city_name(value: Any) -> Any:
    if pd.isna(value):
        return pd.NA
    name = re.sub(r"\s+", " ", str(value)).strip()
    return name or pd.NA


def aqi_category(value: Any) -> str | None:
    """Map numeric AQI values to CPCB category bands; retain unknowns as missing."""
    if pd.isna(value):
        return None
    value = float(value)
    if value < 0:
        return None
    if value <= 50:
        return "Good"
    if value <= 100:
        return "Satisfactory"
    if value <= 200:
        return "Moderate"
    if value <= 300:
        return "Poor"
    if value <= 400:
        return "Very Poor"
    if value <= 500:
        return "Severe"
    return "Above CPCB scale"


def season_for_month(month: int) -> str:
    if month in (12, 1, 2):
        return "Winter"
    if month in (3, 4, 5):
        return "Summer"
    if month in (6, 7, 8, 9):
        return "Monsoon"
    if month in (10, 11):
        return "Post-monsoon"
    raise ValueError(f"Month must be between 1 and 12; got {month}")


def load_and_clean(path: str | Path) -> tuple[pd.DataFrame, dict[str, Any]]:
    """Load source rows, normalize fields, remove exact duplicates, and profile quality."""
    path = Path(path)
    raw = pd.read_csv(path, low_memory=False)
    raw_shape = [int(raw.shape[0]), int(raw.shape[1])]
    raw_types = {column: str(dtype) for column, dtype in raw.dtypes.items()}
    raw_missing = raw.isna().sum().astype(int).to_dict()
    duplicate_count = int(raw.duplicated().sum())
    frame = raw.drop_duplicates().copy()

    frame.columns = [str(column).strip() for column in frame.columns]
    required = {CITY_COLUMN, DATE_COLUMN, AQI_COLUMN}
    missing_columns = required.difference(frame.columns)
    if missing_columns:
        raise ValueError(f"Dataset is missing required columns: {sorted(missing_columns)}")

    frame[CITY_COLUMN] = frame[CITY_COLUMN].map(_clean_city_name).astype("string")
    frame[DATE_COLUMN] = pd.to_datetime(frame[DATE_COLUMN], errors="coerce")
    invalid_date_rows = int(frame[DATE_COLUMN].isna().sum())
    missing_city_rows = int(frame[CITY_COLUMN].isna().sum())
    frame = frame.dropna(subset=[CITY_COLUMN, DATE_COLUMN]).reset_index(drop=True)

    # Normalize inconsistent whitespace and case without merging distinct source cities.
    canonical_names = {
        str(value).casefold(): str(value)
        for value in frame[CITY_COLUMN].dropna().drop_duplicates().tolist()
    }
    frame[CITY_COLUMN] = frame[CITY_COLUMN].map(
        lambda value: canonical_names[str(value).casefold()]
    )

    numeric_columns = [column for column in ANALYSIS_VARIABLES if column in frame.columns]
    invalid_numeric_cells: dict[str, int] = {}
    invalid_negative_cells: dict[str, int] = {}
    for column in numeric_columns:
        converted = pd.to_numeric(frame[column], errors="coerce")
        invalid_numeric_cells[column] = int(
            (frame[column].notna() & converted.isna()).sum()
        )
        negative = converted < 0
        invalid_negative_cells[column] = int(negative.sum())
        frame[column] = converted.mask(negative)

    normalized_duplicate_count = int(frame.duplicated().sum())
    frame = frame.drop_duplicates().reset_index(drop=True)
    frame["Year"] = frame[DATE_COLUMN].dt.year.astype("int16")
    frame["Month"] = frame[DATE_COLUMN].dt.month.astype("int8")
    frame["MonthName"] = frame[DATE_COLUMN].dt.month_name()
    frame["Season"] = frame["Month"].map(season_for_month)
    frame["AQI_Category"] = frame[AQI_COLUMN].map(aqi_category).astype("string")

    outliers: dict[str, dict[str, int]] = {}
    for column in numeric_columns:
        values = frame[column].dropna()
        if values.empty:
            outliers[column] = {"low": 0, "high": 0}
            continue
        q1, q3 = values.quantile([0.25, 0.75])
        spread = q3 - q1
        lower, upper = q1 - 1.5 * spread, q3 + 1.5 * spread
        outliers[column] = {
            "low": int((values < lower).sum()),
            "high": int((values > upper).sum()),
        }

    quality = {
        "source_file": path.name,
        "source_bytes": int(path.stat().st_size),
        "source_shape": raw_shape,
        "source_dtypes": raw_types,
        "source_missing_values": raw_missing,
        "source_duplicate_rows": duplicate_count,
        "standardized_duplicate_rows_removed": normalized_duplicate_count,
        "exact_duplicates_removed": duplicate_count + normalized_duplicate_count,
        "invalid_date_rows_removed": invalid_date_rows,
        "missing_city_rows_removed": missing_city_rows,
        "invalid_numeric_cells_coerced": invalid_numeric_cells,
        "negative_measurements_set_missing": invalid_negative_cells,
        "cleaned_shape": [int(frame.shape[0]), int(frame.shape[1])],
        "cleaned_memory_bytes": int(frame.memory_usage(deep=True).sum()),
        "cleaned_missing_values": frame.isna().sum().astype(int).to_dict(),
        "cleaned_dtypes": {column: str(dtype) for column, dtype in frame.dtypes.items()},
        "potential_iqr_outliers_retained": outliers,
        "non_missing_aqi_above_500": int(frame[AQI_COLUMN].gt(500).sum()),
        "date_min": frame[DATE_COLUMN].min().strftime("%Y-%m-%d"),
        "date_max": frame[DATE_COLUMN].max().strftime("%Y-%m-%d"),
        "city_count": int(frame[CITY_COLUMN].nunique()),
        "cities": sorted(frame[CITY_COLUMN].dropna().unique().tolist()),
        "station_data_available": False,
    }
    return frame, quality


def _records(frame: pd.DataFrame, columns: list[str]) -> list[dict[str, Any]]:
    data = frame[columns].replace({np.nan: None}).to_dict(orient="records")
    for record in data:
        for key, value in record.items():
            if isinstance(value, np.generic):
                record[key] = value.item()
    return data


def analyze(frame: pd.DataFrame, quality: dict[str, Any]) -> dict[str, Any]:
    """Calculate actual descriptive results from cleaned daily city observations."""
    aqi = frame[AQI_COLUMN].dropna()
    description = aqi.describe()
    city_summary = (
        frame.groupby(CITY_COLUMN, as_index=False)
        .agg(
            mean_aqi=(AQI_COLUMN, "mean"),
            median_aqi=(AQI_COLUMN, "median"),
            std_aqi=(AQI_COLUMN, "std"),
            aqi_observations=(AQI_COLUMN, "count"),
        )
        .sort_values(["mean_aqi", CITY_COLUMN], ascending=[False, True])
    )
    eligible = city_summary[city_summary["aqi_observations"] >= MIN_CITY_OBSERVATIONS]
    ranked = eligible.sort_values(["mean_aqi", CITY_COLUMN], ascending=[False, True])
    within_scale = frame[frame[AQI_COLUMN].between(0, 500)]
    within_scale_city_summary = (
        within_scale.groupby(CITY_COLUMN, as_index=False)
        .agg(
            mean_aqi=(AQI_COLUMN, "mean"),
            median_aqi=(AQI_COLUMN, "median"),
            aqi_observations=(AQI_COLUMN, "count"),
        )
    )
    within_scale_ranked = within_scale_city_summary[
        within_scale_city_summary["aqi_observations"] >= MIN_CITY_OBSERVATIONS
    ].sort_values(["mean_aqi", CITY_COLUMN], ascending=[False, True])
    category_counts = (
        frame["AQI_Category"]
        .value_counts(dropna=True)
        .reindex(
            [
                "Good",
                "Satisfactory",
                "Moderate",
                "Poor",
                "Very Poor",
                "Severe",
                "Above CPCB scale",
            ],
            fill_value=0,
        )
        .rename_axis("category")
        .reset_index(name="observations")
    )
    category_counts["percentage"] = (
        category_counts["observations"] / max(1, int(category_counts["observations"].sum())) * 100
    )

    month_summary = (
        frame.groupby("Month", as_index=False)
        .agg(mean_aqi=(AQI_COLUMN, "mean"), observations=(AQI_COLUMN, "count"))
        .sort_values("Month")
    )
    month_summary["month_name"] = month_summary["Month"].map(
        lambda month: pd.Timestamp(2000, int(month), 1).strftime("%b")
    )
    season_summary = (
        frame.groupby("Season", as_index=False, observed=False)
        .agg(mean_aqi=(AQI_COLUMN, "mean"), observations=(AQI_COLUMN, "count"))
    )
    season_summary["Season"] = pd.Categorical(
        season_summary["Season"], categories=SEASON_ORDER, ordered=True
    )
    season_summary = season_summary.sort_values("Season")
    year_summary = (
        frame.groupby("Year", as_index=False)
        .agg(mean_aqi=(AQI_COLUMN, "mean"), observations=(AQI_COLUMN, "count"))
        .sort_values("Year")
    )
    pollutant_means = {
        column: _number(frame[column].mean())
        for column in POLLUTANTS
        if column in frame.columns
    }
    correlation = frame[[column for column in ANALYSIS_VARIABLES if column in frame]].corr(
        min_periods=30
    )
    correlation_records = [
        {
            "variable_1": str(first),
            "variable_2": str(second),
            "correlation": _number(correlation.loc[first, second]),
            "pair_count": int(frame[[first, second]].dropna().shape[0]),
        }
        for first in correlation.columns
        for second in correlation.columns
        if first < second
    ]
    correlations_with_aqi = [
        record
        for record in correlation_records
        if record["variable_1"] == AQI_COLUMN or record["variable_2"] == AQI_COLUMN
    ]
    correlations_with_aqi.sort(
        key=lambda item: abs(item["correlation"])
        if item["correlation"] is not None
        else -1,
        reverse=True,
    )

    return {
        "dataset": {
            "source_file": quality["source_file"],
            "source_bytes": quality["source_bytes"],
            "source_rows": quality["source_shape"][0],
            "source_columns": quality["source_shape"][1],
            "cleaned_rows": quality["cleaned_shape"][0],
            "cleaned_columns_including_features": quality["cleaned_shape"][1],
            "cleaned_memory_bytes": quality["cleaned_memory_bytes"],
            "city_count": quality["city_count"],
            "date_min": quality["date_min"],
            "date_max": quality["date_max"],
            "cities": quality["cities"],
            "source_dtypes": quality["source_dtypes"],
            "source_missing_values": quality["source_missing_values"],
            "aqi_above_500_count": quality["non_missing_aqi_above_500"],
            "aqi_above_500_percentage": _number(
                quality["non_missing_aqi_above_500"] / max(1, int(aqi.count())) * 100
            ),
            "aqi_mean_within_0_500": _number(within_scale[AQI_COLUMN].mean()),
        },
        "data_quality": quality,
        "aqi_descriptive_statistics": {
            "count": int(description.get("count", 0)),
            "mean": _number(description.get("mean")),
            "median": _number(aqi.median()),
            "std": _number(aqi.std()),
            "minimum": _number(aqi.min()),
            "maximum": _number(aqi.max()),
        },
        "city_ranking_min_observations": MIN_CITY_OBSERVATIONS,
        "city_ranking": _records(ranked, [CITY_COLUMN, "mean_aqi", "median_aqi", "std_aqi", "aqi_observations"]),
        "city_ranking_within_0_500": _records(
            within_scale_ranked,
            [CITY_COLUMN, "mean_aqi", "median_aqi", "aqi_observations"],
        ),
        "city_summary_all": _records(city_summary, [CITY_COLUMN, "mean_aqi", "median_aqi", "std_aqi", "aqi_observations"]),
        "aqi_category_distribution": _records(category_counts, ["category", "observations", "percentage"]),
        "monthly_aqi": _records(month_summary, ["Month", "month_name", "mean_aqi", "observations"]),
        "seasonal_aqi": _records(season_summary, ["Season", "mean_aqi", "observations"]),
        "yearly_aqi": _records(year_summary, ["Year", "mean_aqi", "observations"]),
        "pollutant_means": pollutant_means,
        "correlations_minimum_pair_count": 30,
        "correlations": correlation_records,
        "correlations_with_aqi": correlations_with_aqi,
        "interpretation_note": (
            "Descriptive associations only; Pearson correlation does not establish causation. "
            "Each correlation uses pairwise complete values and requires at least 30 pairs."
        ),
    }


def _number(value: Any) -> float | None:
    if value is None or pd.isna(value):
        return None
    return round(float(value), 3)


def make_figures(frame: pd.DataFrame, output_dir: str | Path) -> list[str]:
    """Create reproducible static figures from the cleaned dataset."""
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    sns.set_theme(style="whitegrid", context="notebook")
    generated: list[str] = []

    def save(name: str) -> None:
        path = output_dir / name
        plt.tight_layout()
        plt.savefig(path, dpi=160, bbox_inches="tight")
        plt.close()
        generated.append(str(path))

    daily = frame.dropna(subset=[AQI_COLUMN]).groupby(DATE_COLUMN)[AQI_COLUMN].mean()
    plt.figure(figsize=(11, 4.8))
    plt.plot(daily.index, daily.values, linewidth=1.2, color="#176B87", alpha=0.75)
    plt.plot(daily.index, daily.rolling(30, min_periods=10).mean(), color="#E76F51", linewidth=2, label="30-observation rolling mean")
    plt.title("Daily mean reported AQI across cities")
    plt.xlabel("Date")
    plt.ylabel("Mean AQI")
    plt.legend()
    save("aqi_daily_trend.png")

    city_means = (
        frame.groupby(CITY_COLUMN)[AQI_COLUMN]
        .agg(["mean", "count"])
        .query("count >= @MIN_CITY_OBSERVATIONS")
        .sort_values("mean")
    )
    plt.figure(figsize=(9, max(5, len(city_means) * 0.28)))
    sns.barplot(data=city_means.reset_index(), x="mean", y=CITY_COLUMN, color="#2A9D8F")
    plt.title(f"Mean AQI by city (at least {MIN_CITY_OBSERVATIONS} reported AQI observations)")
    plt.xlabel("Mean reported AQI")
    plt.ylabel("City")
    save("city_mean_aqi.png")

    monthly = frame.groupby("Month")[AQI_COLUMN].mean().reindex(MONTH_ORDER)
    plt.figure(figsize=(9, 4.5))
    sns.lineplot(x=[pd.Timestamp(2000, month, 1).strftime("%b") for month in MONTH_ORDER], y=monthly.values, marker="o", color="#E76F51")
    plt.title("Mean AQI by calendar month (all available years)")
    plt.xlabel("Month")
    plt.ylabel("Mean reported AQI")
    save("monthly_aqi.png")

    seasonal = frame.groupby("Season", observed=False)[AQI_COLUMN].mean().reindex(SEASON_ORDER)
    plt.figure(figsize=(8, 4.5))
    sns.barplot(x=seasonal.index, y=seasonal.values, color="#457B9D")
    plt.title("Mean AQI by meteorological season")
    plt.xlabel("Season")
    plt.ylabel("Mean reported AQI")
    save("seasonal_aqi.png")

    yearly = frame.groupby("Year")[AQI_COLUMN].mean().sort_index()
    plt.figure(figsize=(8, 4.5))
    sns.lineplot(x=yearly.index.astype(str), y=yearly.values, marker="o", color="#176B87")
    plt.title("Mean AQI by year")
    plt.xlabel("Year")
    plt.ylabel("Mean reported AQI")
    save("yearly_aqi.png")

    plt.figure(figsize=(8, 4.5))
    category_order = ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe", "Above CPCB scale"]
    sns.countplot(data=frame, x="AQI_Category", order=category_order, color="#F4A261")
    plt.title("Distribution of reported AQI categories")
    plt.xlabel("AQI category")
    plt.ylabel("Daily city observations")
    plt.xticks(rotation=25, ha="right")
    save("aqi_categories.png")

    numeric = frame[[column for column in ANALYSIS_VARIABLES if column in frame.columns]]
    correlation = numeric.corr(min_periods=30)
    plt.figure(figsize=(11, 8))
    sns.heatmap(correlation, cmap="vlag", center=0, vmin=-1, vmax=1, annot=True, fmt=".2f", square=True)
    plt.title("Pearson correlation of reported AQI and pollutants")
    save("pollutant_correlation.png")

    city_aqi = frame.groupby(CITY_COLUMN)[AQI_COLUMN].mean().dropna()
    city_aqi = city_aqi[city_aqi.index.isin(CITY_COORDINATES)]
    plt.figure(figsize=(8, 7))
    map_points = [
        (city, float(value), CITY_COORDINATES[city][0], CITY_COORDINATES[city][1])
        for city, value in city_aqi.items()
    ]
    if map_points:
        names, values, latitudes, longitudes = zip(*map_points)
        points = plt.scatter(
            longitudes,
            latitudes,
            s=[30 + min(value, 400) * 0.45 for value in values],
            c=values,
            cmap="YlOrRd",
            vmin=0,
            vmax=max(400, max(values)),
            edgecolors="#333333",
            linewidths=0.4,
        )
        for city, latitude, longitude in zip(names, latitudes, longitudes):
            offset = CITY_LABEL_OFFSETS.get(city, (3, 3))
            plt.annotate(
                city,
                (longitude, latitude),
                xytext=offset,
                textcoords="offset points",
                fontsize=7,
            )
        plt.colorbar(points, label="Mean reported AQI")
    plt.xlim(67, 98)
    plt.ylim(6, 36)
    plt.xlabel("Longitude (degrees east)")
    plt.ylabel("Latitude (degrees north)")
    plt.title("City AQI coordinate plot (approximate city centres)")
    save("city_aqi_map.png")

    fig = plt.figure(figsize=(14, 8.5))
    grid = fig.add_gridspec(3, 4, height_ratios=[0.7, 1.35, 1.35])
    fig.suptitle(
        "AQI Insight | Dashboard preview (source-data summaries)",
        x=0.04,
        ha="left",
        fontsize=17,
        fontweight="bold",
        color="#17324D",
    )
    aqi_count = int(frame[AQI_COLUMN].count())
    kpis = [
        ("City-day rows", f"{len(frame):,}"),
        ("Cities", f"{frame[CITY_COLUMN].nunique():,}"),
        ("Mean reported AQI", f"{frame[AQI_COLUMN].mean():.1f}"),
        ("AQI observations", f"{aqi_count:,}"),
    ]
    for column, (label, value) in enumerate(kpis):
        ax = fig.add_subplot(grid[0, column])
        ax.set_axis_off()
        ax.text(
            0.05,
            0.5,
            f"{label}\n{value}",
            transform=ax.transAxes,
            va="center",
            fontsize=12,
            color="#17324D",
            bbox=dict(boxstyle="round,pad=0.7", facecolor="#EEF5F8", edgecolor="#C6D9E1"),
        )

    trend_ax = fig.add_subplot(grid[1, :2])
    trend_ax.plot(daily.index, daily.values, color="#176B87", linewidth=1.1)
    trend_ax.set_title("Daily mean AQI")
    trend_ax.set_ylabel("AQI")
    trend_ax.set_xlabel("Date")

    city_ax = fig.add_subplot(grid[1, 2:])
    top_cities = (
        frame.groupby(CITY_COLUMN)[AQI_COLUMN]
        .agg(["mean", "count"])
        .query("count >= @MIN_CITY_OBSERVATIONS")
        .nlargest(8, "mean")
        .sort_values("mean")
    )
    city_ax.barh(top_cities.index, top_cities["mean"], color="#E76F51")
    city_ax.set_title("Highest city mean AQI")
    city_ax.set_xlabel("Mean AQI")

    category_ax = fig.add_subplot(grid[2, :2])
    dashboard_categories = frame["AQI_Category"].value_counts().reindex(
        ["Good", "Satisfactory", "Moderate", "Poor", "Very Poor", "Severe", "Above CPCB scale"],
        fill_value=0,
    )
    category_ax.bar(
        dashboard_categories.index,
        dashboard_categories.values,
        color="#457B9D",
    )
    category_ax.set_title("AQI category counts")
    category_ax.set_ylabel("City-day observations")
    category_ax.tick_params(axis="x", labelrotation=25)

    season_ax = fig.add_subplot(grid[2, 2:])
    season_ax.bar(seasonal.index, seasonal.values, color="#2A9D8F")
    season_ax.set_title("Mean AQI by season")
    season_ax.set_ylabel("Mean AQI")
    season_ax.tick_params(axis="x", labelrotation=15)
    fig.tight_layout(rect=(0, 0, 1, 0.95))
    mockup_path = output_dir / "dashboard_mockup.png"
    fig.savefig(mockup_path, dpi=160, bbox_inches="tight")
    plt.close(fig)
    generated.append(str(mockup_path))
    return generated


def write_analysis_outputs(
    data_path: str | Path,
    output_dir: str | Path,
    figure_dir: str | Path,
) -> dict[str, Any]:
    frame, quality = load_and_clean(data_path)
    summary = analyze(frame, quality)
    output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)
    (output_dir / "analysis_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    summary["generated_figures"] = make_figures(frame, figure_dir)
    (output_dir / "analysis_summary.json").write_text(
        json.dumps(summary, indent=2, ensure_ascii=False), encoding="utf-8"
    )
    frame.to_csv(output_dir / "cleaned_city_day.csv", index=False, date_format="%Y-%m-%d")
    return summary
