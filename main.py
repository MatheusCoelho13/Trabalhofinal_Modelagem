import os
import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import streamlit as st

st.set_page_config(page_title="Comex Brasil — Dashboard", layout="wide")
st.title("📊 Brasil_Importaçãoeexportação — Dashboard (2015–2025)")

DEFAULT_PATH = "./db/banco_comex_brasil.xlsx"

uploaded = st.file_uploader("Envie o arquivo Excel `banco_comex_brasil.xlsx` (opcional). Se não enviar, uso o padrão do projeto.", type=["xlsx"])
if uploaded is not None:
    xls = pd.ExcelFile(uploaded)
else:
    if not os.path.exists(DEFAULT_PATH):
        st.error("Arquivo padrão não encontrado. Envie o .xlsx acima.")
        st.stop()
    xls = pd.ExcelFile(DEFAULT_PATH)

@st.cache_data(show_spinner=False)
def load_sheets(xls):
    produtos = pd.read_excel(xls, sheet_name="produtos")
    parceiros = pd.read_excel(xls, sheet_name="parceiros")
    export = pd.read_excel(xls, sheet_name="exportacoes")
    imp = pd.read_excel(xls, sheet_name="importacoes")
    prod_int = pd.read_excel(xls, sheet_name="producao_interna")
    indicadores = pd.read_excel(xls, sheet_name="indicadores")
    return produtos, parceiros, export, imp, prod_int, indicadores

produtos, parceiros, export, imp, prod_int, indicadores = load_sheets(xls)

for df in (export, imp):
    if "ano" in df.columns:
        df["ano"] = pd.to_numeric(df["ano"], errors="coerce")

prod_map = dict(zip(produtos["id_produto"], produtos["nome"]))
pais_map = dict(zip(parceiros["id_pais"], parceiros["nome_pais"]))

if "id_produto" in export.columns:
    export["produto"] = export["id_produto"].map(prod_map).fillna(export.get("produto"))
if "id_pais" in export.columns:
    export["pais_destino"] = export["id_pais"].map(pais_map).fillna(export.get("pais_destino"))

if "id_produto" in imp.columns:
    imp["produto"] = imp["id_produto"].map(prod_map).fillna(imp.get("produto"))
if "id_pais" in imp.columns:
    imp["pais_origem"] = imp["id_pais"].map(pais_map).fillna(imp.get("pais_origem"))

def compute_price(row, value_col="valor_usd_bilhoes", qty_col="quantidade_mil_t"):
    v = row.get(value_col)
    q = row.get(qty_col)
    try:
        if pd.notnull(v) and pd.notnull(q) and q != 0:
            return (float(v) * 1_000_000_000) / (float(q) * 1_000_000)  # US$/t
    except Exception:
        return np.nan
    return np.nan

if "preco_medio_usd_t" not in export.columns:
    export["preco_medio_usd_t"] = export.apply(compute_price, axis=1)

st.sidebar.header("Filtros")

prod_list = ["(Todos)"] + sorted(produtos["nome"].unique().tolist())
pais_list = ["(Todos)"] + sorted(parceiros["nome_pais"].unique().tolist())

sel_prod = st.sidebar.selectbox("Produto", prod_list, index=0)
sel_pais_exp = st.sidebar.selectbox("País (Exportações)", pais_list, index=0)
sel_pais_imp = st.sidebar.selectbox("País (Importações)", pais_list, index=0)

def get_range(series, fallback_min=2015, fallback_max=2025):
    series = pd.to_numeric(series, errors="coerce").dropna()
    if series.empty:
        return fallback_min, fallback_max
    return int(series.min()), int(series.max())

min_e, max_e = get_range(export["ano"])
min_i, max_i = get_range(imp["ano"])
min_ano = min(min_e, min_i)
max_ano = max(max_e, max_i)

ano_range = st.sidebar.slider("Período (ano)", min_value=min_ano, max_value=max_ano, value=(min_ano, max_ano))

exp_f = export.copy()
imp_f = imp.copy()

exp_f = exp_f[(exp_f["ano"].between(ano_range[0], ano_range[1]) | exp_f["ano"].isna())]
imp_f = imp_f[(imp_f["ano"].between(ano_range[0], ano_range[1]) | imp_f["ano"].isna())]

if sel_prod != "(Todos)":
    exp_f = exp_f[exp_f["produto"] == sel_prod]
    imp_f = imp_f[imp_f["produto"] == sel_prod]

if sel_pais_exp != "(Todos)":
    exp_f = exp_f[exp_f["pais_destino"] == sel_pais_exp]

if sel_pais_imp != "(Todos)":
    imp_f = imp_f[imp_f["pais_origem"] == sel_pais_imp]

def kpi_sum(df, col):
    return df[col].dropna().sum() if col in df.columns else 0.0

col1, col2, col3, col4 = st.columns(4)
with col1:
    st.metric("Exportações (US$ bi)", f"{kpi_sum(exp_f, 'valor_usd_bilhoes'):,.2f}")
with col2:
    st.metric("Importações (US$ bi)", f"{kpi_sum(imp_f, 'valor_usd_bilhoes'):,.2f}")
with col3:
    pm = exp_f["preco_medio_usd_t"].dropna() if "preco_medio_usd_t" in exp_f.columns else pd.Series([], dtype=float)
    st.metric("Preço médio (US$/t)", f"{pm.mean():,.0f}" if not pm.empty else "—")
with col4:
    if not prod_int.empty and "volume_t" in prod_int.columns:
        st.metric("Produção interna (t)", f"{prod_int['volume_t'].dropna().sum():,.0f}")
    else:
        st.metric("Produção interna (t)", "—")

def line_chart_by_year(df, value_col, title):
    df_plot = df[["ano", value_col]].dropna()
    if df_plot.empty:
        st.info("Sem dados suficientes para o gráfico.")
        return
    df_plot = df_plot.groupby("ano", as_index=False)[value_col].sum().sort_values("ano")
    fig, ax = plt.subplots()
    ax.plot(df_plot["ano"], df_plot[value_col], marker="o")
    ax.set_title(title)
    ax.set_xlabel("Ano")
    ax.set_ylabel(value_col)
    st.pyplot(fig)

def bar_top(df, cat_col, value_col, title, topn=10):
    df_plot = df[[cat_col, value_col]].dropna()
    if df_plot.empty:
        st.info("Sem dados suficientes para o gráfico.")
        return
    df_plot = df_plot.groupby(cat_col, as_index=False)[value_col].sum().sort_values(value_col, ascending=False).head(topn)
    fig, ax = plt.subplots()
    ax.bar(df_plot[cat_col], df_plot[value_col])
    ax.set_title(title)
    ax.set_xlabel(cat_col.replace("_", " ").title())
    ax.set_ylabel(value_col)
    plt.xticks(rotation=30, ha="right")
    st.pyplot(fig)

st.subheader("📈 Séries históricas")
line_chart_by_year(exp_f, "valor_usd_bilhoes", "Exportações — Valor (US$ bilhões)")
line_chart_by_year(imp_f, "valor_usd_bilhoes", "Importações — Valor (US$ bilhões)")

st.subheader("🏆 Top parceiros e produtos")
bar_top(exp_f, "pais_destino", "valor_usd_bilhoes", "Top destinos — Exportações (US$ bi)")
bar_top(imp_f, "pais_origem", "valor_usd_bilhoes", "Top origens — Importações (US$ bi)")

st.subheader("🧮 Tabelas filtradas")
st.dataframe(exp_f)
st.dataframe(imp_f)

st.caption(
    "Observações: Alguns registros são amostrais e devem ser substituídos por dados oficiais "
    "do COMEXSTAT/UN Comtrade/IBP/ANP quando disponíveis."
)

st.markdown(
    """
    <div style='text-align: center; margin-top: 25px; font-size: 14px; opacity: 0.7;'>
        Desenvolvido por <b>Matheus Coelho</b> e <b>Arthur Dias</b> — 2025
    </div>
    """,
    unsafe_allow_html=True
)
