import tempfile
import unittest
from pathlib import Path

import pandas as pd

from src.aqi_analysis import analyze, aqi_category, load_and_clean, season_for_month

PROJECT_ROOT = Path(__file__).resolve().parents[1]


class AQIAnalysisTests(unittest.TestCase):
    def test_cpcb_category_boundaries(self):
        self.assertEqual(aqi_category(50), "Good")
        self.assertEqual(aqi_category(51), "Satisfactory")
        self.assertEqual(aqi_category(101), "Moderate")
        self.assertEqual(aqi_category(201), "Poor")
        self.assertEqual(aqi_category(301), "Very Poor")
        self.assertEqual(aqi_category(401), "Severe")
        self.assertEqual(aqi_category(501), "Above CPCB scale")
        self.assertIsNone(aqi_category(float("nan")))

    def test_season_mapping(self):
        self.assertEqual(season_for_month(12), "Winter")
        self.assertEqual(season_for_month(4), "Summer")
        self.assertEqual(season_for_month(7), "Monsoon")
        self.assertEqual(season_for_month(11), "Post-monsoon")
        with self.assertRaises(ValueError):
            season_for_month(13)

    def test_cleaning_preserves_missing_and_removes_duplicate(self):
        fixture = pd.DataFrame(
            [
                {"City": "  Delhi ", "Date": "2020-01-01", "AQI": 50, "PM2.5": None},
                {"City": "Delhi", "Date": "2020-01-01", "AQI": 50, "PM2.5": None},
                {"City": "Delhi", "Date": "2020-01-02", "AQI": -2, "PM2.5": 0},
            ]
        )
        with tempfile.TemporaryDirectory() as directory:
            path = Path(directory) / "fixture.csv"
            fixture.to_csv(path, index=False)
            clean, quality = load_and_clean(path)

        self.assertEqual(len(clean), 2)
        self.assertEqual(quality["source_duplicate_rows"], 0)
        self.assertEqual(quality["standardized_duplicate_rows_removed"], 1)
        self.assertEqual(quality["exact_duplicates_removed"], 1)
        self.assertEqual(clean.loc[0, "City"], "Delhi")
        self.assertTrue(pd.isna(clean.loc[0, "PM2.5"]))
        self.assertTrue(pd.isna(clean.loc[1, "AQI"]))
        self.assertEqual(clean.loc[1, "PM2.5"], 0)
        self.assertEqual(quality["negative_measurements_set_missing"]["AQI"], 1)

    def test_included_source_profile_and_findings(self):
        frame, quality = load_and_clean(PROJECT_ROOT / "data" / "city_day.csv")
        results = analyze(frame, quality)

        self.assertEqual(quality["source_shape"], [29531, 16])
        self.assertEqual(quality["city_count"], 26)
        self.assertEqual(quality["date_min"], "2015-01-01")
        self.assertEqual(quality["date_max"], "2020-07-01")
        self.assertEqual(quality["non_missing_aqi_above_500"], 543)
        self.assertAlmostEqual(
            results["aqi_descriptive_statistics"]["mean"], 166.464, places=3
        )
        self.assertEqual(results["correlations_with_aqi"][0]["variable_2"], "PM10")
        self.assertEqual(results["correlations_with_aqi"][0]["pair_count"], 17764)


if __name__ == "__main__":
    unittest.main()
