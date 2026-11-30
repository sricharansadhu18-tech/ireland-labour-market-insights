# My notes on this project

Just writing down what I did so I don’t forget later.

## Datasets

- QLF50 = employment rate (%)
- QLF51 = unemployment rate + long-term unemployment rate (%)

Both broken by sex, age, education, quarter.
Got them from the CSO high value datasets page.

CSV link pattern I used:
`https://ws.cso.ie/public/api.restful/PxStat.Data.Cube_API.ReadDataset/QLF50/CSV/1.0/en`
(same for QLF51)

## Cleaning (load.py)

1. Download into `data/raw`
2. `utf-8-sig` because the first column name was weird with a BOM once
3. Make VALUE numeric – empty cells become NaN
4. Split quarter like `2019Q1` into year + qtr (needed for the “last N years” slider)
5. Shorten education labels – the full CSO names are way too long for legends
6. Drop rows where rate is missing – loads of them, especially in QLF51

After cleaning I keep roughly:
QLF50 ~4100 rows, QLF51 ~1600 rows.

## plots.py

Small helpers so I wasn’t copy-pasting axis labels every time.
`line_by_group` = one line per category.
`bar_latest` = bar chart for one quarter.

## Notebook

Order I followed:
- load data
- check missing %
- employment over time
- by sex / education / age
- unemployment + long-term
- then a dual axis with last 10 years (same idea as the streamlit filter)

X axis is always quarter. Y is the rate in %.

## Streamlit app

`@st.cache_data` so it doesn’t reload the csv every click.
Sidebar has year slider + sex/age/education.
Tabs I added: line, area, latest bars, box plot, plus heatmap / dual-axis in Extra.
Plotly because hover is handy. CSV download for the filtered table.

## Commands I actually use

```bash
python scripts/download_and_clean.py
jupyter notebook notebooks/qlf50_qlf51_analysis.ipynb
streamlit run streamlit_app/app.py
```

## Stuff I noticed in the data

- employment dropped hard in 2020Q2 then climbed again
- male employment stays higher than female in the series I plotted
- younger ages have messier / higher unemployment
- tertiary education generally looks better on both employment and unemployment
