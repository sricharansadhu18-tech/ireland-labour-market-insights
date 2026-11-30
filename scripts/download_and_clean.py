#!/usr/bin/env python3
"""Grab QLF50/QLF51 and save cleaned csvs."""

from __future__ import annotations

import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "src"))

from cso_lfs.load import download_datasets, load_both, save_processed


def main() -> None:
    paths = download_datasets()
    print("Downloaded:")
    for table, path in paths.items():
        print(f"  {table}: {path}")

    qlf50, qlf51 = load_both()
    out = save_processed(qlf50, qlf51)
    print(f"QLF50 cleaned rows: {len(qlf50)}")
    print(f"QLF51 cleaned rows: {len(qlf51)}")
    print("Wrote:")
    for name, path in out.items():
        print(f"  {name}: {path}")


if __name__ == "__main__":
    main()
