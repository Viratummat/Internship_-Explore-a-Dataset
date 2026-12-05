# Week 1: Explore a Dataset

Exploratory data analysis (EDA) of the Titanic dataset using `pandas`, `matplotlib`, and `seaborn`.

## Links
* **Google Colab Notebook:** [Open in Google Colab](https://colab.research.google.com/drive/1EPR8U61eDloMwcDqdstyn2kmwZrFj14D?usp=sharing)
* **ML Introductory Article:** [What is Machine Learning? — Google Cloud](https://cloud.google.com/learn/what-is-machine-learning)

## Repository Contents
* `Week1_Explore_Dataset_Colab.ipynb` — Google Colab notebook covering ML overview, dataset inspection (`shape`, `dtypes`, missing values, `describe()`), and 4 visualizations.
* `Week1_Explore_Dataset_Report.pdf` / `Week1_Explore_Dataset_Report.docx` — 3-page formatted summary report with embedded screenshots and Colab link.
* `screenshots/` — Pandas summary output screenshot and the 4 generated charts (`chart1_age_histogram.png`, `chart2_correlation_heatmap.png`, `chart3_survival_by_class_sex.png`, `chart4_fare_boxplot.png`).
* `generate_deliverables.py` — Script to reproduce the charts, screenshots, DOCX, and PDF locally.
* `requirements.txt` — Python dependencies.

## Run Locally
```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
python generate_deliverables.py
```
