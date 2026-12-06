"""Build the editable 9-slide AQI Insight AAT presentation."""

from __future__ import annotations

import json
from pathlib import Path

from PIL import Image
from pptx import Presentation
from pptx.dml.color import RGBColor
from pptx.enum.shapes import MSO_SHAPE
from pptx.enum.text import PP_ALIGN
from pptx.util import Inches, Pt

ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "presentation" / "AQI_Insight_AAT.pptx"

NAVY = RGBColor(23, 50, 77)
TEAL = RGBColor(23, 107, 135)
CORAL = RGBColor(231, 111, 81)
INK = RGBColor(43, 55, 66)
MUTED = RGBColor(91, 107, 120)
PALE = RGBColor(244, 248, 250)
WHITE = RGBColor(255, 255, 255)
WIDTH = 13.333
HEIGHT = 7.5


def add_background(slide) -> None:
    fill = slide.background.fill
    fill.solid()
    fill.fore_color.rgb = PALE


def add_text(
    slide,
    text: str,
    x: float,
    y: float,
    width: float,
    height: float,
    *,
    size: int = 18,
    color: RGBColor = INK,
    bold: bool = False,
    align=PP_ALIGN.LEFT,
) -> None:
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(width), Inches(height)
    )
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.03)
    frame.margin_right = Inches(0.03)
    frame.margin_top = Inches(0.02)
    frame.margin_bottom = Inches(0.02)
    paragraph = frame.paragraphs[0]
    paragraph.text = text
    paragraph.alignment = align
    paragraph.font.name = "Aptos"
    paragraph.font.size = Pt(size)
    paragraph.font.bold = bold
    paragraph.font.color.rgb = color


def add_bullets(
    slide,
    items: list[str],
    x: float,
    y: float,
    width: float,
    height: float,
    *,
    size: int = 17,
) -> None:
    box = slide.shapes.add_textbox(
        Inches(x), Inches(y), Inches(width), Inches(height)
    )
    frame = box.text_frame
    frame.clear()
    frame.word_wrap = True
    frame.margin_left = Inches(0.06)
    frame.margin_right = Inches(0.04)
    frame.margin_top = Inches(0.05)
    frame.margin_bottom = Inches(0.02)
    for index, item in enumerate(items):
        paragraph = frame.paragraphs[0] if index == 0 else frame.add_paragraph()
        paragraph.text = f"• {item}"
        paragraph.font.name = "Aptos"
        paragraph.font.size = Pt(size)
        paragraph.font.color.rgb = INK
        paragraph.space_after = Pt(11)


def add_header(slide, title: str, number: int) -> None:
    add_text(slide, title, 0.62, 0.28, 12.0, 0.56, size=27, color=NAVY, bold=True)
    rule = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE, Inches(0.63), Inches(0.95), Inches(12.05), Inches(0.035)
    )
    rule.fill.solid()
    rule.fill.fore_color.rgb = TEAL
    rule.line.fill.background()
    add_text(
        slide,
        f"AQI Insight  |  Data Analytics AAT                                      {number:02d} / 09",
        0.65,
        7.12,
        12.0,
        0.2,
        size=9,
        color=MUTED,
    )


def add_card(
    slide,
    title: str,
    body: str,
    x: float,
    y: float,
    width: float,
    height: float,
    *,
    accent: RGBColor = TEAL,
    body_size: int = 15,
) -> None:
    card = slide.shapes.add_shape(
        MSO_SHAPE.ROUNDED_RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(width),
        Inches(height),
    )
    card.fill.solid()
    card.fill.fore_color.rgb = WHITE
    card.line.color.rgb = RGBColor(215, 226, 232)
    bar = slide.shapes.add_shape(
        MSO_SHAPE.RECTANGLE,
        Inches(x),
        Inches(y),
        Inches(0.08),
        Inches(height),
    )
    bar.fill.solid()
    bar.fill.fore_color.rgb = accent
    bar.line.fill.background()
    add_text(slide, title, x + 0.22, y + 0.16, width - 0.4, 0.36, size=17, color=NAVY, bold=True)
    add_text(
        slide,
        body,
        x + 0.22,
        y + 0.62,
        width - 0.4,
        height - 0.76,
        size=body_size,
        color=INK,
    )


def add_image_fit(slide, path: Path, x: float, y: float, width: float, height: float) -> None:
    with Image.open(path) as image:
        image_width, image_height = image.size
    scale = min(width / image_width, height / image_height)
    fitted_width = image_width * scale
    fitted_height = image_height * scale
    slide.shapes.add_picture(
        str(path),
        Inches(x + (width - fitted_width) / 2),
        Inches(y + (height - fitted_height) / 2),
        width=Inches(fitted_width),
        height=Inches(fitted_height),
    )


def add_slide(prs: Presentation, title: str):
    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_header(slide, title, len(prs.slides))
    return slide


def build() -> Path:
    summary = json.loads(
        (ROOT / "outputs" / "analysis_summary.json").read_text(encoding="utf-8")
    )
    data = summary["dataset"]
    stats = summary["aqi_descriptive_statistics"]
    rankings = summary["city_ranking"]
    high_city, low_city = rankings[0], rankings[-1]
    high_season, low_season = sorted(
        summary["seasonal_aqi"], key=lambda row: row["mean_aqi"], reverse=True
    )[0], sorted(summary["seasonal_aqi"], key=lambda row: row["mean_aqi"])[0]
    high_month = max(summary["monthly_aqi"], key=lambda row: row["mean_aqi"])
    low_month = min(summary["monthly_aqi"], key=lambda row: row["mean_aqi"])
    common_category = max(
        summary["aqi_category_distribution"], key=lambda row: row["observations"]
    )
    strongest = summary["correlations_with_aqi"][0]
    pollutant = (
        strongest["variable_2"]
        if strongest["variable_1"] == "AQI"
        else strongest["variable_1"]
    )
    source = data["source_rows"]
    aq = summary["aqi_descriptive_statistics"]
    above_500 = data["aqi_above_500_count"]

    prs = Presentation()
    prs.slide_width = Inches(WIDTH)
    prs.slide_height = Inches(HEIGHT)

    slide = prs.slides.add_slide(prs.slide_layouts[6])
    add_background(slide)
    add_text(slide, "AQI INSIGHT", 0.85, 0.75, 5.3, 0.5, size=18, color=TEAL, bold=True)
    add_text(
        slide,
        "An Interactive Dashboard for Air Quality Trends Across Indian Cities",
        0.85,
        1.42,
        5.6,
        1.65,
        size=31,
        color=NAVY,
        bold=True,
    )
    add_text(
        slide,
        "Data Analytics AAT Mini-Project",
        0.9,
        3.35,
        5.2,
        0.48,
        size=19,
        color=TEAL,
    )
    add_text(
        slide,
        "Students: [Student 1 name]  |  [Student 2 name]\n"
        "Department / Institution: [Details]\nGuide: [Faculty name]  |  Academic year: [Year]",
        0.9,
        4.12,
        5.3,
        1.25,
        size=14,
        color=MUTED,
    )
    add_image_fit(slide, ROOT / "figures" / "dashboard_mockup.png", 6.35, 1.1, 6.35, 5.35)
    add_text(slide, "Historical city-level observations · source file: 2.45 MiB", 0.9, 6.55, 5.2, 0.3, size=12, color=MUTED)

    slide = add_slide(prs, "Problem and project objectives")
    add_card(
        slide,
        "Problem",
        "AQI and pollutant observations vary across cities and dates. Missing values and uneven coverage can make direct comparisons misleading.",
        0.75,
        1.35,
        5.8,
        2.05,
        accent=CORAL,
        body_size=17,
    )
    add_card(
        slide,
        "Aim",
        "Describe historical city-level air-quality patterns and present them in a reproducible interactive dashboard.",
        6.78,
        1.35,
        5.8,
        2.05,
        accent=TEAL,
        body_size=17,
    )
    add_bullets(
        slide,
        [
            "Profile and clean the source data without filling missing values with zero.",
            "Compare AQI across cities, years, months, and seasons.",
            "Explore pollutant relationships and category frequencies.",
            "Build a filterable local dashboard and explain its limits.",
        ],
        1.0,
        3.85,
        11.1,
        2.3,
        size=18,
    )

    slide = add_slide(prs, "Dataset and scope")
    add_card(
        slide,
        "Measured dataset profile",
        f"{source:,} rows × {data['source_columns']} columns\n"
        f"{data['city_count']} cities · {data['date_min']} to {data['date_max']}\n"
        "Daily AQI, AQI bucket, and 12 pollutant fields\n"
        "File size: 2,574,056 bytes (2.45 MiB)",
        0.78,
        1.35,
        5.75,
        2.5,
        body_size=16,
    )
    add_card(
        slide,
        "Source and important limitation",
        "Rohan Rao, Air Quality Data in India (Kaggle).\n"
        "The selected file is city-day data, not station-level data. It has no station ID or station coordinates.\n"
        "Map points are approximate city centres, not measuring sites.",
        6.78,
        1.35,
        5.75,
        2.5,
        accent=CORAL,
        body_size=15,
    )
    add_text(
        slide,
        f"Cleaning retained {data['cleaned_rows']:,} rows. The cleaned DataFrame uses "
        f"{data['cleaned_memory_bytes'] / (1024 * 1024):.2f} MiB in memory.",
        0.95,
        4.45,
        11.1,
        0.5,
        size=16,
        color=NAVY,
        bold=True,
    )
    add_text(
        slide,
        "Source: Kaggle dataset by Rohan Rao; retrieved from the pinned public mirror documented in data/README.md.",
        0.95,
        5.3,
        11.2,
        0.65,
        size=13,
        color=MUTED,
    )

    slide = add_slide(prs, "Methodology and data preparation")
    steps = [
        ("1. Load", "Read one CSV and profile rows, types, and missingness."),
        ("2. Clean", "Parse dates; normalize city whitespace; remove duplicates."),
        ("3. Validate", "Keep nulls; set negative readings missing; flag IQR outliers."),
        ("4. Analyze", "Group by city, date, year, month, and season."),
        ("5. Present", "Create static figures and a local Streamlit dashboard."),
    ]
    for index, (title, body) in enumerate(steps):
        x = 0.72 + index * 2.52
        add_card(slide, title, body, x, 2.1, 2.25, 2.75, accent=TEAL if index % 2 == 0 else CORAL, body_size=14)
    add_text(
        slide,
        "Exact duplicates removed: 0  ·  Missing AQI: 4,681  ·  Negative numeric values: 0",
        0.95,
        5.4,
        11.4,
        0.45,
        size=17,
        color=NAVY,
        bold=True,
    )
    add_text(
        slide,
        "Missing values remain missing. Potential outliers are retained unless explicitly invalid.",
        0.95,
        5.95,
        11.4,
        0.4,
        size=15,
        color=MUTED,
    )

    slide = add_slide(prs, "Analytics and AQI categories")
    add_bullets(
        slide,
        [
            "Descriptive statistics: count, mean, median, standard deviation, minimum, and maximum.",
            "City rankings require at least 30 non-missing AQI observations.",
            "Temporal grouping: year, calendar month, and four broad seasonal bins.",
            "Pearson correlation uses pairwise complete values with at least 30 pairs.",
            "IQR rule flags unusual values; it does not automatically delete them.",
        ],
        0.82,
        1.35,
        6.2,
        3.4,
        size=16,
    )
    add_card(
        slide,
        "CPCB bands used",
        "0–50 Good\n51–100 Satisfactory\n101–200 Moderate\n201–300 Poor\n"
        "301–400 Very Poor\n401–500 Severe\nAbove 500 shown separately",
        7.45,
        1.42,
        4.85,
        3.6,
        accent=CORAL,
        body_size=15,
    )
    add_text(
        slide,
        "No pollutant/AQI normalization was needed for these descriptive comparisons; correlation is scale-independent.",
        0.95,
        5.6,
        11.5,
        0.65,
        size=15,
        color=MUTED,
    )

    slide = add_slide(prs, "Finding 1: city comparison")
    add_image_fit(slide, ROOT / "figures" / "city_mean_aqi.png", 0.62, 1.22, 7.55, 5.55)
    add_card(
        slide,
        "Highest mean",
        f"{high_city['City']}\n{high_city['mean_aqi']:.1f} AQI\nn={high_city['aqi_observations']:,}",
        8.45,
        1.55,
        3.95,
        1.6,
        accent=CORAL,
        body_size=18,
    )
    add_card(
        slide,
        "Lowest mean",
        f"{low_city['City']}\n{low_city['mean_aqi']:.1f} AQI\nn={low_city['aqi_observations']:,}",
        8.45,
        3.42,
        3.95,
        1.6,
        accent=TEAL,
        body_size=18,
    )
    add_text(
        slide,
        f"Mean reported AQI: {aq['mean']:.3f}. {above_500:,} observations exceed 500 and remain included in these means.",
        8.48,
        5.42,
        4.0,
        0.9,
        size=14,
        color=MUTED,
    )

    slide = add_slide(prs, "Finding 2: temporal patterns")
    add_image_fit(slide, ROOT / "figures" / "yearly_aqi.png", 0.7, 1.35, 6.0, 4.2)
    add_image_fit(slide, ROOT / "figures" / "seasonal_aqi.png", 6.85, 1.35, 5.75, 4.2)
    add_card(
        slide,
        "Observed pattern",
        f"Highest season: {high_season['Season']} ({high_season['mean_aqi']:.1f})\n"
        f"Lowest season: {low_season['Season']} ({low_season['mean_aqi']:.1f})\n"
        f"Highest month: {high_month['month_name']} ({high_month['mean_aqi']:.1f})\n"
        f"Lowest month: {low_month['month_name']} ({low_month['mean_aqi']:.1f})",
        1.0,
        5.62,
        7.0,
        1.0,
        body_size=13,
    )
    add_text(
        slide,
        "2020 ends July 1; the 2020 annual mean is partial and is not directly comparable to a full year.",
        8.25,
        5.78,
        4.1,
        0.8,
        size=14,
        color=MUTED,
    )

    slide = add_slide(prs, "Finding 3: pollutants and data quality")
    add_image_fit(slide, ROOT / "figures" / "pollutant_correlation.png", 0.5, 1.12, 7.8, 5.6)
    add_card(
        slide,
        "Strongest AQI association",
        f"{pollutant}\nPearson r = {strongest['correlation']:.3f}\n"
        f"{strongest['pair_count']:,} paired observations",
        8.65,
        1.55,
        3.7,
        1.75,
        accent=TEAL,
        body_size=18,
    )
    add_card(
        slide,
        "Data quality caution",
        f"Most common band: {common_category['category']} "
        f"({common_category['percentage']:.1f}%).\n"
        f"AQI above 500: {above_500:,} ({data['aqi_above_500_percentage']:.3f}%).\n"
        "Correlation is not causation.",
        8.65,
        3.62,
        3.7,
        2.0,
        accent=CORAL,
        body_size=14,
    )

    slide = add_slide(prs, "Dashboard, demonstration, and conclusion")
    add_image_fit(slide, ROOT / "figures" / "dashboard_mockup.png", 0.58, 1.22, 6.45, 5.45)
    add_bullets(
        slide,
        [
            "Demo: select cities and dates, then compare AQI and pollutant trends.",
            "Review city rankings, yearly/seasonal patterns, correlation, map, and data-quality notes.",
            "Map points are approximate city centres, not monitoring stations.",
            "The historical sample is descriptive; uneven coverage and missing data limit interpretation.",
            "Future work: official station-level data, coordinate metadata, and coverage-aware comparisons.",
        ],
        7.2,
        1.55,
        5.35,
        3.7,
        size=15,
    )
    add_text(
        slide,
        "Tools: Python · pandas · NumPy · Matplotlib · Seaborn · Plotly · Streamlit\n"
        "Source: Rohan Rao, Air Quality Data in India (Kaggle); CPCB AQI bands.",
        7.25,
        5.55,
        5.2,
        0.85,
        size=12,
        color=MUTED,
    )

    OUTPUT.parent.mkdir(parents=True, exist_ok=True)
    prs.save(OUTPUT)
    return OUTPUT


if __name__ == "__main__":
    print(build())
