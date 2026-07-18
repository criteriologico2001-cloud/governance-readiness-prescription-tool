"""Data loading helpers for the Governance Readiness Prescription Tool."""

from __future__ import annotations

import re
from pathlib import Path
from typing import Dict, List, Tuple

import pandas as pd

CRITERIA = ["G1", "G2", "G3", "G4", "G5", "G6"]

INDICATOR_NAMES: Dict[str, str] = {
    "I1": "Workforce Diversity",
    "I2": "Rational use of Water",
    "I3": "Responsible use of Energy",
    "I4": "Fair Labor and Decent Work",
    "I5": "Workforce Healthy and Safe Conditions",
    "I6": "Local Growth and Transport Optimization",
    "I7": "Circular Economy Practices Adoption",
    "I8": "Level of Waste that Threatens the Environment",
    "I9": "Level of Greenhouse Emissions",
    "I10": "Compliance",
}


def available_indicators(data_dir: str | Path = "data") -> List[str]:
    """Return indicator IDs with available Excel files."""
    data_path = Path(data_dir)
    found = []
    for path in data_path.glob("I*.xlsx"):
        match = re.match(r"I(\d+)\.xlsx$", path.name, re.IGNORECASE)
        if match:
            found.append(f"I{int(match.group(1))}")
    return sorted(found, key=lambda x: int(x[1:]))


def _find_cell(raw: pd.DataFrame, text: str) -> Tuple[int, int]:
    text_lower = text.lower()
    for r in range(raw.shape[0]):
        for c in range(raw.shape[1]):
            val = raw.iat[r, c]
            if isinstance(val, str) and text_lower in val.lower():
                return r, c
    raise ValueError(f"Could not find a cell containing {text!r}.")


def _find_g_columns(raw: pd.DataFrame) -> Dict[str, int]:
    """Locate columns for G1-G6 in the raw spreadsheet."""
    cols: Dict[str, int] = {}
    for r in range(raw.shape[0]):
        for c in range(raw.shape[1]):
            val = raw.iat[r, c]
            if isinstance(val, str):
                normalized = val.replace("\n", " ").strip()
                for g in CRITERIA:
                    if re.match(rf"^{g}\b", normalized, re.IGNORECASE):
                        cols[g] = c
        if all(g in cols for g in CRITERIA):
            return cols
    raise ValueError("Could not identify all G1-G6 governance-readiness columns.")


def load_indicator_file(path: str | Path) -> pd.DataFrame:
    """Load one indicator workbook and return clean practice-level data.

    This loader is intentionally tolerant of formatting differences in the
    source workbooks. It searches for the "Practices Recommended" column and
    the G1-G6 columns, then filters rows with numeric G1-G6 values.
    """
    path = Path(path)
    raw = pd.read_excel(path, sheet_name=0, header=None)

    header_row, practice_col = _find_cell(raw, "Practices Recommended")
    g_cols = _find_g_columns(raw)

    # Practice ID is normally the ID column immediately before the practice text.
    practice_id_col = None
    for c in range(practice_col - 1, -1, -1):
        val = raw.iat[header_row, c]
        if isinstance(val, str) and val.strip().lower() == "id":
            practice_id_col = c
            break
    if practice_id_col is None:
        practice_id_col = practice_col - 1

    # Metadata columns, if available in the standard GPM P5 layout.
    metadata = {
        "Impact Category ID": 1,
        "Category": 2,
        "Subcategory ID": 3,
        "Subcategory": 4,
        "Element ID": 5,
        "Element": 6,
    }

    indicator_id = path.stem.upper()
    data = raw.iloc[header_row + 1 :].copy()
    rows = []
    seq = 1
    last_meta = {k: None for k in metadata}

    for _, row in data.iterrows():
        # Forward-fill category metadata from the source layout.
        for label, col_idx in metadata.items():
            if col_idx < len(row) and pd.notna(row.iloc[col_idx]):
                last_meta[label] = row.iloc[col_idx]

        practice = row.iloc[practice_col] if practice_col < len(row) else None
        if pd.isna(practice) or str(practice).strip() == "":
            continue

        values = {}
        ok = True
        for g, col in g_cols.items():
            try:
                values[g] = float(row.iloc[col])
            except Exception:
                ok = False
                break
        if not ok:
            continue

        practice_id = row.iloc[practice_id_col] if practice_id_col < len(row) else None
        item = {
            "Indicator": indicator_id,
            "Indicator Name": INDICATOR_NAMES.get(indicator_id, indicator_id),
            "Alternative ID": f"{indicator_id}_A{seq:03d}",
            "Practice ID": str(practice_id).strip() if pd.notna(practice_id) else f"A{seq:03d}",
            "Practice": str(practice).strip(),
        }
        item.update(last_meta)
        item.update(values)
        rows.append(item)
        seq += 1

    df = pd.DataFrame(rows)
    if df.empty:
        raise ValueError(f"No valid practice rows found in {path.name}.")

    # Keep stable column order.
    cols = [
        "Indicator",
        "Indicator Name",
        "Alternative ID",
        "Practice ID",
        "Category",
        "Subcategory",
        "Element",
        "Practice",
        *CRITERIA,
    ]
    return df[[c for c in cols if c in df.columns]]


def load_indicator(indicator: str, data_dir: str | Path = "data") -> pd.DataFrame:
    """Load an indicator by ID (e.g., I1, I10)."""
    indicator = indicator.upper().strip()
    path = Path(data_dir) / f"{indicator}.xlsx"
    if not path.exists():
        raise FileNotFoundError(f"Indicator workbook not found: {path}")
    return load_indicator_file(path)
