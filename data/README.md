# Dataset provenance and profile

## Selected dataset

- **Dataset:** *Air Quality Data in India* (daily city-level file, `city_day.csv`)
- **Original dataset page:** https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india
- **Original creator:** Rohan Rao
- **Retrieved file:** `city_day.csv` (downloaded from the public GitHub mirror at  
  https://github.com/neerajk9958971216-boop/Air-Quality-2015-2020/blob/b964005d48b9f0528b2ac1c61358c87887337878/city_day.csv)
- **Download URL:** https://raw.githubusercontent.com/neerajk9958971216-boop/Air-Quality-2015-2020/b964005d48b9f0528b2ac1c61358c87887337878/city_day.csv
- **File size observed at download:** 2,574,056 bytes (about 2.45 MiB)
- **License:** Consult the current Kaggle dataset page and its license before reuse or redistribution. The public mirror is a transport copy, not the original authorship or licensing authority.

The selected file is small enough for a standard 8 GB student laptop. The app reads one CSV; the analysis uses vectorized pandas operations and no machine-learning model.

## Fields in the source file

The CSV header observed at download is:

`City, Date, PM2.5, PM10, NO, NO2, NOx, NH3, CO, SO2, O3, Benzene, Toluene, Xylene, AQI, AQI_Bucket`

The report's generated `outputs/analysis_summary.json` records exact dimensions, source pandas dtypes, missing values, date range, city count, and post-cleaning memory use. Those are measured from the included file, not guessed from a listing.

Measured profile: 29,531 rows × 16 columns; 26 cities; dates 2015-01-01 through 2020-07-01. The cleaning pipeline removed no rows from this copy. There are 24,850 non-missing AQI values, 4,681 missing AQI cells, and no exact full-row duplicates. The maximum reported AQI is 2,049; 543 values are above 500 and are retained but identified as outside the standard AQI bands.

## Important limitations

1. `city_day.csv` is a daily **city-level** table. It has no monitoring station name/ID, station coordinates, or hourly timestamp. The project therefore does not perform station-level analysis.
2. The map uses approximate city-centre latitude/longitude coordinates maintained in `src/aqi_analysis.py`. A point is not a monitoring station or a spatially interpolated pollution surface.
3. This is a historical dataset. It should not be used to describe current conditions or make health decisions.
4. AQI and pollutant observations have missing values. Missing values are kept missing, never imputed with zero. Each statistic uses available values for the variable in question.
5. City means are influenced by each city's period and observation coverage. The ranked comparison requires at least 30 valid AQI observations, but this does not remove all coverage bias.
6. Outliers are flagged with the 1.5×IQR rule for review and retained in descriptive summaries; the rule alone is not evidence that a reading is erroneous.
7. Correlation is a pairwise-complete Pearson association and does not establish cause and effect.
