"""
Streamlit UI for QLF50 / QLF51.

streamlit run streamlit_app/app.py
"""

from __future__ import annotations

import sys
from pathlib import Path

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cso_lfs.load import filter_years, load_both, save_processed

st.set_page_config(
    page_title="Ireland labour market (CSO)",
    layout="wide",
)

EDU_CORE = [
    "Less than primary",
    "Primary / lower secondary",
    "Upper secondary / post-secondary",
    "Tertiary",
]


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


def pick_color(dataset: str, sexes, ages, edus, latest: pd.DataFrame):
    if dataset.startswith("Both"):
        return "statistic", "Employment vs unemployment"
    if dataset.startswith("QLF51") and latest["statistic"].nunique() > 1:
        return "statistic", "QLF51 rates"
    if len(sexes) > 1:
        return "sex", "By sex"
    if len(ages) > 1:
        return "age_group", "By age"
    if len(edus) > 1:
        return "education", "By education"
    return None, "Selected series"


def line_chart(df: pd.DataFrame, color, title: str):
    fig = px.line(
        df,
        x="quarter",
        y="rate_pct",
        color=color,
        markers=True,
        title=title,
        labels={"quarter": "Quarter", "rate_pct": "Rate (%)"},
    )
    fig.update_layout(legend_title_text="", hovermode="x unified", height=420)
    return fig


def area_chart(df: pd.DataFrame, color, title: str):
    # use line + light fill (not stacked – stacking rates is misleading)
    fig = px.line(
        df,
        x="quarter",
        y="rate_pct",
        color=color,
        markers=True,
        title=title,
        labels={"quarter": "Quarter", "rate_pct": "Rate (%)"},
    )
    fig.update_traces(fill="tozeroy", opacity=0.35)
    fig.update_layout(legend_title_text="", hovermode="x unified", height=420)
    return fig


def latest_bar(df: pd.DataFrame, category: str, title: str):
    latest_q = df["quarter"].max()
    snap = df[df["quarter"] == latest_q].copy()
    if snap.empty:
        return None
    # one value per category if duplicates
    snap = snap.groupby(category, as_index=False)["rate_pct"].mean()
    fig = px.bar(
        snap.sort_values("rate_pct"),
        x=category,
        y="rate_pct",
        title=f"{title} ({latest_q})",
        labels={category: category.replace("_", " ").title(), "rate_pct": "Rate (%)"},
        text="rate_pct",
    )
    fig.update_traces(texttemplate="%{text:.1f}", textposition="outside")
    fig.update_layout(height=420, showlegend=False)
    return fig


def box_by_group(df: pd.DataFrame, group: str, title: str):
    if group not in df.columns or df[group].nunique() < 2:
        return None
    fig = px.box(
        df,
        x=group,
        y="rate_pct",
        title=title,
        labels={group: group.replace("_", " ").title(), "rate_pct": "Rate (%)"},
        points="outliers",
    )
    fig.update_layout(height=420)
    return fig


def heatmap_edu_age(base: pd.DataFrame, statistic: str, title: str):
    """Latest-quarter heatmap: education x age."""
    latest_q = base["quarter"].max()
    h = base[
        (base["quarter"] == latest_q)
        & (base["statistic"] == statistic)
        & (base["sex"] == "Both sexes")
        & (base["education"].isin(EDU_CORE))
        & (base["age_group"] != "All ages")
    ].copy()
    if h.empty:
        return None
    pivot = h.pivot_table(
        index="education",
        columns="age_group",
        values="rate_pct",
        aggfunc="mean",
    )
    if pivot.empty:
        return None
    fig = px.imshow(
        pivot,
        text_auto=".1f",
        aspect="auto",
        title=f"{title} ({latest_q})",
        labels={"color": "Rate (%)"},
        color_continuous_scale="Blues",
    )
    fig.update_layout(height=420)
    return fig


def dual_axis_compare(emp: pd.DataFrame, unemp: pd.DataFrame, title: str):
    fig = go.Figure()
    fig.add_trace(
        go.Scatter(
            x=emp["quarter"],
            y=emp["rate_pct"],
            name="Employment %",
            mode="lines+markers",
            line=dict(color="#1b9e77"),
        )
    )
    fig.add_trace(
        go.Scatter(
            x=unemp["quarter"],
            y=unemp["rate_pct"],
            name="Unemployment %",
            mode="lines+markers",
            yaxis="y2",
            line=dict(color="#d95f02"),
        )
    )
    fig.update_layout(
        title=title,
        yaxis=dict(title="Employment %"),
        yaxis2=dict(title="Unemployment %", overlaying="y", side="right"),
        hovermode="x unified",
        height=420,
        legend=dict(orientation="h"),
    )
    return fig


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
    sexes = st.sidebar.multiselect("Sex", sex_opts, default=["Both sexes", "Male", "Female"])

    if dataset.startswith("QLF50"):
        age_opts = sorted(qlf50["age_group"].unique())
        edu_opts = sorted(qlf50["education"].unique())
        default_age = ["All ages"] if "All ages" in age_opts else age_opts[:1]
        default_edu = ["All levels"] if "All levels" in edu_opts else edu_opts[:1]
        ages = st.sidebar.multiselect("Age group", age_opts, default=default_age)
        edus = st.sidebar.multiselect("Education", edu_opts, default=default_edu)
        stats = ["Employment rate"]
        source = qlf50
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
        source = qlf51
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
        source = None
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
        avg = latest["rate_pct"].mean()
        c4.metric("Avg rate %", f"{avg:.1f}")

    color, title = pick_color(dataset, sexes, ages, edus, latest)

    tab1, tab2, tab3, tab4, tab5 = st.tabs(
        ["Trend (line)", "Area", "Latest bars", "Spread (box)", "Extra views"]
    )

    with tab1:
        st.plotly_chart(line_chart(df, color, title), use_container_width=True)

    with tab2:
        st.plotly_chart(area_chart(df, color, f"{title} – area"), use_container_width=True)

    with tab3:
        left, right = st.columns(2)
        # bars by sex / education / age depending on what's in the filtered frame
        with left:
            if df["sex"].nunique() > 1:
                fig = latest_bar(df, "sex", "Latest by sex")
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
            elif df["education"].nunique() > 1:
                fig = latest_bar(df, "education", "Latest by education")
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
            else:
                fig = latest_bar(df, "age_group", "Latest by age")
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
                else:
                    st.info("Pick more than one sex/age/education to see comparison bars.")
        with right:
            # second bar: prefer education if available
            if df["education"].nunique() > 1 and df["sex"].nunique() > 1:
                fig = latest_bar(df, "education", "Latest by education")
                if fig:
                    st.plotly_chart(fig, use_container_width=True)
            elif df["age_group"].nunique() > 1:
                fig = latest_bar(df, "age_group", "Latest by age")
                if fig:
                    st.plotly_chart(fig, use_container_width=True)

    with tab4:
        # distribution of rates over the selected window
        group = color if color in {"sex", "age_group", "education", "statistic"} else (
            "sex" if df["sex"].nunique() > 1 else "education" if df["education"].nunique() > 1 else "age_group"
        )
        fig = box_by_group(df, group, f"Rate spread by {group.replace('_', ' ')}")
        if fig:
            st.plotly_chart(fig, use_container_width=True)
        else:
            st.info("Need more than one group for a box plot.")

    with tab5:
        if dataset.startswith("Both"):
            # dual axis using the split frames
            emp_h = df[df["statistic"] == "Employment rate"]
            unemp_h = df[df["statistic"] == "Unemployment rate"]
            if not emp_h.empty and not unemp_h.empty:
                # if multiple sexes, keep Both sexes if present else first
                for series in (emp_h, unemp_h):
                    pass
                if "Both sexes" in emp_h["sex"].unique():
                    emp_h = emp_h[emp_h["sex"] == "Both sexes"]
                    unemp_h = unemp_h[unemp_h["sex"] == "Both sexes"]
                st.plotly_chart(
                    dual_axis_compare(emp_h, unemp_h, "Employment vs unemployment (dual axis)"),
                    use_container_width=True,
                )
        else:
            # heatmap from the full table (not only sidebar slice), last N years
            base = filter_years(source, last_n_years=last_n_years)
            stat = stats[0] if stats else base["statistic"].iloc[0]
            fig = heatmap_edu_age(base, stat, f"{stat}: education × age")
            if fig:
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.info("Not enough cells for a heatmap with the current data.")

            # change from first to last quarter (keep it simple: Both sexes if available)
            st.subheader("Change over the selected window")
            ch = df.copy()
            if "Both sexes" in ch["sex"].unique():
                ch = ch[ch["sex"] == "Both sexes"]
            first_q, last_q = ch["quarter"].min(), ch["quarter"].max()
            a = ch[ch["quarter"] == first_q]
            b = ch[ch["quarter"] == last_q]
            key_cols = [c for c in ["statistic", "sex", "age_group", "education"] if c in ch.columns]
            merged = a.merge(b, on=key_cols, suffixes=("_start", "_end"))
            if not merged.empty:
                merged["change_pp"] = merged["rate_pct_end"] - merged["rate_pct_start"]
                merged["label"] = merged[key_cols].astype(str).agg(" | ".join, axis=1)
                show = merged.sort_values("change_pp")
                fig = px.bar(
                    show,
                    x="change_pp",
                    y="label",
                    orientation="h",
                    title=f"Change (pp): {first_q} to {last_q}",
                    labels={"change_pp": "Change (pp)", "label": ""},
                )
                fig.update_layout(height=max(420, 28 * len(show)), showlegend=False)
                st.plotly_chart(fig, use_container_width=True)
            else:
                st.caption("No start/end overlap for a change chart with these filters.")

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
Charts:
- Trend line / area over quarters
- Latest-quarter bars
- Box plot for spread across the year window
- Extra: heatmap (education × age) or dual-axis compare / change bars

Data from CSO QLF50 and QLF51.
            """
        )


if __name__ == "__main__":
    main()
