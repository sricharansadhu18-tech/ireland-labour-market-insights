from __future__ import annotations

from pathlib import Path

import pandas as pd
import requests

# CSO csv endpoint – swap {table} for QLF50 or QLF51
CSO_CSV = (
    "https://ws.cso.ie/public/api.restful/"
    "PxStat.Data.Cube_API.ReadDataset/{table}/CSV/1.0/en"
)

PROJECT_ROOT = Path(__file__).resolve().parents[2]
RAW_DIR = PROJECT_ROOT / "data" / "raw"
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"

# CSO education labels are huge, shorten for charts
EDU_SHORT = {
    "Levels of Education (Levels  0-8)": "All levels",
    "Levels of Education (Levels 0-8)": "All levels",
    "Less than primary (Level 0)": "Less than primary",
    "Primary and lower secondary education (Levels 1-2)": "Primary / lower secondary",
    "Upper secondary and post-secondary non-tertiary education (Levels 3 and 4)": (
        "Upper secondary / post-secondary"
    ),
    "Tertiary education (Levels 5-8)": "Tertiary",
    "Level of education - not stated": "Not stated",
}


def download_datasets(
    tables: list[str] | None = None,
    raw_dir: Path | None = None,
    timeout: int = 120,
) -> dict[str, Path]:
    tables = tables or ["QLF50", "QLF51"]
    raw_dir = Path(raw_dir or RAW_DIR)
    raw_dir.mkdir(parents=True, exist_ok=True)
    paths: dict[str, Path] = {}
    for table in tables:
        url = CSO_CSV.format(table=table)
        dest = raw_dir / f"{table}.csv"
        resp = requests.get(url, timeout=timeout)
        resp.raise_for_status()
        # utf-8-sig strips BOM if CSO sends one
        text = resp.content.decode("utf-8-sig")
        dest.write_text(text, encoding="utf-8")
        paths[table] = dest
    return paths


def _parse_quarter(q: str) -> pd.Period:
    return pd.Period(q, freq="Q")


def _clean_common(df: pd.DataFrame, table: str) -> pd.DataFrame:
    out = df.copy()
    out["table"] = table
    out["VALUE"] = pd.to_numeric(out["VALUE"], errors="coerce")
    out["quarter"] = out["Quarter"].astype(str)
    out["year"] = out["quarter"].str[:4].astype(int)
    out["qtr"] = out["quarter"].str[-1].astype(int)
    out["period"] = out["quarter"].map(_parse_quarter)
    out["sex"] = out["Sex"].astype(str).str.strip()
    out["age_group"] = out["Age Group"].astype(str).str.strip()
    out["education"] = (
        out["Education Attainment Level"].astype(str).str.strip().map(
            lambda x: EDU_SHORT.get(x, x)
        )
    )
    out["statistic"] = out["Statistic Label"].astype(str).str.strip()
    out["unit"] = out["UNIT"].astype(str).str.strip()
    out["rate_pct"] = out["VALUE"]
    keep = [
        "table",
        "STATISTIC",
        "statistic",
        "quarter",
        "year",
        "qtr",
        "period",
        "sex",
        "age_group",
        "education",
        "unit",
        "rate_pct",
    ]
    return out[keep].sort_values(["statistic", "quarter", "sex", "age_group", "education"])


def load_raw(table: str, raw_dir: Path | None = None) -> pd.DataFrame:
    raw_dir = Path(raw_dir or RAW_DIR)
    path = raw_dir / f"{table}.csv"
    if not path.exists():
        download_datasets([table], raw_dir=raw_dir)
    return pd.read_csv(path)


def load_cleaned(
    table: str,
    raw_dir: Path | None = None,
    dropna: bool = True,
) -> pd.DataFrame:
    raw = load_raw(table, raw_dir=raw_dir)
    cleaned = _clean_common(raw, table=table)
    if dropna:
        cleaned = cleaned.dropna(subset=["rate_pct"])
    return cleaned.reset_index(drop=True)


def load_both(raw_dir: Path | None = None, dropna: bool = True) -> tuple[pd.DataFrame, pd.DataFrame]:
    return load_cleaned("QLF50", raw_dir=raw_dir, dropna=dropna), load_cleaned(
        "QLF51", raw_dir=raw_dir, dropna=dropna
    )


def save_processed(
    qlf50: pd.DataFrame,
    qlf51: pd.DataFrame,
    processed_dir: Path | None = None,
) -> dict[str, Path]:
    processed_dir = Path(processed_dir or PROCESSED_DIR)
    processed_dir.mkdir(parents=True, exist_ok=True)
    paths = {
        "QLF50": processed_dir / "qlf50_cleaned.csv",
        "QLF51": processed_dir / "qlf51_cleaned.csv",
        "combined": processed_dir / "qlf50_qlf51_combined.csv",
    }
    qlf50.to_csv(paths["QLF50"], index=False)
    qlf51.to_csv(paths["QLF51"], index=False)
    pd.concat([qlf50, qlf51], ignore_index=True).to_csv(paths["combined"], index=False)
    return paths


def filter_years(df: pd.DataFrame, last_n_years: int | None = None) -> pd.DataFrame:
    if last_n_years is None:
        return df
    max_year = int(df["year"].max())
    min_keep = max_year - last_n_years + 1
    return df[df["year"] >= min_keep].copy()
