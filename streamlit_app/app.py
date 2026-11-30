"""
Streamlit UI for QLF50 / QLF51.

streamlit run streamlit_app/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cso_lfs.load import filter_years, load_both, save_processed

st.set_page_config(
    page_title="Ireland labour market (CSO)",
    layout="wide",
)


@st.cache_data(show_spinner="Loading…")
def get_data() -> tuple[pd.DataFrame, pd.DataFrame]:
    qlf50, qlf51 = load_both()
    save_processed(qlf50, qlf51)
    return qlf50, qlf51


def apply_filters(
    df: pd.DataFrame,
    *,
    last_n_years: int,
    sexes: list[str],
    ages: list[str],
    edus: list[str],
    statistics: list[str] | None = None,
) -> pd.DataFrame:
    out = filter_years(df, last_n_years=last_n_years)
    out = out[out["sex"].isin(sexes)]
    out = out[out["age_group"].isin(ages)]
    out = out[out["education"].isin(edus)]
    if statistics is not None:
        out = out[out["statistic"].isin(statistics)]
    return out.sort_values("quarter")


def main() -> None:
    st.title("Ireland labour market – QLF50 & QLF51")
    st.caption(
        "CSO data: [high value datasets](https://www.cso.ie/en/statistics/highvaluedatasetshvd/). "
        "QLF50 = employment, QLF51 = unemployment."
    )

    qlf50, qlf51 = get_data()

    st.sidebar.header("Filters")
    max_years = int(
        max(qlf50["year"].max(), qlf51["year"].max())
        - min(qlf50["year"].min(), qlf51["year"].min())
        + 1
    )
    last_n_years = st.sidebar.slider(
        "Last N years",
        min_value=1,
        max_value=max_years,
        value=min(10, max_years),
    )

    dataset = st.sidebar.radio(
        "Dataset",
        ["QLF50 – Employment", "QLF51 – Unemployment", "Both"],
        index=0,
    )

    sex_opts = sorted(qlf50["sex"].unique())
    sexes = st.sidebar.multiselect("Sex", sex_opts, default=["Both sexes"])

    if dataset.startswith("QLF50"):
        age_opts = sorted(qlf50["age_group"].unique())
        edu_opts = sorted(qlf50["education"].unique())
        default_age = ["All ages"] if "All ages" in age_opts else age_opts[:1]
        default_edu = ["All levels"] if "All levels" in edu_opts else edu_opts[:1]
        ages = st.sidebar.multiselect("Age group", age_opts, default=default_age)
        edus = st.sidebar.multiselect("Education", edu_opts, default=default_edu)
        stats = ["Employment rate"]
        df = apply_filters(
            qlf50,
            last_n_years=last_n_years,
            sexes=sexes,
            ages=ages,
            edus=edus,
            statistics=stats,
        )
    elif dataset.startswith("QLF51"):
        age_opts = sorted(qlf51["age_group"].unique())
        edu_opts = sorted(qlf51["education"].unique())
        default_age = ["All ages"] if "All ages" in age_opts else age_opts[:1]
        default_edu = ["All levels"] if "All levels" in edu_opts else edu_opts[:1]
        ages = st.sidebar.multiselect("Age group", age_opts, default=default_age)
        edus = st.sidebar.multiselect("Education", edu_opts, default=default_edu)
        stat_opts = sorted(qlf51["statistic"].unique())
        stats = st.sidebar.multiselect("Statistic", stat_opts, default=stat_opts)
        df = apply_filters(
            qlf51,
            last_n_years=last_n_years,
            sexes=sexes,
            ages=ages,
            edus=edus,
            statistics=stats,
        )
    else:
        ages = ["All ages"]
        edus = ["All levels"]
        sexes = sexes or ["Both sexes"]
        emp = apply_filters(
            qlf50,
            last_n_years=last_n_years,
            sexes=sexes,
            ages=ages,
            edus=edus,
            statistics=["Employment rate"],
        )
        unemp = apply_filters(
            qlf51,
            last_n_years=last_n_years,
            sexes=sexes,
            ages=ages,
            edus=edus,
            statistics=["Unemployment rate"],
        )
        df = pd.concat([emp, unemp], ignore_index=True)

    if df.empty:
        st.warning("Nothing matched – try different filters.")
        return

    latest_q = df["quarter"].max()
    latest = df[df["quarter"] == latest_q]
    c1, c2, c3, c4 = st.columns(4)
    c1.metric("Latest quarter", latest_q)
    c2.metric("Rows", f"{len(df):,}")
    c3.metric("Years", f"Last {last_n_years}")
    if len(latest) == 1:
        c4.metric("Rate %", f"{latest['rate_pct'].iloc[0]:.1f}")
    else:
        c4.metric("Stats shown", latest["statistic"].nunique())

    if dataset.startswith("Both"):
        color = "statistic"
        title = "Employment vs unemployment"
    elif dataset.startswith("QLF51") and latest["statistic"].nunique() > 1:
        color = "statistic"
        title = "QLF51 rates"
    elif len(sexes) > 1:
        color = "sex"
        title = "By sex"
    elif len(ages) > 1:
        color = "age_group"
        title = "By age"
    elif len(edus) > 1:
        color = "education"
        title = "By education"
    else:
        color = None
        title = "Selected series"

    fig = px.line(
        df,
        x="quarter",
        y="rate_pct",
        color=color,
        markers=True,
        title=title,
        labels={
            "quarter": "Quarter",
            "rate_pct": "Rate (%)",
            "sex": "Sex",
            "age_group": "Age group",
            "education": "Education",
            "statistic": "Statistic",
        },
    )
    fig.update_layout(legend_title_text="", hovermode="x unified", height=480)
    st.plotly_chart(fig, use_container_width=True)

    st.subheader("Data")
    st.dataframe(
        df[["table", "statistic", "quarter", "year", "sex", "age_group", "education", "rate_pct"]],
        use_container_width=True,
        hide_index=True,
    )

    csv = df.to_csv(index=False).encode("utf-8")
    st.download_button("Download csv", csv, file_name="qlf_filtered.csv", mime="text/csv")

    with st.expander("Notes"):
        st.markdown(
            """
Data is from CSO tables QLF50 and QLF51.

To host this on Streamlit Cloud: connect the GitHub repo at
[share.streamlit.io](https://share.streamlit.io) and set the main file to
`streamlit_app/app.py`.
            """
        )


if __name__ == "__main__":
    main()
