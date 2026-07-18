# Methodological note — Governance Readiness Prescription Tool v3

## English

The tool operationalizes a Fuzzy TOPSIS prescription procedure for prioritizing sustainable project-management practices associated with SDG adherence indicators. The governance-readiness values of the practices are treated as cost/readiness criteria, meaning that higher values indicate higher governance maturity required for implementation.

### Criteria

The six governance enabling principles are used as criteria:

- G1 — Stakeholder Engagement
- G2 — Leadership
- G3 — Data and Decisions
- G4 — Risk Governance
- G5 — Social Responsibility
- G6 — Viability and Performance over Time

### Fuzzification of practice readiness

Each governance-readiness level is mapped to a triangular fuzzy number:

| Level | TFN |
|---|---|
| 1 | (1, 1, 2) |
| 2 | (1, 2, 3) |
| 3 | (2, 3, 4) |
| 4 | (3, 4, 5) |
| 5 | (4, 5, 5) |

### Cost/readiness normalization

Because G1-G6 are cost/readiness criteria, the fuzzy normalization follows the cost-criterion logic:

\[
\tilde{r}_{mg}=\left(\frac{l_g^-}{u_{mg}},\frac{l_g^-}{m_{mg}},\frac{l_g^-}{l_{mg}}\right)
\]

where \(l_g^-\) is the lowest observed lower bound for criterion \(g\).

### Weighting modes

#### 1. Expert-based weights

The vector \(w_g^{expert}\) represents the aggregated judgment of the expert panel obtained through the Paired Comparison Method.

#### 2. Organization maturity-based weights

The organization assesses its maturity \(M_g\) in each governance enabling principle. Each maturity level is represented as a triangular fuzzy number:

\[
M_g \rightarrow \tilde{M}_g=(l_g,m_g,u_g)
\]

The fuzzy governance deficit is calculated as:

\[
\tilde{D}_g=(6-u_g,6-m_g,6-l_g)
\]

The deficit is defuzzified by the centroid method:

\[
D_g^c=\frac{l_D+m_D+u_D}{3}
\]

The organization-based weight is then obtained by normalization:

\[
w_g^{org}=\frac{D_g^c}{\sum_gD_g^c}
\]

This means that weaker governance principles receive higher weights as contextual implementation constraints.

#### 3. Hybrid weights

The hybrid mode combines expert-based and organization-based weights through a convex coefficient alpha:

\[
w_g^{hybrid}=\alpha w_g^{expert}+(1-\alpha)w_g^{org}
\]

Alpha represents the relative influence of the expert panel. This mode supports scenario analysis between normative expert judgment and organization-specific governance readiness constraints.

### Fuzzy TOPSIS ranking

The weighted normalized matrix is computed as:

\[
\tilde{v}_{mg}=w_g\times\tilde{r}_{mg}
\]

FPIS and FNIS are defined relatively from the best and worst observed fuzzy weighted-normalized values among the alternatives of the selected indicator. Distances are calculated using the vertex method, and the closeness coefficient is:

\[
CC_m=\frac{d_m^-}{d_m^+ + d_m^-}
\]

Practices with higher \(CC_m\) are ranked as more suitable for implementation under the selected weighting scenario.

### References supporting the weighting strategy

The use of different sources of weights and their integration is aligned with prior MCDM research on subjective, objective and combined weighting schemes, including Ma, Fan and Huang (1999), Wang and Lee (2009), Ding (2011), Zoraghi et al. (2013), Zha et al. (2020), and Chen (2021). In the present tool, the distinction is adapted to combine expert-derived normative priorities and organization-specific readiness constraints.

---

# Nota metodológica — Governance Readiness Prescription Tool v3

## Português

A ferramenta operacionaliza um procedimento prescritivo Fuzzy TOPSIS para priorizar práticas de gerenciamento sustentável de projetos associadas aos indicadores de aderência aos ODS. Os valores de readiness de governança das práticas são tratados como critérios de custo/readiness, isto é, valores mais altos indicam maior maturidade de governança requerida para implementação.

### Critérios

Os seis princípios viabilizadores de governança são utilizados como critérios:

- G1 — Engajamento das Partes Interessadas
- G2 — Liderança
- G3 — Dados e Decisões
- G4 — Governança de Riscos
- G5 — Responsabilidade Social
- G6 — Viabilidade e Desempenho ao Longo do Tempo

### Fuzzificação do readiness das práticas

Cada nível de readiness de governança é mapeado para um número fuzzy triangular:

| Nível | TFN |
|---|---|
| 1 | (1, 1, 2) |
| 2 | (1, 2, 3) |
| 3 | (2, 3, 4) |
| 4 | (3, 4, 5) |
| 5 | (4, 5, 5) |

### Normalização de custo/readiness

Como G1-G6 são critérios de custo/readiness, a normalização fuzzy segue a lógica de critérios de custo:

\[
\tilde{r}_{mg}=\left(\frac{l_g^-}{u_{mg}},\frac{l_g^-}{m_{mg}},\frac{l_g^-}{l_{mg}}\right)
\]

onde \(l_g^-\) é o menor limite inferior observado para o critério \(g\).

### Modos de ponderação

#### 1. Pesos baseados em especialistas

O vetor \(w_g^{expert}\) representa o julgamento agregado do painel de especialistas obtido pelo Paired Comparison Method.

#### 2. Pesos baseados na maturidade organizacional

A organização avalia sua maturidade \(M_g\) em cada princípio viabilizador de governança. Cada nível de maturidade é representado como um número fuzzy triangular:

\[
M_g \rightarrow \tilde{M}_g=(l_g,m_g,u_g)
\]

O déficit fuzzy de governança é calculado como:

\[
\tilde{D}_g=(6-u_g,6-m_g,6-l_g)
\]

O déficit é defuzzificado pelo método do centroide:

\[
D_g^c=\frac{l_D+m_D+u_D}{3}
\]

O peso baseado na organização é então obtido por normalização:

\[
w_g^{org}=\frac{D_g^c}{\sum_gD_g^c}
\]

Assim, os princípios de governança mais frágeis recebem maior peso como restrições contextuais de implementação.

#### 3. Pesos híbridos

O modo híbrido combina os pesos baseados em especialistas e os pesos derivados da maturidade organizacional por meio de um coeficiente convexo alfa:

\[
w_g^{hybrid}=\alpha w_g^{expert}+(1-\alpha)w_g^{org}
\]

Alfa representa a influência relativa do painel de especialistas. Esse modo permite análise de cenários entre julgamento normativo especializado e restrições específicas de readiness de governança da organização.

### Ranking Fuzzy TOPSIS

A matriz normalizada ponderada é calculada como:

\[
\tilde{v}_{mg}=w_g\times\tilde{r}_{mg}
\]

FPIS e FNIS são definidos relativamente a partir dos melhores e piores valores fuzzy ponderados e normalizados observados entre as alternativas do indicador selecionado. As distâncias são calculadas pelo método dos vértices, e o coeficiente de proximidade é:

\[
CC_m=\frac{d_m^-}{d_m^+ + d_m^-}
\]

Práticas com maior \(CC_m\) são ranqueadas como mais adequadas para implementação sob o cenário de ponderação selecionado.

### Referências que sustentam a estratégia de ponderação

O uso de diferentes fontes de pesos e sua integração está alinhado a pesquisas anteriores em MCDM sobre esquemas subjetivos, objetivos e combinados de ponderação, incluindo Ma, Fan e Huang (1999), Wang e Lee (2009), Ding (2011), Zoraghi et al. (2013), Zha et al. (2020) e Chen (2021). Na presente ferramenta, essa distinção é adaptada para combinar prioridades normativas derivadas de especialistas e restrições contextuais derivadas do readiness organizacional.
