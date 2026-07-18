"""Fuzzy TOPSIS engine for the Governance Readiness Prescription Tool.

The procedure follows a classical TOPSIS rationale extended to fuzzy data:
FPIS/FNIS are defined relatively from the best/worst observed fuzzy
weighted-normalized readiness values among the alternatives under analysis.

Criteria G1-G6 are treated as cost/readiness criteria: higher GTmg values
mean greater governance maturity required to implement a practice.

Weighting modes supported by the app:
1. Expert-based weights obtained from a PCM expert panel.
2. Organization maturity-based weights derived from maturity levels M_g,
   represented as triangular fuzzy numbers, converted into fuzzy governance
   deficits, defuzzified and normalized.
3. Hybrid weights combining expert-based and organization-based weights through
   a convex coefficient alpha.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Dict, Iterable, List, Mapping, Tuple

import numpy as np
import pandas as pd

TFN = Tuple[float, float, float]

DEFAULT_SCALE: Dict[int, TFN] = {
    1: (1.0, 1.0, 2.0),
    2: (1.0, 2.0, 3.0),
    3: (2.0, 3.0, 4.0),
    4: (3.0, 4.0, 5.0),
    5: (4.0, 5.0, 5.0),
}

# Same triangular scale is used for maturity assessment in the organization-
# based weighting mode.
DEFAULT_MATURITY_SCALE: Dict[int, TFN] = DEFAULT_SCALE.copy()

CRITERIA = ["G1", "G2", "G3", "G4", "G5", "G6"]


@dataclass(frozen=True)
class TopsisArtifacts:
    """Intermediate matrices useful for audit and export."""

    fuzzified: Dict[str, np.ndarray]
    normalized: Dict[str, np.ndarray]
    weighted: Dict[str, np.ndarray]
    fpis: Dict[str, TFN]
    fnis: Dict[str, TFN]


def normalize_weights(weights: Mapping[str, float], criteria: Iterable[str] = CRITERIA) -> Dict[str, float]:
    """Return a normalized weight vector with sum equal to 1.

    Raises
    ------
    ValueError
        If any required criterion is missing, if values are negative, or if
        the total weight is zero.
    """
    normalized_input: Dict[str, float] = {}
    criteria_list = list(criteria)
    for c in criteria_list:
        if c not in weights:
            raise ValueError(f"Missing weight for criterion {c}.")
        value = float(weights[c])
        if value < 0:
            raise ValueError(f"Weight for criterion {c} must be non-negative.")
        normalized_input[c] = value

    total = sum(normalized_input.values())
    if total <= 0:
        raise ValueError("The sum of weights must be greater than zero.")
    return {c: normalized_input[c] / total for c in criteria_list}


def maturity_tfn(value: float, scale: Mapping[int, TFN] = DEFAULT_MATURITY_SCALE) -> TFN:
    """Map an organizational maturity level M_g to a triangular fuzzy number."""
    if pd.isna(value):
        raise ValueError("Maturity value cannot be missing.")
    rounded = int(round(float(value)))
    if rounded not in scale:
        raise ValueError(f"Maturity value {value!r} is outside the supported scale: {sorted(scale)}")
    return scale[rounded]


def fuzzy_deficit_from_maturity(maturity: TFN, upper_bound_plus_residual: float = 6.0) -> TFN:
    """Convert fuzzy maturity M=(l,m,u) into fuzzy governance deficit.

    For the 1-5 scale with residual deficit at level 5, the transformation is:
        D = 6 - M
    Because M is triangular, the order is inverted:
        D = (6-u, 6-m, 6-l)
    """
    l, m, u = maturity
    constant = float(upper_bound_plus_residual)
    deficit = (constant - u, constant - m, constant - l)
    if any(v < 0 for v in deficit):
        raise ValueError("Deficit values must be non-negative. Check the maturity scale and transformation constant.")
    return deficit


def defuzzify_tfn(value: TFN) -> float:
    """Defuzzify a triangular fuzzy number by the centroid method."""
    return float(sum(value) / 3.0)


def weights_from_governance_maturity(
    maturity: Mapping[str, float],
    criteria: Iterable[str] = CRITERIA,
    scale: Mapping[int, TFN] = DEFAULT_MATURITY_SCALE,
    upper_bound_plus_residual: float = 6.0,
) -> Dict[str, float]:
    """Convert an organization's governance maturity profile into crisp weights.

    The app treats G1-G6 as cost/readiness criteria. Therefore, a governance
    principle with lower organizational maturity receives a higher relative
    weight as an implementation constraint.

    Transformation:
        M_g -> M~_g = (l,m,u)
        D~_g = (6-u, 6-m, 6-l)
        D^c_g = (l_D + m_D + u_D) / 3
        w^org_g = D^c_g / sum(D^c_g)

    Returns
    -------
    dict
        Normalized maturity-based weights w_g^org.
    """
    details = maturity_weight_details(maturity, criteria, scale, upper_bound_plus_residual)
    deficits = {row["Criterion"]: row["Defuzzified deficit"] for row in details}
    return normalize_weights(deficits, criteria)


def maturity_weight_details(
    maturity: Mapping[str, float],
    criteria: Iterable[str] = CRITERIA,
    scale: Mapping[int, TFN] = DEFAULT_MATURITY_SCALE,
    upper_bound_plus_residual: float = 6.0,
) -> List[Dict[str, object]]:
    """Return audit details for organization maturity-based weights."""
    criteria_list = list(criteria)
    rows: List[Dict[str, object]] = []
    raw_deficits: Dict[str, float] = {}

    for c in criteria_list:
        if c not in maturity:
            raise ValueError(f"Missing maturity value for criterion {c}.")
        value = float(maturity[c])
        if value < min(scale) or value > max(scale):
            raise ValueError(f"Maturity for criterion {c} must be between {min(scale)} and {max(scale)}.")
        m_tfn = maturity_tfn(value, scale)
        d_tfn = fuzzy_deficit_from_maturity(m_tfn, upper_bound_plus_residual)
        d_c = defuzzify_tfn(d_tfn)
        raw_deficits[c] = d_c
        rows.append(
            {
                "Criterion": c,
                "Maturity level": int(round(value)),
                "Maturity TFN": m_tfn,
                "Deficit TFN": d_tfn,
                "Defuzzified deficit": d_c,
            }
        )

    org_weights = normalize_weights(raw_deficits, criteria_list)
    for row in rows:
        row["Organization weight"] = org_weights[str(row["Criterion"])]
    return rows


def hybrid_weights(
    expert_weights: Mapping[str, float],
    organization_weights: Mapping[str, float],
    alpha: float,
    criteria: Iterable[str] = CRITERIA,
) -> Dict[str, float]:
    """Combine expert-based and organization-based weights.

    alpha represents the influence of the expert panel:
        w_hybrid = alpha * w_expert + (1-alpha) * w_org
    """
    if alpha < 0 or alpha > 1:
        raise ValueError("alpha must be between 0 and 1.")
    criteria_list = list(criteria)
    w_expert = normalize_weights(expert_weights, criteria_list)
    w_org = normalize_weights(organization_weights, criteria_list)
    combined = {c: alpha * w_expert[c] + (1.0 - alpha) * w_org[c] for c in criteria_list}
    return normalize_weights(combined, criteria_list)


def fuzzy_from_readiness(value: float, scale: Mapping[int, TFN] = DEFAULT_SCALE) -> TFN:
    """Map a crisp governance-readiness level to a triangular fuzzy number."""
    if pd.isna(value):
        raise ValueError("Readiness value cannot be missing.")
    rounded = int(round(float(value)))
    if rounded not in scale:
        raise ValueError(f"Readiness value {value!r} is outside the supported scale: {sorted(scale)}")
    return scale[rounded]


def vertex_distance(a: np.ndarray, b: np.ndarray) -> np.ndarray:
    """Vertex distance between triangular fuzzy numbers.

    Parameters
    ----------
    a, b
        Arrays ending in dimension 3, representing (l, m, u).
    """
    return np.sqrt(np.mean((a - b) ** 2, axis=-1))


def categorize_fgtm(fgtm: float) -> str:
    """Classify FGTm into governance-readiness bands."""
    rounded = round(float(fgtm), 2)
    if rounded <= 2.33:
        return "Basic Governance Readiness"
    if rounded <= 3.67:
        return "Structured Governance Readiness"
    return "Strategic Governance Readiness"


def run_fuzzy_topsis(
    practices: pd.DataFrame,
    weights: Mapping[str, float],
    criteria: List[str] | None = None,
    scale: Mapping[int, TFN] = DEFAULT_SCALE,
) -> Tuple[pd.DataFrame, TopsisArtifacts]:
    """Run cost/readiness Fuzzy TOPSIS for a set of practices.

    Parameters
    ----------
    practices
        DataFrame containing columns for G1-G6 and practice metadata.
    weights
        Crisp weights wg for each governance enabling principle.
    criteria
        Criteria columns to consider. Defaults to G1-G6.
    scale
        Mapping from crisp readiness levels to triangular fuzzy numbers.

    Returns
    -------
    ranking, artifacts
        Ranking DataFrame and intermediate matrices for audit/export.
    """
    criteria = criteria or CRITERIA
    w = normalize_weights(weights, criteria)

    if practices.empty:
        raise ValueError("No practice rows were provided.")
    missing_cols = [c for c in criteria if c not in practices.columns]
    if missing_cols:
        raise ValueError(f"Missing criteria columns: {missing_cols}")

    # 1. Fuzzification: x_mg = (l, m, u)
    fuzzified: Dict[str, np.ndarray] = {}
    for c in criteria:
        fuzzified[c] = np.array([fuzzy_from_readiness(v, scale) for v in practices[c]], dtype=float)

    # 2. Cost/readiness normalization:
    # r_mg = (a_g^- / u_mg, a_g^- / m_mg, a_g^- / l_mg), where a_g^- = min_i(l_mg).
    normalized: Dict[str, np.ndarray] = {}
    for c in criteria:
        x = fuzzified[c]
        a_min = float(np.min(x[:, 0]))
        normalized[c] = np.column_stack([a_min / x[:, 2], a_min / x[:, 1], a_min / x[:, 0]])

    # 3. Weighted normalized fuzzy matrix: v_mg = wg * r_mg.
    weighted: Dict[str, np.ndarray] = {}
    for c in criteria:
        weighted[c] = normalized[c] * w[c]

    # 4. Relative FPIS/FNIS from the evaluated alternatives.
    # Since cost criteria were inverted by cost normalization, larger weighted values are preferred.
    fpis: Dict[str, TFN] = {}
    fnis: Dict[str, TFN] = {}
    for c in criteria:
        v = weighted[c]
        fpis[c] = tuple(np.max(v, axis=0).tolist())  # type: ignore[assignment]
        fnis[c] = tuple(np.min(v, axis=0).tolist())  # type: ignore[assignment]

    # 5. Distances to FPIS and FNIS, summed across criteria.
    d_plus = np.zeros(len(practices), dtype=float)
    d_minus = np.zeros(len(practices), dtype=float)
    for c in criteria:
        v = weighted[c]
        d_plus += vertex_distance(v, np.array(fpis[c], dtype=float))
        d_minus += vertex_distance(v, np.array(fnis[c], dtype=float))

    denominator = d_plus + d_minus
    cc = np.divide(d_minus, denominator, out=np.zeros_like(d_minus), where=denominator != 0)

    result = practices.copy()
    result["FGTm"] = result[criteria].astype(float).mean(axis=1).round(4)
    result["Readiness Category"] = result["FGTm"].apply(categorize_fgtm)
    result["d_plus"] = d_plus
    result["d_minus"] = d_minus
    result["CC"] = cc
    # Equivalent to Excel's rank descending: 1 + count of alternatives with larger CC.
    result["Rank"] = result["CC"].rank(ascending=False, method="min").astype(int)
    result = result.sort_values(["Rank", "CC"], ascending=[True, False]).reset_index(drop=True)
    result.insert(0, "Implementation Order", range(1, len(result) + 1))

    artifacts = TopsisArtifacts(
        fuzzified=fuzzified,
        normalized=normalized,
        weighted=weighted,
        fpis=fpis,
        fnis=fnis,
    )
    return result, artifacts


def build_audit_tables(practices: pd.DataFrame, artifacts: TopsisArtifacts, criteria: List[str] | None = None) -> Dict[str, pd.DataFrame]:
    """Create tabular audit views of intermediate fuzzy matrices."""
    criteria = criteria or CRITERIA
    base_cols = [c for c in ["Alternative ID", "Practice ID", "Practice"] if c in practices.columns]
    base = practices[base_cols].copy()
    tables: Dict[str, pd.DataFrame] = {}

    for name, matrix in [
        ("Fuzzified", artifacts.fuzzified),
        ("Normalized", artifacts.normalized),
        ("Weighted", artifacts.weighted),
    ]:
        df = base.copy()
        for c in criteria:
            arr = matrix[c]
            df[f"{c}_l"] = arr[:, 0]
            df[f"{c}_m"] = arr[:, 1]
            df[f"{c}_u"] = arr[:, 2]
        tables[name] = df

    ideal_rows = []
    for c in criteria:
        ideal_rows.append({"Criterion": c, "Solution": "FPIS", "l": artifacts.fpis[c][0], "m": artifacts.fpis[c][1], "u": artifacts.fpis[c][2]})
        ideal_rows.append({"Criterion": c, "Solution": "FNIS", "l": artifacts.fnis[c][0], "m": artifacts.fnis[c][1], "u": artifacts.fnis[c][2]})
    tables["Ideal_Solutions"] = pd.DataFrame(ideal_rows)
    return tables
