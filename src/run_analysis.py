"""Command-line entry point for reproducible AQI Insight analysis."""

from pathlib import Path

from aqi_analysis import write_analysis_outputs

ROOT = Path(__file__).resolve().parents[1]


if __name__ == "__main__":
    results = write_analysis_outputs(
        ROOT / "data" / "city_day.csv",
        ROOT / "outputs",
        ROOT / "figures",
    )
    print(f"Analyzed {results['dataset']['cleaned_rows']:,} cleaned rows")
    print(f"Cities: {results['dataset']['city_count']}")
    print(f"Date coverage: {results['dataset']['date_min']} to {results['dataset']['date_max']}")
    print(f"Mean AQI: {results['aqi_descriptive_statistics']['mean']}")
