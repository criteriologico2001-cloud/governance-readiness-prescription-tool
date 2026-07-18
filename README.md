# Governance Readiness Prescription Tool — Streamlit MVP v3

## English

This Streamlit prototype ranks sustainable project-management practices using a cost/readiness-oriented Fuzzy TOPSIS procedure. It was designed to support the second postdoctoral research article on a governance-readiness prescription tool.

### What is new in v3

Version 3 adds a third weighting mode and updates the organization-specific mode:

1. **Expert-based weights**  
   Uses crisp governance-principle weights obtained from the PCM expert panel.

2. **Organization maturity-based weights**  
   Uses the maturity level of the organization in each governance enabling principle. Maturity levels are represented as triangular fuzzy numbers, converted into fuzzy governance deficits, defuzzified by the centroid method and normalized to generate crisp weights.

3. **Hybrid weights**  
   Combines expert-based and organization-based weights through a convex coefficient alpha:

   \[
   w_g^{hybrid}=\alpha w_g^{expert}+(1-\alpha)w_g^{org}
   \]

   Alpha represents the influence of the expert panel. When alpha is 1, the model uses only expert-based weights. When alpha is 0, the model uses only organization maturity-based weights.

### How to run locally

1. Unzip this package.
2. Open a terminal in the app folder.
3. Create and activate a virtual environment if desired.
4. Install the dependencies:

```bash
pip install -r requirements.txt
```

5. Run the app:

```bash
streamlit run app.py
```

6. Open the local address displayed by Streamlit in your browser.

### Data structure

The app expects the ten indicator workbooks in the `data/` folder:

- `I1.xlsx` to `I10.xlsx`

Each workbook contains the practices associated with one SDG adherence indicator and the governance-readiness values G1-G6.

### Outputs

The app displays:

- input practices;
- final weights used in the Fuzzy TOPSIS procedure;
- prescriptive ranking;
- closeness coefficient CC;
- FGTm and readiness category;
- audit tables with fuzzified, normalized, weighted matrices and ideal solutions;
- downloadable Excel workbook with the ranking and audit tables.

---

# Governance Readiness Prescription Tool — MVP Streamlit v3

## Português

Este protótipo em Streamlit ranqueia práticas de gerenciamento sustentável de projetos usando um procedimento Fuzzy TOPSIS orientado a custo/readiness. Ele foi desenvolvido para apoiar o segundo artigo do pós-doutorado sobre uma ferramenta prescritiva de readiness de governança.

### O que há de novo na v3

A versão 3 acrescenta um terceiro modo de ponderação e atualiza o modo específico da organização:

1. **Pesos baseados em especialistas**  
   Utiliza pesos crisp dos princípios de governança obtidos a partir do painel de especialistas via PCM.

2. **Pesos baseados na maturidade organizacional**  
   Utiliza o nível de maturidade da organização em cada princípio viabilizador de governança. Os níveis de maturidade são representados como números fuzzy triangulares, convertidos em déficits fuzzy de governança, defuzzificados pelo método do centroide e normalizados para gerar pesos crisp.

3. **Pesos híbridos**  
   Combina os pesos baseados em especialistas e os pesos derivados da maturidade organizacional por meio de um coeficiente convexo alfa:

   \[
   w_g^{hybrid}=\alpha w_g^{expert}+(1-\alpha)w_g^{org}
   \]

   Alfa representa a influência do painel de especialistas. Quando alfa é 1, o modelo usa apenas os pesos especialistas. Quando alfa é 0, o modelo usa apenas os pesos derivados da maturidade organizacional.

### Como executar localmente

1. Descompacte este pacote.
2. Abra um terminal na pasta do app.
3. Crie e ative um ambiente virtual, se desejar.
4. Instale as dependências:

```bash
pip install -r requirements.txt
```

5. Execute o app:

```bash
streamlit run app.py
```

6. Abra no navegador o endereço local exibido pelo Streamlit.

### Estrutura dos dados

O app espera os dez arquivos de indicadores na pasta `data/`:

- `I1.xlsx` a `I10.xlsx`

Cada arquivo contém as práticas associadas a um indicador de aderência aos ODS e os valores de readiness de governança G1-G6.

### Saídas

O app apresenta:

- práticas de entrada;
- pesos finais utilizados no procedimento Fuzzy TOPSIS;
- ranking prescritivo;
- coeficiente de proximidade CC;
- FGTm e categoria de readiness;
- tabelas de auditoria com matrizes fuzzificada, normalizada, ponderada e soluções ideais;
- planilha Excel para download com ranking e tabelas de auditoria.
