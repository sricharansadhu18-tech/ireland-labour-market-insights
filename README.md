# ireland-labour-market-insights

Repo: https://github.com/sricharansadhu18-tech/ireland-labour-market-insights

Looking at Irish labour market stats from the CSO (QLF50 employment rate, QLF51 unemployment rates).

I pulled the CSVs from their API, cleaned them a bit, made plots in a notebook, and put a small Streamlit app on top so I can filter by year / sex / age / education.

Data source: https://www.cso.ie/en/statistics/highvaluedatasetshvd/

## Run it

```bash
pip install -r requirements.txt
python scripts/download_and_clean.py
jupyter notebook notebooks/qlf50_qlf51_analysis.ipynb
streamlit run streamlit_app/app.py
```

## Folders

- `data/raw` – original CSO downloads
- `data/processed` – cleaned csvs I actually use
- `src/cso_lfs` – load + clean helpers
- `notebooks` – charts
- `streamlit_app` – the web UI
- `notes` – my own notes on what the code is doing

## Streamlit cloud

Repo is on GitHub. Deploy from https://share.streamlit.io with main file `streamlit_app/app.py`.

CSO owns the data. This is just my analysis of it.
