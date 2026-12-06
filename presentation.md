# AQI Insight — 9-slide AAT presentation

The editable PowerPoint deck is generated at `presentation/AQI_Insight_AAT.pptx` by running `python .\src\build_presentation.py` after the analysis pipeline. Replace bracketed names and institution details in the deck before presenting. Refresh numeric values from `outputs/analysis_summary.json` after running the analysis.

## Slide 1 — Title

**AQI Insight: An Interactive Dashboard for Air Quality Trends Across Indian Cities**

- Data Analytics AAT Mini-Project
- `[Student 1 name, roll number]`
- `[Student 2 name, roll number]`
- `[Department / institution]` · `[Guide]` · `[Academic year]`

**Speaker note:** We built a reproducible analysis and interactive dashboard using historical daily AQI and pollutant observations for Indian cities.

## Slide 2 — Problem and objectives

- Air-quality readings vary by city, date, and pollutant.
- Raw data needs quality checks before comparison.
- Aim: identify descriptive patterns and communicate them clearly.
- Objectives: profile, clean, compare cities, examine temporal trends and correlations, and build an interactive dashboard.

**Speaker note:** This is a descriptive analytics project, not a pollution prediction model.

## Slide 3 — Dataset and scope

- Source: Rohan Rao, *Air Quality Data in India* (Kaggle).
- File used: `city_day.csv`, about 2.45 MiB.
- Observed: 29,531 rows × 16 source columns; 26 cities; 2015-01-01–2020-07-01.
- Variables include City, Date, AQI, AQI bucket and 12 pollutant fields.
- Limitation: daily city-level observations; no station ID or station coordinates.

**Speaker note:** The map uses approximate city-centre positions and does not show monitoring stations.

## Slide 4 — Workflow and preprocessing

```text
CSV → profile → clean → engineer time/category fields
    → descriptive analytics → figures → Streamlit dashboard
```

- Exact duplicate rows removed and counted.
- Date parsed; city whitespace normalized.
- Numeric values converted; negative measurements treated as missing.
- Missing values preserved; never filled with zero.
- IQR outliers flagged but retained pending source verification.

**Speaker note:** Every cleaning step is reported so the audience can understand what changed.

## Slide 5 — Analytical methods

- Mean, median, standard deviation, minimum and maximum.
- City-wise mean AQI ranking; minimum 30 valid observations per city.
- Yearly, calendar-month, and four-season group comparisons.
- AQI category counts based on numerical AQI and CPCB bands.
- Pairwise Pearson correlation with at least 30 complete pairs.

**Speaker note:** Correlation describes linear association; it does not prove causation.

## Slide 6 — Results: city and time patterns

- Overall mean AQI: 166.464; median: 118.000 (24,850 non-missing values).
- Highest city mean: Ahmedabad — 452.123 (1,334 values; includes AQI above 500).
- Lowest city mean: Aizawl — 34.766 (111 values).
- Highest season: Winter — 220.611; lowest season: Monsoon — 115.555.
- Annual mean: 212.463 (2015) to 156.518 (2019); 2020 is partial through July 1.
- Insert the generated city-ranking and trend charts.

**Speaker note:** These results describe the historical sample and should be read with observation counts and coverage.

## Slide 7 — Results: pollutants and categories

- Most frequent calculated AQI category: Moderate (35.529%; 8,829 observations).
- Strongest AQI correlation among measured pollutants: PM10, *r* = 0.803 (17,764 paired values).
- 543 reported AQI values (2.185%) exceed 500; they are retained and labeled separately.
- Sensitivity mean for AQI 0–500 only: 153.346 (compared with 166.464 overall).
- Insert `figures/pollutant_correlation.png` and category chart.
- Pairwise correlation counts can differ because pollutant data are missing.

**Speaker note:** Do not describe a correlation as a cause or as a universal relationship.

## Slide 8 — Dashboard demonstration

- Filter by city and date.
- Read KPI cards and AQI/pollutant trends.
- Compare qualifying city averages and seasonal AQI.
- Explore correlation heatmap and category distribution.
- Open approximate city-centre map and data-quality notes.

**Speaker note / demo order:** Start with all cities, select a subset, shorten dates, select one pollutant, inspect a heatmap cell, then explain map-coordinate limitations.

## Slide 9 — Conclusion and future work

- Demonstrates end-to-end data preparation, analysis, visualization, and interactive communication.
- Uses a compact dataset suitable for an ordinary laptop.
- Main limitation: daily city-level data without station metadata or live measurements.
- Future: official station-level data, coverage/confidence indicators, and weather context.
- Questions?

**Speaker note:** Thank the audience; be ready to explain missing values, AQI category bands, the 30-reading ranking threshold, and correlation.

---

## Dashboard demonstration checklist

1. Start locally with `streamlit run .\app.py`.
2. Point out the data coverage and daily city-level limitation.
3. Show KPI changes with city/date filters.
4. Compare a city AQI trend with one pollutant trend.
5. Explain the city ranking threshold.
6. Read the AQI correlation heatmap and mention pairwise sample counts/missing values.
7. Explain seasonal bins and the approximate, non-station map points.
8. Show the quality panel and finish with one evidence-based finding from the generated summary.

## 20 likely viva questions with answers

1. **What is the goal of this project?**  
   To profile, analyze, and visualize historical daily AQI and pollutant observations across Indian cities in a reproducible local dashboard.

2. **What is AQI?**  
   AQI is a numerical summary used to communicate air quality. This project analyzes the AQI values supplied with the dataset rather than rebuilding the index from pollutant sub-indices.

3. **What is the source and size of your data?**  
   Rohan Rao's Kaggle *Air Quality Data in India* dataset, using `city_day.csv`. The file is about 2.45 MiB and contains 29,531 rows, 16 columns, and 26 city labels.

4. **Why did you choose this dataset?**  
   It contains daily city labels, dates, AQI and several pollutant fields at a manageable size for an 8 GB laptop.

5. **Does it contain station-level measurements?**  
   No. It is daily city-level data and has no station identifiers or station coordinates. The dashboard does not claim otherwise.

6. **How did you handle missing values?**  
   We counted and reported them, preserved them as missing, and used available observations for each calculation. We did not replace missing values with zero.

7. **Why is replacing missing values by zero misleading?**  
   Zero would imply a measured zero concentration/AQI, which differs from an unavailable reading and would distort averages and correlations.

8. **How were duplicates handled?**  
   Exact full-row duplicates were counted and removed before analysis; near-duplicates were not guessed or merged.

9. **How were city names standardized?**  
   Leading/trailing and repeated whitespace is normalized, with case reconciled only. We avoid merging different labels based on assumptions.

10. **How did you detect outliers?**  
    We flag values outside 1.5 times the interquartile range. They remain in the analysis because an outlier rule alone cannot tell an error from a genuine extreme.

11. **Why do you use mean and median?**  
    Mean is the arithmetic average; median is the central value and is less affected by extreme observations. Reporting both helps describe skew.

12. **What is correlation?**  
    Pearson correlation measures the strength and direction of a linear association between two numeric variables, ranging from −1 to +1.

13. **Does a high correlation prove one pollutant causes AQI to rise?**  
    No. Correlation is not causation. Shared seasonal patterns, other pollutants, weather, coverage, or extreme readings can influence it.

14. **Why can correlation values use different numbers of records?**  
    Each variable pair is calculated from rows where both values are present, so pairwise complete sample sizes differ with missingness.

15. **How are seasons defined?**  
    Winter is Dec–Feb, Summer Mar–May, Monsoon Jun–Sep, and Post-monsoon Oct–Nov. These are broad analysis bins, not region-specific monsoon dates.

16. **How do you compare AQI categories?**  
    We apply numeric bands: Good 0–50, Satisfactory 51–100, Moderate 101–200, Poor 201–300, Very Poor 301–400, and Severe 401–500. Values above 500 are kept in a separate category.

17. **Why require 30 observations for city rankings?**  
    To avoid emphasizing city averages calculated from only a few readings. It is a transparent project threshold, not a guarantee of statistical representativeness.

18. **Are map points station locations?**  
    No. They are approximate city-centre coordinates used to orient the viewer. No station coordinates exist in the source file.

19. **Why did you use Streamlit and Plotly?**  
    Streamlit makes a local interactive dashboard from Python; Plotly supports hoverable, filter-responsive charts without a separate front end.

20. **What are the main limitations and future improvements?**  
    Historical daily city-level data, missing and uneven coverage, and no station metadata. An official station-level dataset with timestamps, coordinates, and documented provenance would improve spatial and temporal detail.
