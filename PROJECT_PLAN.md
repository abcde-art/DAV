# AQI Insight — Project Plan

## Project at a glance

**Title:** AQI Insight: An Interactive Dashboard for Air Quality Trends Across Indian Cities  
**Project type:** Two-student undergraduate Data Analytics AAT mini-project  
**Primary question:** How do reported daily AQI and pollutant levels vary across Indian cities and time, and what patterns can be responsibly communicated from the available data?

## Scope and assumptions

- Use the daily city-level `city_day.csv` from the Kaggle dataset *Air Quality Data in India* (Rohan Rao), retrieved from a public GitHub mirror because direct Kaggle file delivery may require account access.
- Keep the original data file unchanged and record its size, row/column counts, types, missingness, and duplicate counts after download.
- The source schema does not contain monitoring-station identifiers or coordinates. Do not claim station-level analysis. Use city-level daily observations; any map uses approximate city-centre coordinates and is marked as such.
- Preserve null measurements as missing. Exclude nulls only from calculations that require the corresponding variable; never replace them with zero.
- Treat findings as descriptive associations, not causal conclusions. AQI category boundaries come from CPCB and are distinct from any AQI values supplied with the source.
- Recompute findings from the included source data with the included code. Never publish expected or example values as measured results.

## Dataset selection and laptop fit

| Item | Selection |
|---|---|
| Dataset | Kaggle *Air Quality Data in India*, `city_day.csv` |
| Original source | https://www.kaggle.com/datasets/rohanrao/air-quality-data-in-india |
| Download used | Public GitHub mirror of the Kaggle file; provenance is documented in `data/README.md` |
| Expected download size | About 2.57 MB, based on the mirror's published file metadata; verify actual file size after download |
| Expected scale | Approximately 29,000 daily city observations; exact count and schema are measured from the downloaded CSV |
| Laptop fit | A single CSV well below 50 MB; pandas group operations and a local Streamlit app are suitable for an ordinary 8 GB RAM laptop |
| Known scope limitation | City-day, not station-hour; lacks station name and latitude/longitude |

If the downloaded file differs materially from the source listing, stop and inspect it before analysis rather than silently proceeding.

## Work plan

1. **Establish provenance and plan** — record source, expected file size, research questions, report chapters, and limitations.
2. **Acquire and profile** — download only `city_day.csv`; record exact dimensions, dtypes, missingness, duplicates, date coverage, cities, and memory use.
3. **Clean and engineer** — standardize headers and city labels, parse dates, remove exact duplicate rows, retain missing values, derive year/month/season, and flag implausible values for review. Avoid invented station identities.
4. **Analyze** — calculate descriptive statistics, city averages and rankings, AQI category counts, seasonal/yearly/monthly trends, and pairwise pollutant correlations using available paired values.
5. **Visualize** — create labelled time-series, city comparison, category distribution, seasonal/monthly, pollutant relationship, and approximate city-centre map views.
6. **Build dashboard** — create a local Streamlit app with city/date/pollutant controls, KPI cards, trends, rankings, correlation view, map, data-quality summary, and dynamically computed findings.
7. **Write report and presentation** — produce an editable formal report and an 8–10 slide presentation; use placeholders for college/team/faculty information and actual calculated results for findings.
8. **Reproduce and validate** — document setup/run commands; execute the analysis and tests; check that outputs correspond to the included data and that the dashboard imports.

## Analysis questions

1. Which cities have the highest and lowest mean reported AQI in the selected time window, subject to observation-count context?
2. How do reported AQI and pollutants vary by month, season, and year?
3. What proportion of reported AQI observations falls into CPCB category ranges?
4. Which pollutant pairs show the strongest positive or negative linear association in available paired measurements?
5. Are rankings robust to missing measurements and small observation counts?

## Report structure

1. Title page (institution, department, course, students, guide and academic year placeholders)
2. Certificate/declaration/acknowledgement placeholders
3. Abstract and keywords
4. Table of contents and list of tables/figures
5. Chapter 1 — Introduction, context, problem statement, aim and objectives
6. Chapter 2 — Dataset, source, schema, data types, coverage, suitability and limitations
7. Chapter 3 — Methodology and system workflow
8. Chapter 4 — Preprocessing and data quality
9. Chapter 5 — Analytics and visualization methods
10. Chapter 6 — Implementation and dashboard features
11. Chapter 7 — Results and discussion (filled only from generated outputs)
12. Chapter 8 — Conclusion, limitations and future enhancements
13. References and reproducibility appendix

## Completion criteria

- Source data and its attribution are included; dataset measurements are not fabricated.
- Preprocessing and analytical code runs from a clean environment with documented commands.
- Dashboard is interactive and functions without a network connection after setup.
- Every result in the report is generated from the included data and reports its applicable time range/denominator.
- Unknown institutional and personal details remain explicit placeholders.
- The data limitation (daily city-level; no stations) is visible in the report and dashboard.
