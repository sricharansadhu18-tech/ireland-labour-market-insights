# Ireland Labour Market Insights

[Live link](https://ireland-labour-market-insights-fupzgiwt8laua2rv6bzuyx.streamlit.app/)

CSO Ireland labour market analysis using **QLF50** (employment rate) and **QLF51** (unemployment / long-term unemployment). Python cleaning + Jupyter charts + Streamlit dashboard with filters.

Data source: [CSO High Value Datasets](https://www.cso.ie/en/statistics/highvaluedatasetshvd/)

**What you get**

- Download QLF50 / QLF51 from the CSO API
- Clean labels, parse quarters, drop empty rate cells
- Matplotlib charts in a Jupyter notebook (by sex, age, education)
- Streamlit app with year / sex / age / education filters and multiple chart tabs
- Notes on what each part of the code is doing

> Raw CSO CSVs stay in `data/raw/`. Cleaned files used by the notebook and app are in `data/processed/`.

---

## Project structure

```text
├── data/
│   ├── raw/QLF50.csv, QLF51.csv     # CSO downloads
│   └── processed/                   # cleaned CSVs
├── src/cso_lfs/                     # download → clean → plot helpers
│   ├── load.py
│   └── plots.py
├── scripts/download_and_clean.py    # one-shot download + clean
├── notebooks/qlf50_qlf51_analysis.ipynb
├── streamlit_app/app.py             # interactive dashboard
└── notes/ANALYSIS_NOTES.md          # my notes on the code
```

---

## Datasets

| Table | What it is |
|-------|------------|
| **QLF50** | Quarterly employment rate (%) by sex, age, education |
| **QLF51** | Quarterly unemployment + long-term unemployment rate (%) by sex, age, education |

Coverage in this project: roughly **2019Q1 → 2026Q3**.

---

## Cleaning steps (order)

1. Download CSVs from the CSO PxStat API into `data/raw/`
2. Fix encoding (`utf-8-sig`) so column names aren’t broken by a BOM
3. Convert `VALUE` to numbers (blanks → missing)
4. Split `2019Q1` into `year` + `qtr` (for the “last N years” filter)
5. Shorten long education labels for chart legends
6. Drop rows with missing rates
7. Save cleaned files to `data/processed/`

---

## Quick start

### 1) Install + clean data

```bash
python3 -m venv .venv
source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements.txt

python scripts/download_and_clean.py
```

Outputs in `data/processed/`:

- `qlf50_cleaned.csv`
- `qlf51_cleaned.csv`
- `qlf50_qlf51_combined.csv`

### 2) Jupyter notebook (charts)

```bash
jupyter notebook notebooks/qlf50_qlf51_analysis.ipynb
```

Charts cover employment / unemployment over time, by sex, education, age, plus a last-10-years compare view.

### 3) Streamlit dashboard

```bash
streamlit run streamlit_app/app.py
```

Open http://localhost:8501

Sidebar filters: last N years, dataset (QLF50 / QLF51 / Both), sex, age, education.

Chart tabs: trend line, area, latest bars, box plot, extra views (heatmap / dual-axis).

---

## Streamlit Community Cloud

1. Repo: https://github.com/sricharansadhu18-tech/ireland-labour-market-insights  
2. Go to https://share.streamlit.io and sign in with GitHub  
3. New app →  
   - Repository: `sricharansadhu18-tech/ireland-labour-market-insights`  
   - Branch: `main`  
   - Main file path: `streamlit_app/app.py`  
4. Deploy

---

## Tech stack

| Layer | Tools |
|-------|--------|
| Data | CSO API, Pandas |
| Charts | Matplotlib, Seaborn (notebook) |
| Web app | Streamlit, Plotly |
| Notes | Markdown |

---

## Licence / credit

MIT for the code. Data belongs to the **Central Statistics Office, Ireland** — cite CSO if you reuse the numbers.
