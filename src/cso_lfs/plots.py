from __future__ import annotations

import matplotlib.pyplot as plt
import pandas as pd


def style_axes(ax, xlabel: str, ylabel: str, title: str) -> None:
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    ax.set_title(title)
    ax.grid(True, alpha=0.3)
    ax.tick_params(axis="x", rotation=45)


def line_by_group(
    df: pd.DataFrame,
    *,
    group_col: str,
    value_col: str = "rate_pct",
    time_col: str = "quarter",
    xlabel: str = "Quarter",
    ylabel: str = "Rate (%)",
    title: str = "",
    figsize: tuple[int, int] = (10, 5),
):
    fig, ax = plt.subplots(figsize=figsize)
    for key, part in df.groupby(group_col, sort=True):
        part = part.sort_values(time_col)
        ax.plot(part[time_col], part[value_col], marker="o", markersize=3, label=str(key))
    style_axes(ax, xlabel, ylabel, title)
    ax.legend(title=group_col.replace("_", " ").title(), fontsize=8)
    fig.tight_layout()
    return fig, ax


def bar_latest(
    df: pd.DataFrame,
    *,
    category_col: str,
    value_col: str = "rate_pct",
    xlabel: str = "",
    ylabel: str = "Rate (%)",
    title: str = "",
    figsize: tuple[int, int] = (9, 5),
):
    fig, ax = plt.subplots(figsize=figsize)
    plot_df = df.sort_values(value_col)
    ax.bar(plot_df[category_col], plot_df[value_col], color="#2c7bb6")
    style_axes(ax, xlabel or category_col.replace("_", " ").title(), ylabel, title)
    fig.tight_layout()
    return fig, ax
