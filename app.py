from __future__ import annotations

from io import BytesIO
from pathlib import Path
from typing import Dict, Tuple

import pandas as pd
import plotly.express as px
import streamlit as st

from src.data_loader import CRITERIA, INDICATOR_NAMES, available_indicators, load_indicator
from src.fuzzy_topsis import (
    build_audit_tables,
    hybrid_weights,
    maturity_weight_details,
    normalize_weights,
    run_fuzzy_topsis,
    weights_from_governance_maturity,
)

st.set_page_config(
    page_title="Governance Readiness Prescription Tool",
    page_icon="📊",
    layout="wide",
)

DATA_DIR = Path(__file__).parent / "data"

CRITERION_LABELS = {
    "G1": "Stakeholder Engagement",
    "G2": "Leadership",
    "G3": "Data and Decisions",
    "G4": "Risk Governance",
    "G5": "Social Responsibility",
    "G6": "Viability and Performance over Time",
}

CRITERION_LABELS_PT = {
    "G1": "Engajamento das Partes Interessadas",
    "G2": "Liderança",
    "G3": "Dados e Decisões",
    "G4": "Governança de Riscos",
    "G5": "Responsabilidade Social",
    "G6": "Viabilidade e Desempenho ao Longo do Tempo",
}

TEXT = {
    "English": {
        "title": "Governance Readiness Prescription Tool",
        "caption": "Fuzzy TOPSIS with cost/readiness governance criteria and three weighting modes",
        "method_note": "Methodological note",
        "method_body": """
This prototype ranks sustainable project-management practices associated with each SDG adherence indicator.
The governance-readiness values $GT_{mg}$ are treated as **cost/readiness criteria**: higher values indicate
higher required governance maturity.

The app supports three weighting modes:

1. **Expert-based weights**: crisp governance-principle weights $w_g^{expert}$ obtained from the PCM survey.
2. **Organization maturity-based weights**: organization maturity levels $M_g$ are represented as triangular fuzzy numbers,
converted into fuzzy governance deficits, defuzzified, and normalized as $w_g^{org}$.
3. **Hybrid weights**: expert-based and organization-based weights are combined through
$w_g^{hybrid}=\alpha w_g^{expert}+(1-\alpha)w_g^{org}$.

The Fuzzy TOPSIS procedure follows a classical TOPSIS rationale extended to fuzzy data. FPIS and FNIS are defined
as **relative** reference points derived from the best and worst observed fuzzy weighted-normalized readiness values
among the candidate practices of the selected indicator.
        """,
        "inputs": "Inputs",
        "select_indicator": "Select SDG adherence indicator",
        "weighting_mode": "Weighting mode",
        "choose_mode": "Choose how the governance principle weights will be defined",
        "expert_mode": "Expert-based weights (PCM survey)",
        "org_mode": "Organization maturity-based weights",
        "hybrid_mode": "Hybrid weights (expert panel + organization maturity)",
        "expert_intro": "Enter the final PCM-derived weights when available. Default values are equal weights.",
        "org_intro": "Enter the organization's maturity level in each governance enabling principle.",
        "scale_caption": "Scale: 1 = limited maturity; 5 = optimizing maturity.",
        "hybrid_intro": "Enter expert-based weights and the organization's maturity profile. Alpha controls the influence of the expert panel.",
        "alpha": "Expert panel influence α",
        "alpha_help": "α = 1 uses only expert-based weights; α = 0 uses only organization maturity-based weights.",
        "raw_weight_sum": "Raw expert weight sum",
        "normalize_info": "Weights will be normalized internally to sum 1.000000.",
        "weights_used": "Weights used",
        "weight_sum_used": "Weight sum used",
        "run": "Run Fuzzy TOPSIS",
        "input_practices": "Input practices",
        "loaded": "Loaded",
        "candidate_practices": "candidate practices.",
        "ranking": "Prescriptive ranking",
        "practices": "Practices",
        "top_cc": "Top CC",
        "lowest_cc": "Lowest CC",
        "weight_sum": "Weight sum",
        "mode": "Weighting mode",
        "chart_n": "Number of practices in the chart",
        "chart_title": "Top {n} practices by closeness coefficient",
        "chart_y": "Practice",
        "chart_x": "Closeness coefficient (CC)",
        "audit": "Audit tables: weights, fuzzified, normalized, weighted matrices and ideal solutions",
        "download": "Download ranking and audit workbook",
        "no_files": "No indicator workbooks were found in the data folder.",
        "could_not_load": "Could not load",
        "calc_failed": "Fuzzy TOPSIS calculation failed",
        "transform_expert": "PCM-derived weights normalized to sum 1",
        "transform_org": "Maturity levels as TFNs; fuzzy deficits; centroid defuzzification; normalized deficits",
        "transform_hybrid": "Convex combination: alpha * expert weights + (1-alpha) * organization maturity-based weights",
        "org_formula_caption": "Transformation used: M_g → M~_g → D~_g → D^c_g → w_g^org.",
        "hybrid_formula_caption": "Hybrid transformation used: w_g^hybrid = α w_g^expert + (1-α) w_g^org.",
        "language": "Language / Idioma",
        "language_option": "English",
    },
    "Português": {
        "title": "Governance Readiness Prescription Tool",
        "caption": "Fuzzy TOPSIS com critérios de governança tratados como custo/readiness e três modos de ponderação",
        "method_note": "Nota metodológica",
        "method_body": """
Este protótipo ranqueia práticas de gerenciamento sustentável de projetos associadas a cada indicador de aderência aos ODS.
Os valores de readiness de governança $GT_{mg}$ são tratados como **critérios de custo/readiness**: valores mais altos indicam
maior maturidade de governança requerida para implementar uma prática.

O app suporta três modos de ponderação:

1. **Pesos baseados em especialistas**: pesos crisp $w_g^{expert}$ obtidos pelo painel de especialistas via PCM.
2. **Pesos baseados na maturidade organizacional**: níveis de maturidade $M_g$ são representados como números fuzzy triangulares,
convertidos em déficits fuzzy de governança, defuzzificados e normalizados como $w_g^{org}$.
3. **Pesos híbridos**: os pesos de especialistas e os pesos organizacionais são combinados por
$w_g^{hybrid}=\alpha w_g^{expert}+(1-\alpha)w_g^{org}$.

O procedimento Fuzzy TOPSIS segue a racionalidade clássica do TOPSIS estendida a dados fuzzy. FPIS e FNIS são definidos
como pontos de referência **relativos**, derivados dos melhores e piores valores fuzzy ponderados e normalizados observados
entre as práticas candidatas do indicador selecionado.
        """,
        "inputs": "Entradas",
        "select_indicator": "Selecione o indicador de aderência aos ODS",
        "weighting_mode": "Modo de ponderação",
        "choose_mode": "Escolha como os pesos dos princípios de governança serão definidos",
        "expert_mode": "Pesos baseados em especialistas (survey PCM)",
        "org_mode": "Pesos baseados na maturidade organizacional",
        "hybrid_mode": "Pesos híbridos (painel de especialistas + maturidade organizacional)",
        "expert_intro": "Informe os pesos finais derivados do PCM quando disponíveis. Os valores padrão são pesos iguais.",
        "org_intro": "Informe o nível de maturidade da organização em cada princípio viabilizador de governança.",
        "scale_caption": "Escala: 1 = maturidade limitada; 5 = maturidade otimizante.",
        "hybrid_intro": "Informe os pesos especialistas e o perfil de maturidade da organização. Alfa controla a influência do painel de especialistas.",
        "alpha": "Influência do painel de especialistas α",
        "alpha_help": "α = 1 usa apenas pesos especialistas; α = 0 usa apenas pesos derivados da maturidade organizacional.",
        "raw_weight_sum": "Soma bruta dos pesos especialistas",
        "normalize_info": "Os pesos serão normalizados internamente para somar 1,000000.",
        "weights_used": "Pesos utilizados",
        "weight_sum_used": "Soma dos pesos utilizados",
        "run": "Executar Fuzzy TOPSIS",
        "input_practices": "Práticas de entrada",
        "loaded": "Foram carregadas",
        "candidate_practices": "práticas candidatas.",
        "ranking": "Ranking prescritivo",
        "practices": "Práticas",
        "top_cc": "Maior CC",
        "lowest_cc": "Menor CC",
        "weight_sum": "Soma dos pesos",
        "mode": "Modo de ponderação",
        "chart_n": "Número de práticas no gráfico",
        "chart_title": "Top {n} práticas por coeficiente de proximidade",
        "chart_y": "Prática",
        "chart_x": "Coeficiente de proximidade (CC)",
        "audit": "Tabelas de auditoria: pesos, matrizes fuzzificada, normalizada, ponderada e soluções ideais",
        "download": "Baixar planilha de ranking e auditoria",
        "no_files": "Nenhum arquivo de indicador foi encontrado na pasta data.",
        "could_not_load": "Não foi possível carregar",
        "calc_failed": "Falha no cálculo Fuzzy TOPSIS",
        "transform_expert": "Pesos derivados do PCM normalizados para soma 1",
        "transform_org": "Níveis de maturidade como TFNs; déficits fuzzy; defuzzificação por centroide; déficits normalizados",
        "transform_hybrid": "Combinação convexa: alfa * pesos especialistas + (1-alfa) * pesos derivados da maturidade organizacional",
        "org_formula_caption": "Transformação utilizada: M_g → M~_g → D~_g → D^c_g → w_g^org.",
        "hybrid_formula_caption": "Transformação híbrida utilizada: w_g^hybrid = α w_g^expert + (1-α) w_g^org.",
        "language": "Language / Idioma",
        "language_option": "Português",
    },
}

MODE_KEYS = ["expert", "organization", "hybrid"]


def t(key: str, lang: str) -> str:
    return TEXT[lang][key]


def fmt_tfn(value: Tuple[float, float, float] | object) -> str:
    if isinstance(value, tuple):
        return f"({value[0]:.2f}, {value[1]:.2f}, {value[2]:.2f})"
    return ""


def criterion_label(c: str, lang: str) -> str:
    return CRITERION_LABELS_PT[c] if lang == "Português" else CRITERION_LABELS[c]


with st.sidebar:
    language = st.selectbox("Language / Idioma", ["Português", "English"], index=0)

st.title(t("title", language))
st.caption(t("caption", language))

with st.expander(t("method_note", language), expanded=False):
    st.markdown(t("method_body", language))

indicators = available_indicators(DATA_DIR)
if not indicators:
    st.error(t("no_files", language))
    st.stop()

with st.sidebar:
    st.header(t("inputs", language))
    selected = st.selectbox(
        t("select_indicator", language),
        indicators,
        format_func=lambda x: f"{x} — {INDICATOR_NAMES.get(x, x)}",
    )

    st.subheader(t("weighting_mode", language))
    mode_labels = {
        "expert": t("expert_mode", language),
        "organization": t("org_mode", language),
        "hybrid": t("hybrid_mode", language),
    }
    mode_key = st.radio(
        t("choose_mode", language),
        MODE_KEYS,
        index=0,
        format_func=lambda k: mode_labels[k],
    )

    default_weight = 1.0 / len(CRITERIA)
    expert_raw_weights: Dict[str, float] | None = None
    expert_weights: Dict[str, float] | None = None
    maturity_profile: Dict[str, float] | None = None
    org_weights: Dict[str, float] | None = None
    org_details_rows: list[dict[str, object]] = []
    alpha_value: float | None = None

    if mode_key in {"expert", "hybrid"}:
        st.write(t("expert_intro", language) if mode_key == "expert" else t("hybrid_intro", language))
        expert_raw_weights = {}
        for c in CRITERIA:
            expert_raw_weights[c] = st.number_input(
                f"w_{c} — {criterion_label(c, language)}",
                min_value=0.0,
                max_value=1.0,
                value=default_weight,
                step=0.0001,
                format="%.6f",
            )
        total_weight = sum(expert_raw_weights.values())
        expert_weights = normalize_weights(expert_raw_weights) if total_weight > 0 else expert_raw_weights
        st.metric(t("raw_weight_sum", language), f"{total_weight:.6f}")
        if abs(total_weight - 1.0) > 1e-6 and total_weight > 0:
            st.info(t("normalize_info", language))

    if mode_key in {"organization", "hybrid"}:
        if mode_key == "organization":
            st.write(t("org_intro", language))
        st.caption(t("scale_caption", language))
        maturity_profile = {}
        for c in CRITERIA:
            maturity_profile[c] = float(
                st.slider(
                    f"M_{c} — {criterion_label(c, language)}",
                    min_value=1,
                    max_value=5,
                    value=3,
                    step=1,
                )
            )
        org_details_rows = maturity_weight_details(maturity_profile)
        org_weights = weights_from_governance_maturity(maturity_profile)
        st.caption(t("org_formula_caption", language))

    if mode_key == "expert":
        assert expert_weights is not None
        final_weights = normalize_weights(expert_weights)
        transformation_label = t("transform_expert", language)
    elif mode_key == "organization":
        assert org_weights is not None
        final_weights = normalize_weights(org_weights)
        transformation_label = t("transform_org", language)
    else:
        assert expert_weights is not None and org_weights is not None
        alpha_value = st.slider(
            t("alpha", language),
            min_value=0.0,
            max_value=1.0,
            value=0.5,
            step=0.05,
            help=t("alpha_help", language),
        )
        final_weights = hybrid_weights(expert_weights, org_weights, alpha_value)
        transformation_label = t("transform_hybrid", language)
        st.caption(t("hybrid_formula_caption", language))

    org_details_by_criterion = {str(row["Criterion"]): row for row in org_details_rows}
    weights_table = pd.DataFrame(
        [
            {
                "Criterion": c,
                "Governance enabling principle": criterion_label(c, language),
                "Expert weight": None if expert_weights is None else expert_weights[c],
                "Maturity level M_g": None if maturity_profile is None else maturity_profile[c],
                "Maturity TFN": None if c not in org_details_by_criterion else fmt_tfn(org_details_by_criterion[c]["Maturity TFN"]),
                "Deficit TFN": None if c not in org_details_by_criterion else fmt_tfn(org_details_by_criterion[c]["Deficit TFN"]),
                "Defuzzified deficit D_c": None if c not in org_details_by_criterion else org_details_by_criterion[c]["Defuzzified deficit"],
                "Organization weight": None if org_weights is None else org_weights[c],
                "Alpha": alpha_value,
                "Final weight used": final_weights[c],
            }
            for c in CRITERIA
        ]
    )

    st.subheader(t("weights_used", language))
    st.dataframe(
        weights_table,
        use_container_width=True,
        hide_index=True,
        column_config={
            "Expert weight": st.column_config.NumberColumn("Expert weight", format="%.6f"),
            "Maturity level M_g": st.column_config.NumberColumn("Maturity level M_g", format="%.0f"),
            "Defuzzified deficit D_c": st.column_config.NumberColumn("Defuzzified deficit D_c", format="%.6f"),
            "Organization weight": st.column_config.NumberColumn("Organization weight", format="%.6f"),
            "Alpha": st.column_config.NumberColumn("Alpha", format="%.2f"),
            "Final weight used": st.column_config.NumberColumn("Final weight used", format="%.6f"),
        },
    )
    st.metric(t("weight_sum_used", language), f"{sum(final_weights.values()):.6f}")

    run_button = st.button(t("run", language), type="primary")

try:
    practices = load_indicator(selected, DATA_DIR)
except Exception as exc:
    st.error(f"{t('could_not_load', language)} {selected}: {exc}")
    st.stop()

st.subheader(f"{t('input_practices', language)} — {selected}: {INDICATOR_NAMES.get(selected, selected)}")
st.write(f"{t('loaded', language)} **{len(practices)}** {t('candidate_practices', language)}")
st.dataframe(practices, use_container_width=True, hide_index=True)

# Run automatically on first load and whenever inputs change.
if run_button or True:
    try:
        ranking, artifacts = run_fuzzy_topsis(practices, final_weights)
    except Exception as exc:
        st.error(f"{t('calc_failed', language)}: {exc}")
        st.stop()

    st.subheader(t("ranking", language))

    kpi_cols = st.columns(5)
    kpi_cols[0].metric(t("practices", language), len(ranking))
    kpi_cols[1].metric(t("top_cc", language), f"{ranking['CC'].max():.6f}")
    kpi_cols[2].metric(t("lowest_cc", language), f"{ranking['CC'].min():.6f}")
    kpi_cols[3].metric(t("weight_sum", language), f"{sum(final_weights.values()):.6f}")
    kpi_cols[4].metric(t("mode", language), mode_labels[mode_key])

    display_cols = [
        "Implementation Order",
        "Rank",
        "Alternative ID",
        "Practice ID",
        "Practice",
        *CRITERIA,
        "FGTm",
        "Readiness Category",
        "d_plus",
        "d_minus",
        "CC",
    ]
    display_cols = [c for c in display_cols if c in ranking.columns]
    st.dataframe(
        ranking[display_cols],
        use_container_width=True,
        hide_index=True,
        column_config={
            "CC": st.column_config.NumberColumn("CC", format="%.6f"),
            "d_plus": st.column_config.NumberColumn("d+", format="%.6f"),
            "d_minus": st.column_config.NumberColumn("d-", format="%.6f"),
            "FGTm": st.column_config.NumberColumn("FGTm", format="%.4f"),
        },
    )

    top_n = st.slider(t("chart_n", language), 5, min(30, len(ranking)), min(15, len(ranking)))
    chart_df = ranking.head(top_n).copy()
    chart_df["Label"] = chart_df["Alternative ID"] + " — " + chart_df["Practice ID"].astype(str)
    fig = px.bar(
        chart_df.sort_values("CC", ascending=True),
        x="CC",
        y="Label",
        orientation="h",
        hover_data=["Practice", "FGTm", "Readiness Category"],
        title=t("chart_title", language).format(n=top_n),
    )
    fig.update_layout(yaxis_title=t("chart_y", language), xaxis_title=t("chart_x", language))
    st.plotly_chart(fig, use_container_width=True)

    with st.expander(t("audit", language)):
        audit_tables = build_audit_tables(practices, artifacts)
        audit_tables = {"Weights_Used": weights_table, **audit_tables}
        tabs = st.tabs(list(audit_tables.keys()))
        for tab, (name, df) in zip(tabs, audit_tables.items()):
            with tab:
                st.dataframe(df, use_container_width=True, hide_index=True)

    def make_excel_download() -> bytes:
        output = BytesIO()
        audit_tables = build_audit_tables(practices, artifacts)
        metadata = pd.DataFrame(
            [
                {"Field": "Indicator", "Value": selected},
                {"Field": "Indicator name", "Value": INDICATOR_NAMES.get(selected, selected)},
                {"Field": "Language", "Value": language},
                {"Field": "Weighting mode", "Value": mode_labels[mode_key]},
                {"Field": "Weight transformation", "Value": transformation_label},
                {"Field": "Alpha", "Value": "" if alpha_value is None else alpha_value},
                {"Field": "FPIS/FNIS", "Value": "Relative to best/worst observed fuzzy weighted-normalized values"},
            ]
        )
        with pd.ExcelWriter(output, engine="xlsxwriter") as writer:
            metadata.to_excel(writer, sheet_name="Metadata", index=False)
            weights_table.to_excel(writer, sheet_name="Weights", index=False)
            practices.to_excel(writer, sheet_name="Input_Practices", index=False)
            ranking.to_excel(writer, sheet_name="Ranking", index=False)
            for name, df in audit_tables.items():
                df.to_excel(writer, sheet_name=name[:31], index=False)

            workbook = writer.book
            header_fmt = workbook.add_format({"bold": True, "bg_color": "#1F4E78", "font_color": "#FFFFFF"})
            number_fmt = workbook.add_format({"num_format": "0.000000"})
            for _, worksheet in writer.sheets.items():
                worksheet.freeze_panes(1, 0)
                worksheet.set_row(0, None, header_fmt)
                worksheet.set_column(0, 0, 18)
                worksheet.set_column(1, 3, 24)
                worksheet.set_column(4, 7, 34)
                worksheet.set_column(8, 40, 12, number_fmt)
        return output.getvalue()

    st.download_button(
        t("download", language),
        data=make_excel_download(),
        file_name=f"{selected}_fuzzy_topsis_ranking_{mode_key}.xlsx",
        mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
    )
