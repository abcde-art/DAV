# AQI Insight
## An Interactive Dashboard for Air Quality Trends Across Indian Cities

### A Data Analytics AAT Mini-Project Report

**Submitted by:**  
1. `[Student 1 name]` — `[Register/Roll number]`  
2. `[Student 2 name]` — `[Register/Roll number]`

**Department:** `[Department name]`  
**Institution:** `[College/University name]`  
**Course / subject:** `[Course and subject code]`  
**Project guide:** `[Faculty name and designation]`  
**Academic year:** `[Academic year]`  
**Submission date:** `[Date]`

> Replace bracketed fields before submission. The report's data profile and findings are generated from `data/city_day.csv` by `src/run_analysis.py`; refresh them with the documented command if the data file changes.

---

## Certificate

This is to certify that the mini-project titled **“AQI Insight: An Interactive Dashboard for Air Quality Trends Across Indian Cities”** is submitted by `[Student 1]` and `[Student 2]` of `[programme/class]` to `[institution]` as part of the requirements for `[course/subject]` during `[academic year]`.

**Project guide:** ____________________  
**Head of Department:** ____________________  
**Date:** ____________________

## Student declaration

We declare that this project was prepared for the stated academic purpose. The dataset, software libraries, methods, and limitations are acknowledged in this report. Findings are calculated from the included source data; no unobserved values or institution details have been invented.

**Student 1 signature:** ____________________  
**Student 2 signature:** ____________________

## Acknowledgement

We thank `[guide/faculty/institution]` for academic guidance. We acknowledge Rohan Rao for publishing the *Air Quality Data in India* dataset on Kaggle and the maintainers of the cited public mirror used to retrieve the CSV. We also acknowledge the developers and documentation communities of Python, pandas, NumPy, Matplotlib, Seaborn, Plotly, Streamlit, and python-pptx.

## Table of contents

1. Abstract
2. Chapter 1 — Introduction
3. Chapter 2 — Dataset and data description
4. Chapter 3 — Methodology and system workflow
5. Chapter 4 — Data preprocessing and quality
6. Chapter 5 — Analytics and visualization
7. Chapter 6 — Implementation and dashboard
8. Chapter 7 — Results and discussion
9. Chapter 8 — Conclusion, limitations, and future work
10. References
11. Appendix A — Reproduction steps
12. Appendix B — Presentation and dashboard demonstration

## List of tables

- Table 1. Source dataset fields and meaning
- Table 2. Source and cleaned data profile
- Table 3. Preprocessing decisions
- Table 4. AQI category bands used in this project
- Table 5. Technology stack
- Table 6. Main dashboard components
- Table 7. Measured descriptive findings
- Table 8. Annual AQI summaries

## List of figures

- Figure 1. Project workflow
- Figure 2. Daily AQI trend
- Figure 3. City mean AQI comparison
- Figure 4. Monthly AQI pattern
- Figure 5. Seasonal AQI comparison
- Figure 6. Yearly AQI trend
- Figure 7. AQI category distribution
- Figure 8. Pollutant correlation heatmap
- Figure 9. City-centre coordinate plot (approximate, not station locations)
- Figure 10. Static dashboard preview from source-data summaries

---

## Abstract

This project presents a reproducible data analytics workflow and interactive dashboard for exploring historical air quality observations across Indian cities. The project uses the daily city-level `city_day.csv` from Rohan Rao's *Air Quality Data in India* dataset. The file contains city, date, reported AQI, an AQI bucket, and pollutant measurements including PM2.5, PM10, NO2, SO2, CO, and O3. Data preparation includes type conversion, date feature extraction, exact duplicate removal, city-name whitespace normalization, invalid negative measurement handling, missing-value profiling, and IQR-based outlier flagging without automatic removal. The analysis calculates descriptive statistics, city averages, AQI category frequencies, yearly/monthly/seasonal patterns, and pairwise Pearson correlations. A Streamlit application provides city and date filters, pollutant selection, KPI cards, trends, rankings, a correlation heatmap, and an approximate city map. The source is daily city-level data and does not identify individual monitoring stations; therefore, no station-level or causal conclusion is made. Exact sample dimensions and measured results are reported in Chapters 2 and 7 from the included CSV.

**Keywords:** Air Quality Index, India, data analytics, pandas, Streamlit, exploratory data analysis, visualization

## Chapter 1 — Introduction

### 1.1 Background

Air pollution is monitored using multiple pollutant measurements. AQI summarizes air quality into a numerical scale and public-facing categories. A time series can help describe how reported air quality differs by place and time. Data analysis is useful for organizing raw observations, checking their quality, summarizing trends, and communicating patterns with charts.

This project studies a historical collection of daily air-quality observations for Indian cities. It combines a transparent Python analysis pipeline with a local dashboard so that a user can explore an overall view or filter to selected cities and dates.

### 1.2 Problem statement

Air-quality readings are spread across dates, cities, and pollutant variables. Without cleaning and summarization, it is difficult to compare reported AQI, identify broad seasonal patterns, inspect missingness, or examine relationships between pollutants. The project addresses this by building a reproducible analytics workflow and interactive presentation of the included data, while making source limitations clear.

### 1.3 Aim

To analyze historical daily AQI and pollutant observations across Indian cities and present descriptive findings through a locally runnable interactive dashboard.

### 1.4 Objectives

1. Profile the dataset dimensions, types, date coverage, cities, and missing values.
2. Clean dates, city labels, duplicate rows, and invalid negative measurements without replacing missing readings by zero.
3. Calculate descriptive statistics and compare city AQI averages with a minimum observation threshold.
4. Examine yearly, monthly, and seasonal variations.
5. Compare AQI and pollutant values and calculate pairwise correlations.
6. Visualize AQI categories and city patterns using clear charts.
7. Build an interactive Streamlit dashboard with filters and data-quality context.
8. Document limitations and provide commands to reproduce the analysis.

### 1.5 Scope

The analysis is limited to the rows and columns in the cited `city_day.csv`. It is descriptive, not predictive. The project does not claim that air pollution causes a measured health outcome, and it does not represent live air quality.

## Chapter 2 — Dataset and data description

### 2.1 Source and selection

The selected dataset is *Air Quality Data in India*, published by Rohan Rao on Kaggle. The project uses only `city_day.csv`, downloaded from a public GitHub mirror whose pinned commit and direct URL are recorded in [the dataset provenance file](../data/README.md). The mirror is cited for retrieval; Kaggle remains the original dataset page. Before reuse or redistribution, users should check the current Kaggle license and terms.

The downloaded file size was **2,574,056 bytes (about 2.45 MiB)**, below the requested 5–50 MB preference but still adequate for the target analyses. The dataset is small and the project performs vectorized pandas operations, so it is suitable for a typical 8 GB RAM laptop.

### 2.2 Fields

**Table 1. Source dataset fields**

| Field | Description |
|---|---|
| City | City label associated with the daily record |
| Date | Observation date |
| PM2.5, PM10 | Particulate matter measures |
| NO, NO2, NOx, NH3 | Nitrogen-related and ammonia pollutant measures |
| CO, SO2, O3 | Carbon monoxide, sulfur dioxide, and ozone measures |
| Benzene, Toluene, Xylene | Additional pollutant measures |
| AQI | Reported numerical Air Quality Index |
| AQI_Bucket | Dataset-provided AQI category label |

The source header was verified from the downloaded CSV. Exact source data types are recorded in the generated analysis output because pandas' inferred types depend on the actual values.

### 2.3 Measured profile

**Table 2. Source and cleaned data profile**

| Measure | Observed value |
|---|---|
| Source CSV size | 2,574,056 bytes |
| Source rows × columns | 29,531 × 16 |
| Cleaned rows | 29,531 |
| Distinct cities after normalization | 26 |
| Date coverage | 2015-01-01 to 2020-07-01 |
| Cleaned DataFrame memory (including derived fields) | 11,656,067 bytes (11.12 MiB) |
| Exact duplicate rows removed | 0 |
| Source missing AQI values | 4,681 |
| Station identifier present | No |
| Time resolution | Daily |

### 2.3.1 Inferred source data types

| Source field(s) | Inferred type |
|---|---|
| City, Date, AQI_Bucket | `object` |
| PM2.5, PM10, NO, NO2, NOx, NH3, CO, SO2, O3, Benzene, Toluene, Xylene, AQI | `float64` |

`Date` is parsed to datetime by the cleaning pipeline. All types above are pandas-inferred from the included CSV.

### 2.3.2 Source missing values

| Field | Missing cells | Field | Missing cells |
|---|---:|---|---:|
| City | 0 | Date | 0 |
| PM2.5 | 4,598 | PM10 | 11,140 |
| NO | 3,582 | NO2 | 3,585 |
| NOx | 4,185 | NH3 | 10,328 |
| CO | 2,059 | SO2 | 3,854 |
| O3 | 4,022 | Benzene | 5,623 |
| Toluene | 8,041 | Xylene | 18,109 |
| AQI | 4,681 | AQI_Bucket | 4,681 |

### 2.4 Dataset limitations

- It has city-day observations, not station measurements. There is no station identifier, station location, or hourly timestamp.
- Approximate city-centre coordinates are added only for map display; they are not source station coordinates.
- The dataset is historical; results do not describe present-day conditions.
- Missing pollutant readings can make different summary values use different sample sizes.
- City means may be affected by unequal time coverage and measurement availability.
- Reported AQI includes 543 values above 500 (2.185% of non-missing AQI). These are retained and labeled separately rather than silently discarded; they affect averages, especially for cities where they are concentrated.
- This is a Kaggle dataset republished by a public mirror. Check the current Kaggle license and reuse terms before redistribution.

For all source columns and inferred types, see `outputs/analysis_summary.json` → `dataset.source_dtypes`. Per-column null counts are also recorded there.

## Chapter 3 — Methodology and system workflow

### 3.1 Workflow

**Figure 1. Project workflow**

```text
Kaggle dataset (city_day.csv)
          ↓
Local CSV load and source profile
          ↓
Cleaning: dates, city labels, duplicates, invalid negatives, missingness
          ↓
Feature extraction: year, month, season, AQI category
          ↓
Descriptive summaries, rankings, trends, and correlations
          ↓
Static figures + JSON results + cleaned CSV
          ↓
Interactive Streamlit dashboard and academic report
```

### 3.2 Research questions

1. Which cities have the highest and lowest mean reported AQI among cities with adequate observations?
2. How do reported AQI values vary by year, calendar month, and meteorological season?
3. How are observed AQI values distributed across CPCB AQI bands?
4. Which available pollutants show the strongest pairwise linear association with AQI?
5. How much missing data and potential outlier data should users consider when interpreting these results?

### 3.3 Tools

**Table 5. Technology stack**

| Technology | Purpose |
|---|---|
| Python | Reproducible project code |
| pandas | CSV handling, cleaning, grouping, and summary tables |
| NumPy | Numeric operations and missing-value handling |
| Matplotlib and Seaborn | Static figures and correlation heatmap |
| Plotly | Interactive dashboard charts and geographic points |
| Streamlit | Local web dashboard and interactive controls |
| python-pptx | Reproducibly generate the editable presentation deck |
| VS Code / terminal | Development, execution, and demonstration |

### 3.4 Seasonal definition

For a simple India-focused descriptive comparison, months are grouped as Winter (December–February), Summer (March–May), Monsoon (June–September), and Post-monsoon (October–November). These are analysis bins and do not claim that monsoon onset or duration is identical across all regions.

## Chapter 4 — Data preprocessing and quality

**Table 3. Preprocessing decisions**

| Step | Implementation | Reason |
|---|---|---|
| Missingness profile | Count null values by source column | Shows completeness before analysis |
| Exact duplicate removal | Remove exact duplicate rows; report count | Prevents identical records being counted twice |
| Date conversion | Parse `Date` to datetime; remove rows where date cannot be parsed | Enables chronological grouping and time filters |
| City normalization | Trim and collapse whitespace; reconcile case only | Fixes formatting inconsistencies without guessing city equivalences |
| Numeric conversion | Convert AQI and pollutant fields to numeric | Makes numeric summaries reliable |
| Invalid negative readings | Set negative AQI/pollutant values to missing and record counts | Negative concentrations and AQI are not meaningful in this context |
| Missing values | Preserve nulls; use available observations per calculation | Zero is a real measurement and is not a valid general imputation |
| Date features | Derive year, month, month name, and season | Supports temporal comparison |
| AQI category | Derive category from numeric AQI using category bands | Enables consistent category distribution analysis |
| Outlier screening | Flag values beyond 1.5×IQR; retain and report them | Extreme values may be genuine; the rule alone cannot justify deletion |
| Station records | No station reconciliation is performed | Source has no station field |
| City aggregation | Aggregate daily rows by city/date or requested time grouping | Matches the source's city-level granularity |

### 4.1 AQI categories

**Table 4. Numeric AQI category bands used**

| Range | Category |
|---:|---|
| 0–50 | Good |
| 51–100 | Satisfactory |
| 101–200 | Moderate |
| 201–300 | Poor |
| 301–400 | Very Poor |
| 401–500 | Severe |
| Above 500 | Above CPCB scale (reported separately) |

The category logic is applied to numerical AQI values. Missing AQI remains uncategorized. AQI values above the listed bands are not silently discarded.

### 4.2 Quality reporting

The generated quality profile reports the original and cleaned row counts, source dtypes, per-column null counts, removed duplicates, rows removed for invalid dates or missing city, invalid numeric cells, negative values changed to missing, and potential IQR outliers retained. This makes cleaning auditable.

### 4.3 Transformation and normalization

The project derives time and category features but does not scale or normalize the AQI and pollutant concentrations. The main comparisons are univariate summaries that are clearest in the source units; correlation is scale-independent. Scaling would make the reported concentration and AQI values less interpretable and is not required for the descriptive methods used here.

## Chapter 5 — Analytics and visualization

### 5.1 Descriptive statistics

The project reports count, mean, median, standard deviation, minimum, and maximum of non-missing AQI. Mean gives the arithmetic average; median is less sensitive to extreme values; standard deviation describes spread; minimum and maximum show observed range.

### 5.2 City comparison and hotspot interpretation

City AQI summaries use each city's non-missing AQI observations. Dashboard and main ranking require at least 30 valid AQI observations per city. "Hotspot" in this report means a high city-level average within the selected historical sample; it does not identify an exact station or neighborhood.

### 5.3 Temporal analysis

The analysis compares yearly means, month-of-year means pooled across available years, and means in four season bins. The yearly means decrease from 212.463 in 2015 to 156.518 in 2019, with a small increase from 2017 to 2018. The 2020 mean is 113.521, but 2020 coverage ends on July 1 and is not a complete year. Unequal city and date coverage can influence all these comparisons. The daily trend chart presents the daily mean across currently available city readings; it is not a single city's reading unless a city is selected.

### 5.4 Correlation

Pearson correlation measures linear association from −1 to +1. A minimum of 30 pairwise-complete records is required. Each pair can have a different count because data are missing. Correlation does not establish cause and effect and can be influenced by season, shared trends, or outliers.

### 5.5 Figures

All static figures are generated from the included data by `python .\src\run_analysis.py`. The city map is an approximate coordinate plot, not a CPCB station map.

**Figure 2. Daily AQI trend**  
![Daily AQI trend](../figures/aqi_daily_trend.png)

**Figure 3. City mean AQI comparison**  
![City mean AQI](../figures/city_mean_aqi.png)

**Figure 4. Monthly AQI pattern**  
![Monthly AQI](../figures/monthly_aqi.png)

**Figure 5. Seasonal AQI comparison**  
![Seasonal AQI](../figures/seasonal_aqi.png)

**Figure 6. Yearly AQI trend**  
![Yearly AQI trend across cities](../figures/yearly_aqi.png)

**Figure 7. AQI category distribution**  
![AQI categories](../figures/aqi_categories.png)

**Figure 8. Pollutant correlation heatmap**  
![Pollutant correlation](../figures/pollutant_correlation.png)

**Figure 9. City-centre coordinate plot**  
![City AQI coordinate plot using approximate city-centre locations, not station coordinates](../figures/city_aqi_map.png)

**Figure 10. Static dashboard preview using source-data summaries**  
![Dashboard preview with AQI KPIs, city comparison, category counts, and seasonal pattern](../figures/dashboard_mockup.png)

## Chapter 6 — Implementation and dashboard

### 6.1 Architecture

The project has a shared analysis module (`src/aqi_analysis.py`) used by both the command-line report pipeline and the dashboard. The source CSV stays unchanged. Running the pipeline creates a cleaned CSV, a JSON summary and static figures. The Streamlit app loads and cleans the source once per cache lifetime and computes filtered summaries for the user's selections.

### 6.2 Dashboard features

**Table 6. Dashboard components**

| Component | User value |
|---|---|
| City multi-select | Compare all cities or a chosen subset |
| Date-range slider | Restrict the analysis to a historical period |
| Pollutant selector | Choose a pollutant for its trend chart and KPI |
| KPI cards | Show filtered row count, cities with AQI, mean AQI, and means for PM2.5, PM10, NO2, SO2, CO, and O3 |
| AQI trend | Plot daily mean AQI for selected cities |
| City ranking | Compare city means with a 30-observation minimum |
| Pollutant trend | Show selected pollutant's daily mean |
| Seasonal analysis | Compare AQI averages by season |
| Yearly analysis | Compare mean AQI by year |
| Correlation heatmap | Inspect pairwise pollutant/AQI linear associations |
| Geographic view | Show city means at approximate city-centre coordinates |
| AQI category chart | Show distribution of computed CPCB category bands |
| Data quality notes | Explain missing values, source limits, and interpretation |
| Key findings | Dynamically summarize city ranking, seasonal extremes, and strongest measured AQI correlation |

### 6.3 Responsive use

The dashboard uses Streamlit's wide layout, columns, Plotly hover details, and cached CSV loading. It runs locally after dependencies are installed and does not require an online API during use. Filtering is performed on a small in-memory DataFrame appropriate to a student laptop.

## Chapter 7 — Results and discussion

> The values below are populated from the CSV actually included in this project. Re-run the analysis command after any data-file change. These summaries describe this historical sample only.

### 7.1 Overall dataset and AQI profile

The source file contains **29,531 rows and 16 columns**. After validation and exact duplicate removal, **29,531 city-day records** across **26 cities** remain, covering **2015-01-01 to 2020-07-01**. There were no exact duplicate rows, invalid dates, or missing city labels to remove. The mean reported AQI is **166.464**, median **118.000**, standard deviation **140.697**, minimum **13**, and maximum **2,049** across **24,850** non-missing AQI values.

The maximum of 2,049 is far above the standard CPCB AQI category scale. In total **543 readings (2.185%) exceed 500**. They are retained in reported-AQI summaries but classified separately as “Above CPCB scale.” As a sensitivity check, the mean AQI among values from 0 to 500 is **153.346**. This difference is important when interpreting averages.

**Table 7. Measured overall AQI findings**

| Statistic | Value |
|---|---:|
| Non-missing AQI observations | 24,850 |
| Mean | 166.464 |
| Median | 118.000 |
| Standard deviation | 140.697 |
| Minimum / maximum | 13 / 2,049 |
| AQI observations above 500 | 543 (2.185%) |
| Mean for AQI 0–500 sensitivity subset | 153.346 |

### 7.2 City comparison

Among cities with at least 30 non-missing AQI readings, **Ahmedabad** has the highest mean reported AQI (**452.123**, 1,334 readings) and **Aizawl** the lowest (**34.766**, 111 readings). Because out-of-scale values affect the Ahmedabad average, a sensitivity check limited to AQI 0–500 still ranks Ahmedabad highest (**291.719**, 922 readings) and Aizawl lowest (**34.766**, 111 readings). These are historical city-level sample means, not claims about current or station-level air quality. Values above 500 are excluded only for this sensitivity comparison; the source values are preserved.

### 7.3 Seasonal and monthly patterns

The highest seasonal average in the included data is **Winter** (**220.611**, 6,243 AQI observations) and the lowest is **Monsoon** (**115.555**, 7,713 observations). In the pooled month-of-year comparison, the highest mean is in **November** (**241.681**, 1,936 observations) and the lowest is **July** (**111.855**, 1,836 observations). These comparisons can reflect both real variation and differences in available city-day coverage.

**Table 8. Annual AQI summaries**

| Year | Mean reported AQI | Non-missing observations |
|---:|---:|---:|
| 2015 | 212.463 | 1,827 |
| 2016 | 197.150 | 2,573 |
| 2017 | 181.473 | 3,234 |
| 2018 | 182.684 | 5,724 |
| 2019 | 156.518 | 7,071 |
| 2020 (through July 1) | 113.521 | 4,421 |

### 7.4 AQI category distribution

The most frequent calculated category is **Moderate**, comprising **35.529% (8,829)** of the 24,850 non-missing AQI observations. A further 543 observations are above the 0–500 category range and are shown separately.

### 7.5 Pollutant relationship

Among pollutant variables with enough paired readings, PM10 has the strongest observed correlation with AQI (Pearson *r* = **0.803**, based on **17,764** paired records). CO is next (*r* = **0.683**, n = **24,405**), followed by PM2.5 (*r* = **0.659**, n = **24,172**). These are associations, not evidence that any pollutant alone caused the AQI pattern.

### 7.6 Data quality findings

The source has **0 exact duplicate rows**, **4,681 missing AQI cells**, and **0 negative numeric measurements**. PM10 has 11,140 missing values and Xylene has 18,109. AQI values above 500 are outside the CPCB scale, and **1,358 AQI values were flagged** by the IQR screening rule; none were automatically removed. Pollutant-specific missingness means summary averages and correlations may use different subsets.

## Chapter 8 — Conclusion, limitations, and future work

### 8.1 Conclusion

AQI Insight turns a compact historical Indian city-level air-quality dataset into a repeatable analysis and interactive exploration tool. It demonstrates data profiling, missing-value-aware preprocessing, grouping and descriptive statistics, seasonal and temporal analysis, correlations, and visual communication. The dashboard allows a user to focus on selected cities, dates, and pollutant measures, while surfacing key caveats alongside charts. Final conclusions are restricted to the numerical results reported in Chapter 7.

### 8.2 Limitations

1. No station name, station identifier, station coordinates, or hourly timestamp is available in this file.
2. City centre markers are approximate and must not be interpreted as measured station locations.
3. The dataset is historical and not suited to current-condition or health decisions.
4. Missing readings and unequal city/date coverage affect comparability.
5. AQI is taken as reported; formula-level recalculation and pollutant-specific regulatory validation are outside this project's scope.
6. Outliers are retained unless invalid by the explicit negative-value rule; some extreme values may warrant source verification.
7. Correlation does not imply causation; unmeasured weather, traffic, industrial activity, and season may affect observed relationships.

### 8.3 Future enhancements

- Use an official CPCB dataset/API with station identifiers, station coordinates, and documented update timestamps.
- Add data freshness checks and station-level comparison when such fields are present.
- Add confidence intervals or coverage indicators for city means.
- Compare AQI source values with an independently documented AQI calculation where pollutant sub-index inputs are complete.
- Add validated weather covariates and multivariable statistical analysis, with careful interpretation.
- Add exportable filtered summaries and accessibility checks to the dashboard.

## References

1. Rao, Rohan. *Air Quality Data in India*. Kaggle. https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india (accessed 5 December 2026).
2. Public retrieval mirror, `city_day.csv`, pinned commit `b964005d48b9f0528b2ac1c61358c87887337878`. https://github.com/neerajk9958971216-boop/Air-Quality-2015-2020 (accessed 5 December 2026).
3. Central Pollution Control Board (CPCB), Government of India. *National Air Quality Index*. https://cpcb.nic.in/ (accessed 5 December 2026). Refer to the current CPCB publication for authoritative category definitions.
4. Python Software Foundation. *Python Documentation*. https://docs.python.org/3/ (accessed 5 December 2026).
5. pandas development team. *pandas Documentation*. https://pandas.pydata.org/docs/ (accessed 5 December 2026).
6. NumPy developers. *NumPy Documentation*. https://numpy.org/doc/ (accessed 5 December 2026).
7. Matplotlib Development Team. *Matplotlib Documentation*. https://matplotlib.org/stable/ (accessed 5 December 2026).
8. Seaborn contributors. *Seaborn Documentation*. https://seaborn.pydata.org/ (accessed 5 December 2026).
9. Plotly Technologies Inc. *Plotly Python Documentation*. https://plotly.com/python/ (accessed 5 December 2026).
10. Streamlit, Inc. *Streamlit Documentation*. https://docs.streamlit.io/ (accessed 5 December 2026).
11. python-pptx contributors. *python-pptx Documentation*. https://python-pptx.readthedocs.io/ (accessed 5 December 2026).

## Appendix A — Reproduction steps

From the project directory in PowerShell:

```powershell
py -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python .\src\run_analysis.py
python -m unittest discover -s tests -v
python .\src\build_presentation.py
streamlit run .\app.py
```

The analysis outputs are `outputs/analysis_summary.json`, `outputs/cleaned_city_day.csv`, and the figures in `figures/`. To reproduce the report's numeric placeholders, use the generated JSON; do not enter manually estimated values.

## Appendix B — Dashboard demonstration sequence

1. Introduce the source size, date coverage, daily city-level granularity, and station-data limitation.
2. Show overall KPI cards and explain that they change with the selected filters.
3. Select one city, then a group of cities; compare AQI trend and ranking.
4. Narrow the date range and show that city ranks and averages are filter-dependent.
5. Select PM2.5 or another pollutant and compare its trend with AQI.
6. Explain the seasonal chart's month definitions and coverage caveat.
7. Read one heatmap cell; explain Pearson correlation, pairwise missingness, and non-causality.
8. Show the map and explicitly state that points are approximate city centres, not stations.
9. Finish with the data-quality panel and current project limitations.
