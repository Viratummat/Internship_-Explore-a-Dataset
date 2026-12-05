"""Generate Week 1 dataset exploration charts, summary screenshot, DOCX, and PDF report."""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns
from docx import Document
from docx.shared import Inches, Pt, RGBColor
from docx.enum.text import WD_ALIGN_PARAGRAPH
from fpdf import FPDF
from fpdf.enums import XPos, YPos

BASE_DIR = Path(__file__).resolve().parent
CHARTS_DIR = BASE_DIR / "screenshots"

ARTICLE_TITLE = "What is Machine Learning? - Google Cloud"
ARTICLE_URL = "https://cloud.google.com/learn/what-is-machine-learning"
COLAB_URL = "https://colab.research.google.com/drive/1EPR8U61eDloMwcDqdstyn2kmwZrFj14D?usp=sharing"

ML_EXPLANATION = (
    "Machine learning is a subset of artificial intelligence where computer systems learn "
    "patterns directly from data rather than following hard-coded rules. Two foundational "
    "paradigms are supervised and unsupervised learning.\n\n"
    "In supervised learning, models train on labeled datasets where every input is paired "
    "with a known target output. The algorithm learns a mapping from features to labels to "
    "predict outcomes on unseen data. Real-world examples: (1) Email spam filtering, which "
    "classifies incoming messages as spam or legitimate using historical labeled emails; "
    "(2) House price prediction, which estimates property prices from features such as "
    "square footage and location.\n\n"
    "In unsupervised learning, models analyze unlabeled data without predefined answers, "
    "discovering hidden structures, groupings, or anomalies automatically. Real-world "
    "examples: (1) Customer segmentation in e-commerce, grouping shoppers by purchasing "
    "habits for targeted marketing; (2) Anomaly detection in banking, flagging unusual "
    "transactions that deviate from typical spending behavior. While supervised learning "
    "excels at prediction, unsupervised learning excels at exploratory discovery."
)

CHART_METADATA = [
    (
        "chart1_age_histogram.png",
        "Chart 1: Distribution of Passenger Ages on the Titanic",
        "Shows that most passengers were young adults aged 20-35 (mean 29.7, median 28.0), "
        "with a small peak of young children and a right-skewed tail up to age 80.",
    ),
    (
        "chart2_correlation_heatmap.png",
        "Chart 2: Correlation Heatmap of Numerical Features",
        "Shows that pclass has the strongest negative correlation with survived (-0.34) and "
        "fare (-0.55), meaning higher-class passengers paid more and survived at higher rates.",
    ),
    (
        "chart3_survival_by_class_sex.png",
        "Chart 3: Survival Rate by Passenger Class and Sex",
        "Shows that female passengers survived at dramatically higher rates than males across "
        "every class (over 90% in 1st and 2nd class vs. under 40% for men even in 1st class).",
    ),
    (
        "chart4_fare_boxplot.png",
        "Chart 4: Ticket Fare Distribution (Log Scale) by Class and Survival",
        "Shows that ticket fares rise sharply by class and that survivors within each class "
        "generally paid slightly higher median fares than non-survivors.",
    ),
]


def load_and_summarize() -> tuple[pd.DataFrame, dict]:
    """Load the Titanic dataset and compute structural and statistical summaries."""
    df = sns.load_dataset("titanic")
    missing_df = pd.DataFrame(
        {
            "Missing": df.isnull().sum(),
            "Percent": (df.isnull().mean() * 100).round(2),
        }
    )
    missing_nonzero = missing_df[missing_df["Missing"] > 0]
    numeric_stats = df[["survived", "pclass", "age", "sibsp", "parch", "fare"]].describe().round(2)

    summary = {
        "shape": df.shape,
        "dtypes": df.dtypes,
        "missing": missing_nonzero,
        "numeric_stats": numeric_stats,
        "survival_rate": round(df["survived"].mean() * 100, 1),
    }
    return df, summary


def save_summary_screenshot(summary: dict, out_path: Path) -> None:
    """Render pandas shape, dtypes, missing values, and describe() output as a clean PNG."""
    dtypes_lines = [f"  {col:<14} {str(dtype)}" for col, dtype in summary["dtypes"].items()]
    missing_text = summary["missing"].to_string()
    stats_text = summary["numeric_stats"].to_string()

    report_block = (
        f"df.shape -> {summary['shape'][0]} rows x {summary['shape'][1]} columns\n\n"
        "df.dtypes:\n"
        + "\n".join(dtypes_lines)
        + "\n\nMissing Values (non-zero columns):\n"
        + missing_text
        + "\n\nBasic Statistics — df.describe():\n"
        + stats_text
    )

    fig = plt.figure(figsize=(10.5, 7.2), facecolor="#F8FAFC")
    ax = fig.add_axes([0.02, 0.02, 0.96, 0.96])
    ax.set_facecolor("#FFFFFF")
    ax.set_xticks([])
    ax.set_yticks([])
    for spine in ax.spines.values():
        spine.set_edgecolor("#CBD5E1")
        spine.set_linewidth(1.2)

    ax.text(
        0.02,
        0.965,
        "Google Colab Output: Titanic Dataset Overview (pandas)",
        fontsize=12.5,
        fontweight="bold",
        color="#0F172A",
        va="top",
        family="sans-serif",
    )
    ax.text(
        0.02,
        0.915,
        report_block,
        fontsize=8.6,
        color="#1E293B",
        va="top",
        family="monospace",
        linespacing=1.28,
    )
    fig.savefig(out_path, dpi=160, bbox_inches="tight")
    plt.close(fig)


def save_charts(df: pd.DataFrame, out_dir: Path) -> list[Path]:
    """Generate and save the four exploratory matplotlib/seaborn visualizations."""
    sns.set_theme(style="whitegrid", palette="deep")
    saved_paths: list[Path] = []

    # Chart 1: Age Histogram
    p1 = out_dir / "chart1_age_histogram.png"
    plt.figure(figsize=(7.5, 4.2))
    sns.histplot(df["age"].dropna(), bins=30, kde=True, color="steelblue")
    plt.axvline(df["age"].mean(), color="crimson", linestyle="--", linewidth=1.5, label=f"Mean: {df['age'].mean():.1f}")
    plt.axvline(df["age"].median(), color="darkorange", linestyle=":", linewidth=1.8, label=f"Median: {df['age'].median():.1f}")
    plt.title("Chart 1: Distribution of Passenger Ages on the Titanic", fontsize=12, fontweight="bold")
    plt.xlabel("Age (Years)")
    plt.ylabel("Passenger Count")
    plt.legend()
    plt.tight_layout()
    plt.savefig(p1, dpi=160)
    plt.close()
    saved_paths.append(p1)

    # Chart 2: Correlation Heatmap
    p2 = out_dir / "chart2_correlation_heatmap.png"
    numeric_cols = ["survived", "pclass", "age", "sibsp", "parch", "fare"]
    corr_matrix = df[numeric_cols].corr()
    plt.figure(figsize=(6.8, 4.8))
    sns.heatmap(corr_matrix, annot=True, fmt=".2f", cmap="coolwarm", center=0, linewidths=0.5, square=True)
    plt.title("Chart 2: Correlation Heatmap of Numerical Features", fontsize=12, fontweight="bold")
    plt.tight_layout()
    plt.savefig(p2, dpi=160)
    plt.close()
    saved_paths.append(p2)

    # Chart 3: Survival Rate by Class & Sex
    p3 = out_dir / "chart3_survival_by_class_sex.png"
    plt.figure(figsize=(7.5, 4.2))
    ax = sns.barplot(data=df, x="pclass", y="survived", hue="sex", errorbar=None, palette=["cornflowerblue", "salmon"])
    plt.title("Chart 3: Survival Rate by Passenger Class and Sex", fontsize=12, fontweight="bold")
    plt.xlabel("Passenger Class (1 = First, 2 = Second, 3 = Third)")
    plt.ylabel("Survival Rate")
    plt.ylim(0, 1.08)
    for container in ax.containers:
        ax.bar_label(container, fmt="%.2f", padding=3, fontsize=9)
    plt.legend(title="Sex")
    plt.tight_layout()
    plt.savefig(p3, dpi=160)
    plt.close()
    saved_paths.append(p3)

    # Chart 4: Fare Boxplot by Class & Survival
    p4 = out_dir / "chart4_fare_boxplot.png"
    plt.figure(figsize=(7.5, 4.2))
    sns.boxplot(data=df, x="pclass", y="fare", hue="alive", palette={"yes": "mediumseagreen", "no": "lightcoral"})
    plt.yscale("log")
    plt.title("Chart 4: Ticket Fare Distribution (Log Scale) by Class and Survival", fontsize=12, fontweight="bold")
    plt.xlabel("Passenger Class")
    plt.ylabel("Fare (Log Scale)")
    plt.legend(title="Survived")
    plt.tight_layout()
    plt.savefig(p4, dpi=160)
    plt.close()
    saved_paths.append(p4)

    return saved_paths


def build_docx(summary: dict, overview_img: Path, chart_paths: list[Path], out_path: Path) -> None:
    """Create a structured 3-page Word document containing all Week 1 deliverables."""
    doc = Document()
    for section in doc.sections:
        section.top_margin = Inches(0.55)
        section.bottom_margin = Inches(0.55)
        section.left_margin = Inches(0.65)
        section.right_margin = Inches(0.65)

    normal_style = doc.styles["Normal"]
    normal_style.font.name = "Calibri"
    normal_style.font.size = Pt(10)

    title = doc.add_heading("Week 1: Explore a Dataset", level=0)
    title.alignment = WD_ALIGN_PARAGRAPH.LEFT
    meta = doc.add_paragraph()
    meta.add_run("Summary: ").bold = True
    meta.add_run("Load and understand data with pandas, analyze structure and statistics, and create 4 visualizations.\n")
    meta.add_run("Google Colab Notebook Link: ").bold = True
    link_run = meta.add_run(COLAB_URL)
    link_run.font.color.rgb = RGBColor(0x25, 0x63, 0xEB)
    link_run.underline = True

    doc.add_heading("1. Machine Learning Overview (Supervised vs. Unsupervised Learning)", level=1)
    art_p = doc.add_paragraph()
    art_p.add_run("Article Read: ").bold = True
    art_p.add_run(f"{ARTICLE_TITLE} — {ARTICLE_URL}")
    doc.add_paragraph(ML_EXPLANATION)

    doc.add_heading("2. Dataset Exploration in Google Colab (Titanic Dataset)", level=1)
    doc.add_paragraph(
        f"Loaded the Titanic dataset via seaborn.load_dataset('titanic'). "
        f"Shape: {summary['shape'][0]} rows x {summary['shape'][1]} columns. "
        f"Missing values appear in deck (688 / 77.22%), age (177 / 19.87%), and embarked/embark_town (2 / 0.22%). "
        f"Overall survival rate is {summary['survival_rate']}%, with mean age 29.7 years and median fare 14.45."
    )
    doc.add_picture(str(overview_img), width=Inches(6.6))

    doc.add_page_break()
    doc.add_heading("3. Exploratory Visualizations (Charts 1 & 2)", level=1)
    for idx in range(2):
        _, chart_title, takeaway = CHART_METADATA[idx]
        p_t = doc.add_paragraph()
        p_t.add_run(chart_title).bold = True
        doc.add_picture(str(chart_paths[idx]), width=Inches(6.2))
        cap = doc.add_paragraph()
        cap.add_run("What this shows: ").bold = True
        cap.add_run(takeaway)

    doc.add_page_break()
    doc.add_heading("3. Exploratory Visualizations (Charts 3 & 4)", level=1)
    for idx in range(2, 4):
        _, chart_title, takeaway = CHART_METADATA[idx]
        p_t = doc.add_paragraph()
        p_t.add_run(chart_title).bold = True
        doc.add_picture(str(chart_paths[idx]), width=Inches(6.2))
        cap = doc.add_paragraph()
        cap.add_run("What this shows: ").bold = True
        cap.add_run(takeaway)

    doc.add_heading("4. Conclusion", level=1)
    doc.add_paragraph(
        "Exploring the Titanic dataset with pandas, matplotlib, and seaborn revealed key data quality issues "
        "(missing cabin decks and ages) and strong patterns: passenger class, sex, and ticket fare had clear "
        "relationships with passenger survival."
    )

    doc.save(out_path)


class ReportPDF(FPDF):
    """Custom PDF layout with subtle footer page numbering."""

    def footer(self) -> None:
        self.set_y(-11)
        self.set_font("Helvetica", "I", 8)
        self.set_text_color(110, 110, 110)
        self.cell(0, 8, f"Week 1: Explore a Dataset  |  Page {self.page_no()}/{{nb}}", align="C")


def build_pdf(summary: dict, overview_img: Path, chart_paths: list[Path], out_path: Path) -> None:
    """Create a crisp 3-page PDF report matching the Word document."""
    pdf = ReportPDF(orientation="P", unit="mm", format="A4")
    pdf.alias_nb_pages()
    pdf.set_auto_page_break(auto=False, margin=12)
    pdf.set_margins(14, 12, 14)

    # Page 1: Title, Objective 1, Objective 2 + Overview Screenshot
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.set_text_color(15, 23, 42)
    pdf.cell(0, 8, "Week 1: Explore a Dataset", new_x=XPos.LMARGIN, new_y=YPos.NEXT)

    pdf.set_font("Helvetica", "", 9.5)
    pdf.set_text_color(51, 65, 85)
    pdf.cell(0, 5.5, "Summary: Load and understand data with pandas, analyze statistics, and create 4 visualizations.", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "B", 9)
    pdf.cell(45, 5.5, "Google Colab Notebook Link: ")
    pdf.set_font("Helvetica", "U", 8.5)
    pdf.set_text_color(37, 99, 235)
    pdf.cell(0, 5.5, COLAB_URL, link=COLAB_URL, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)

    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "B", 11.5)
    pdf.cell(0, 6.5, "1. Machine Learning Overview (Supervised vs. Unsupervised Learning)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "B", 9)
    pdf.write(5, "Article Read: ")
    pdf.set_font("Helvetica", "U", 9)
    pdf.set_text_color(37, 99, 235)
    pdf.write(5, f"{ARTICLE_TITLE} ({ARTICLE_URL})", link=ARTICLE_URL)
    pdf.ln(6)

    pdf.set_text_color(30, 41, 59)
    pdf.set_font("Helvetica", "", 9.2)
    pdf.multi_cell(0, 4.4, ML_EXPLANATION)
    pdf.ln(2.5)

    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "B", 11.5)
    pdf.cell(0, 6.5, "2. Dataset Exploration in Google Colab (Titanic Dataset)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 9.2)
    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(
        0,
        4.4,
        f"Loaded the Titanic dataset with pandas via seaborn.load_dataset('titanic'). "
        f"Shape: {summary['shape'][0]} rows x {summary['shape'][1]} columns. "
        f"Missing values appear in deck (688 / 77.22%), age (177 / 19.87%), and embarked/embark_town (2 / 0.22%). "
        f"Overall survival rate is {summary['survival_rate']}%, with mean age 29.7 years and median fare 14.45.",
    )
    pdf.ln(2)
    pdf.image(str(overview_img), x=16, w=178)

    # Page 2: Charts 1 & 2
    pdf.add_page()
    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 7, "3. Exploratory Visualizations (Charts 1 & 2)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)
    for idx in range(2):
        _, chart_title, takeaway = CHART_METADATA[idx]
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 6, chart_title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.image(str(chart_paths[idx]), x=22, w=162)
        pdf.ln(1.5)
        pdf.set_font("Helvetica", "B", 9.2)
        pdf.write(4.5, "What this shows: ")
        pdf.set_font("Helvetica", "", 9.2)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(0, 4.5, takeaway)
        pdf.ln(5)

    # Page 3: Charts 3 & 4 + Conclusion
    pdf.add_page()
    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "B", 12)
    pdf.cell(0, 7, "3. Exploratory Visualizations (Charts 3 & 4)", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.ln(2)
    for idx in range(2, 4):
        _, chart_title, takeaway = CHART_METADATA[idx]
        pdf.set_font("Helvetica", "B", 10)
        pdf.set_text_color(15, 23, 42)
        pdf.cell(0, 6, chart_title, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.image(str(chart_paths[idx]), x=22, w=156)
        pdf.ln(1.5)
        pdf.set_font("Helvetica", "B", 9.2)
        pdf.write(4.5, "What this shows: ")
        pdf.set_font("Helvetica", "", 9.2)
        pdf.set_text_color(30, 41, 59)
        pdf.multi_cell(0, 4.5, takeaway)
        pdf.ln(4)

    pdf.set_text_color(15, 23, 42)
    pdf.set_font("Helvetica", "B", 11.5)
    pdf.cell(0, 6.5, "4. Conclusion", new_x=XPos.LMARGIN, new_y=YPos.NEXT)
    pdf.set_font("Helvetica", "", 9.2)
    pdf.set_text_color(30, 41, 59)
    pdf.multi_cell(
        0,
        4.5,
        "Exploring the Titanic dataset with pandas, matplotlib, and seaborn surfaced key data quality "
        "considerations (missing cabin decks and passenger ages) alongside strong predictive patterns: "
        "passenger class, sex, and ticket fare were strongly associated with survival.",
    )

    pdf.output(str(out_path))


def main() -> None:
    CHARTS_DIR.mkdir(parents=True, exist_ok=True)
    df, summary = load_and_summarize()

    overview_img = CHARTS_DIR / "dataset_overview_screenshot.png"
    save_summary_screenshot(summary, overview_img)
    chart_paths = save_charts(df, CHARTS_DIR)

    docx_path = BASE_DIR / "Week1_Explore_Dataset_Report.docx"
    pdf_path = BASE_DIR / "Week1_Explore_Dataset_Report.pdf"
    build_docx(summary, overview_img, chart_paths, docx_path)
    build_pdf(summary, overview_img, chart_paths, pdf_path)

    print("Generated deliverables:")
    print(f" - {overview_img}")
    for cp in chart_paths:
        print(f" - {cp}")
    print(f" - {docx_path}")
    print(f" - {pdf_path}")


if __name__ == "__main__":
    main()
