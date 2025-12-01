import os
from typing import Dict, Optional

import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
import streamlit as st

# Deixar os gráficos com uma cara mais organizada
plt.style.use("ggplot")


# ============================================================================
# CONFIGURAÇÃO GERAL DO APP
# ============================================================================

st.set_page_config(
    page_title="Agro & Mineração — Brasil",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ---------------------------------------------------------------------------
# CSS customizado — vibe agro (verde, marrom, fundo escuro 1B2B3B)
# ---------------------------------------------------------------------------
AGRO_CSS = """
<style>
    .stApp {
        background: linear-gradient(135deg, #0f172a 0%, #1B2B3B 40%, #020617 100%);
        color: #e5e7eb;
        font-family: system-ui, -apple-system, BlinkMacSystemFont, "Segoe UI", sans-serif;
    }

    .agro-title {
        text-align: center;
        margin-top: -16px;
        margin-bottom: 4px;
        font-size: 2.4rem;
        font-weight: 700;
        color: #f9fafb;
    }

    .agro-subtitle {
        text-align: center;
        margin-top: 0;
        margin-bottom: 20px;
        font-size: 0.95rem;
        color: #9ca3af;
    }

    .agro-card {
        background: radial-gradient(circle at top left, #064e3b 0, #022c22 38%, #020617 100%);
        border-radius: 18px;
        padding: 14px 16px;
        border: 1px solid rgba(52,211,153,0.35);
        box-shadow: 0 18px 40px rgba(0,0,0,0.45);
        color: #ecfdf5;
    }

    .agro-card-header {
        display: flex;
        align-items: center;
        gap: 8px;
        margin-bottom: 4px;
    }

    .agro-card-icon {
        font-size: 1.7rem;
    }

    .agro-card-title {
        font-size: 0.9rem;
        text-transform: uppercase;
        letter-spacing: 0.08em;
        font-weight: 600;
        color: #bbf7d0;
    }

    .agro-card-value {
        font-size: 1.55rem;
        font-weight: 700;
        margin-top: 6px;
        margin-bottom: 0;
    }

    .agro-card-footnote {
        font-size: 0.75rem;
        margin-top: 4px;
        color: #a7f3d0;
        opacity: 0.88;
    }

    .agro-section-title {
        font-size: 1.25rem;
        margin-top: 18px;
        margin-bottom: 4px;
        font-weight: 700;
        color: #f9fafb;
        display: flex;
        align-items: center;
        gap: 8px;
    }

    .agro-badge {
        display: inline-flex;
        align-items: center;
        padding: 2px 10px;
        border-radius: 999px;
        background: rgba(34,197,94,0.08);
        border: 1px solid rgba(34,197,94,0.3);
        font-size: 0.70rem;
        text-transform: uppercase;
        letter-spacing: 0.1em;
        color: #bbf7d0;
        margin-left: 4px;
    }

    hr.agro-divider {
        border: none;
        border-top: 1px solid rgba(148,163,184,0.4);
        margin: 16px 0 10px 0;
    }

    [data-testid="stSidebar"] {
        background: linear-gradient(180deg, #020617 0%, #0b1120 55%, #022c22 100%);
        border-right: 1px solid rgba(148,163,184,0.35);
    }

    .sidebar-title {
        font-weight: 700;
        font-size: 1.05rem;
        margin-bottom: 3px;
        color: #e5e7eb;
    }

    .sidebar-subtitle {
        font-size: 0.78rem;
        color: #9ca3af;
        margin-bottom: 10px;
    }

    .sidebar-footer {
        margin-top: 18px;
        font-size: 0.72rem;
        color: #9ca3af;
        border-top: 1px dashed rgba(148,163,184,0.4);
        padding-top: 8px;
    }

    .stDataFrame {
        background-color: rgba(15,23,42,0.85);
        border-radius: 12px;
        border: 1px solid rgba(148,163,184,0.35);
        padding: 4px;
    }

    .agro-tip {
        font-size: 0.8rem;
        color: #9ca3af;
        margin-top: -6px;
        margin-bottom: 12px;
    }
</style>
"""

st.markdown(AGRO_CSS, unsafe_allow_html=True)


# ============================================================================
# CAMINHO DO ARQUIVO
# ============================================================================

DEFAULT_PATH = "banco_comex_brasil.xlsx"


# ============================================================================
# FUNÇÕES AUXILIARES
# ============================================================================


def format_num(
    value: Optional[float],
    decimals: int = 1,
    suffix: str = "",
    empty: str = "—",
) -> str:
    """Formata número com separador de milhar no padrão BR."""
    if value is None:
        return empty
    try:
        v = float(value)
        if np.isnan(v):
            return empty
    except Exception:
        return empty

    fmt = f"{{:,.{decimals}f}}"
    txt = fmt.format(v)
    txt = txt.replace(",", "X").replace(".", ",").replace("X", ".")
    return txt + suffix


def format_percent(value: Optional[float], decimals: int = 1) -> str:
    """Formata valor percentual."""
    if value is None:
        return "—"
    try:
        v = float(value)
        if np.isnan(v):
            return "—"
    except Exception:
        return "—"
    return format_num(v, decimals=decimals, suffix=" %")


def agro_kpi_card(
    title: str,
    value_str: str,
    icon: str = "🌱",
    footnote: str = "",
) -> None:
    """Card de KPI estilizado."""
    html = f"""
    <div class="agro-card">
      <div class="agro-card-header">
        <div class="agro-card-icon">{icon}</div>
        <div class="agro-card-title">{title}</div>
      </div>
      <p class="agro-card-value">{value_str}</p>
      <p class="agro-card-footnote">{footnote}</p>
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def agro_section_title(
    title: str,
    emoji: str = "",
    badge: Optional[str] = None,
) -> None:
    """Título de seção com badge."""
    icon = f"{emoji} " if emoji else ""
    badge_html = f'<span class="agro-badge">{badge}</span>' if badge else ""
    html = f"""
    <div class="agro-section-title">
        <span>{icon}{title}</span>
        {badge_html}
    </div>
    """
    st.markdown(html, unsafe_allow_html=True)


def safe_year_slider(df: pd.DataFrame, label: str) -> Optional[int]:
    """Cria um slider de ano. Se só tiver 1 ano, apenas mostra o valor."""
    if "ano" not in df.columns:
        return None

    anos = df["ano"].dropna().astype(int).sort_values().unique().tolist()
    if not anos:
        return None

    if len(anos) == 1:
        ano_unico = int(anos[0])
        st.caption(f"🕒 Dados disponíveis apenas para {ano_unico}.")
        return ano_unico

    ano = st.slider(
        label,
        min_value=int(anos[0]),
        max_value=int(anos[-1]),
        value=int(anos[-1]),
        step=1,
    )
    return int(ano)


def plot_bar(
    x,
    y,
    title: str,
    xlabel: str = "",
    ylabel: str = "",
    rotate_x: int = 0,
):
    """Gráfico de barras padrão."""
    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.bar(x, y)
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    if rotate_x:
        plt.setp(ax.get_xticklabels(), rotation=rotate_x, ha="right")
    fig.tight_layout()
    return fig


def plot_line(
    x,
    y,
    title: str,
    xlabel: str = "",
    ylabel: str = "",
):
    """Gráfico de linha padrão."""
    fig, ax = plt.subplots(figsize=(7.5, 4))
    ax.plot(x, y, marker="o")
    ax.set_title(title, fontsize=12, fontweight="bold")
    ax.set_xlabel(xlabel)
    ax.set_ylabel(ylabel)
    fig.tight_layout()
    return fig


# ============================================================================
# CARREGAMENTO DOS DADOS
# ============================================================================


@st.cache_data(show_spinner=True)
def load_data(path: str) -> Dict[str, pd.DataFrame]:
    """
    Lê todas as abas da planilha e devolve um dicionário.
    Usa apenas a string do caminho no cache (sem ExcelFile, para evitar erro de hash).
    """
    if not os.path.exists(path):
        st.error(
            f"Arquivo '{path}' não encontrado.\n"
            f"Coloque 'banco_comex_brasil.xlsx' na mesma pasta do main.py."
        )
        st.stop()

    xls = pd.ExcelFile(path)
    data: Dict[str, pd.DataFrame] = {}
    for sheet in xls.sheet_names:
        data[sheet] = pd.read_excel(xls, sheet_name=sheet)
    return data


data = load_data(DEFAULT_PATH)

diesel_import_share = data.get("diesel_import_share", pd.DataFrame()).copy()
import_variation_derivados = data.get("import_variation_derivados", pd.DataFrame()).copy()
production_variation_derivados = data.get("production_variation_derivados", pd.DataFrame()).copy()
ferro_world_production = data.get("ferro_world_production", pd.DataFrame()).copy()
ferro_world_reserves = data.get("ferro_world_reserves", pd.DataFrame()).copy()
ferro_br_production = data.get("ferro_br_production", pd.DataFrame()).copy()
ferro_br_trade_summary = data.get("ferro_br_trade_summary", pd.DataFrame()).copy()
ferro_br_export_dest = data.get("ferro_br_export_dest", pd.DataFrame()).copy()
ferro_br_import_orig = data.get("ferro_br_import_orig", pd.DataFrame()).copy()
ferro_IEM_products = data.get("ferro_IEM_products", pd.DataFrame()).copy()
ferro_ITM_products = data.get("ferro_ITM_products", pd.DataFrame()).copy()
ferro_prices_FOB = data.get("ferro_prices_FOB", pd.DataFrame()).copy()
ferro_CFEM = data.get("ferro_CFEM", pd.DataFrame()).copy()


# ============================================================================
# CABEÇALHO
# ============================================================================

st.markdown(
    """
    <h1 class="agro-title">🌱🇧🇷 Agro &amp; Mineração — Brasil</h1>
    <p class="agro-subtitle">
        Painel interativo em Streamlit para explorar dados de derivados de petróleo,
        minério de ferro, comércio exterior e CFEM, usando apenas uma planilha Excel.
        <br>
        Trabalho de <b>Modelagem Estatística</b> —
        desenvolvido por <b>Matheus Coelho</b> e <b>Arthur Dias</b>, 2025.
    </p>
    """,
    unsafe_allow_html=True,
)


# ============================================================================
# SIDEBAR
# ============================================================================

st.sidebar.markdown(
    """
    <div class="sidebar-title">🎛️ Navegação</div>
    <div class="sidebar-subtitle">
        Escolha qual parte da história você quer olhar primeiro.
    </div>
    """,
    unsafe_allow_html=True,
)

pagina = st.sidebar.radio(
    "Selecione o painel:",
    (
        "Visão geral",
        "Diesel & derivados",
        "Ferro — Mundo",
        "Ferro — Brasil",
        "Cadeia de produtos (IEM / ITM)",
        "Preços & CFEM",
        "Dados brutos da planilha",
    ),
)

st.sidebar.markdown("---")

st.sidebar.markdown(
    """
    <div class="sidebar-title">🌾 Olhar agro</div>
    <div class="sidebar-subtitle">
        A ideia é enxergar como logística, exportação, mina e porto se conectam.
    </div>
    """,
    unsafe_allow_html=True,
)

st.sidebar.markdown(
    """
    <div class="sidebar-footer">
        Python + Streamlit, direto da planilha.<br>
        <b>Matheus Coelho</b> &amp; <b>Arthur Dias</b><br>
        Modelagem Estatística — 2025.
    </div>
    """,
    unsafe_allow_html=True,
)


# ============================================================================
# PÁGINA 1 — VISÃO GERAL
# ============================================================================


def page_overview() -> None:
    agro_section_title("Resumo rápido do cenário", emoji="📌", badge="BRASIL COMO PRODUTOR E IMPORTADOR")

    col1, col2, col3, col4 = st.columns(4)

    # KPI 1 — diesel importado
    with col1:
        if not diesel_import_share.empty:
            linha = diesel_import_share.iloc[0]
            part = linha.get("participacao_importacoes_percent", np.nan)
            origem = linha.get("origem", "")
            periodo = linha.get("periodo", "")
            valor_str = format_percent(part, decimals=0)
            foot = f"Participação do diesel da {origem} nas importações ({periodo})."
            agro_kpi_card("Dependência de diesel importado", valor_str, "🛢️", foot)
        else:
            agro_kpi_card("Dependência de diesel importado", "—", "🛢️", "Sem dados na aba diesel_import_share.")

    # KPI 2 — variação média das importações de derivados
    with col2:
        if not import_variation_derivados.empty:
            media_imp = import_variation_derivados["variacao_import_2024_vs_2023_percent"].mean()
            valor_str = format_percent(media_imp, decimals=1)
            icon = "📉" if media_imp < 0 else "📈"
            agro_kpi_card(
                "Importações de derivados (24/23)",
                valor_str,
                icon,
                "Média das variações percentuais de importações entre 2023 e 2024.",
            )
        else:
            agro_kpi_card("Importações de derivados (24/23)", "—", "📊", "Sem dados em import_variation_derivados.")

    # KPI 3 — produção brasileira de ferro (último ano)
    with col3:
        if not ferro_br_production.empty:
            df = ferro_br_production.sort_values("ano")
            linha = df.iloc[-1]
            ano = int(linha["ano"])
            producao_t = float(linha["producao_t"])
            valor_str = format_num(producao_t / 1_000_000, decimals=1, suffix=" Mt")
            agro_kpi_card(
                f"Produção brasileira de ferro ({ano})",
                valor_str,
                "⛏️",
                "Produção total de minério de ferro (milhões de toneladas).",
            )
        else:
            agro_kpi_card("Produção brasileira de ferro", "—", "⛏️", "Sem dados em ferro_br_production.")

    # KPI 4 — peso do ferro na CFEM
    with col4:
        if not ferro_CFEM.empty and "participacao_total_cfem_percent" in ferro_CFEM.columns:
            linha = ferro_CFEM.dropna(subset=["participacao_total_cfem_percent"]).iloc[0]
            part_cfem = linha["participacao_total_cfem_percent"]
            ano = linha.get("ano", "—")
            valor_str = format_percent(part_cfem, decimals=1)
            agro_kpi_card(
                "Participação do ferro na CFEM",
                valor_str,
                "💰",
                f"Participação do ferro na CFEM total do setor mineral ({ano}).",
            )
        else:
            agro_kpi_card("Participação do ferro na CFEM", "—", "💰", "Sem coluna de participação na aba ferro_CFEM.")

    st.markdown('<hr class="agro-divider">', unsafe_allow_html=True)

    # Produção x reservas no mundo
    agro_section_title("Onde o Brasil entra no mapa global do ferro", emoji="🌍", badge="PRODUÇÃO & RESERVAS")

    col_a, col_b = st.columns(2)

    with col_a:
        if not ferro_world_production.empty:
            df = ferro_world_production.copy()
            df["pais_label"] = df["pais"]
            df.loc[df["pais"].str.lower() == "brasil", "pais_label"] = "🇧🇷 Brasil"
            df = df.sort_values("producao_10e3_t", ascending=False)

            fig = plot_bar(
                x=df["pais_label"],
                y=df["producao_10e3_t"],
                title="Produção mundial de minério de ferro (10³ t)",
                xlabel="País",
                ylabel="Produção (milhares de t)",
                rotate_x=25,
            )
            st.pyplot(fig)
            st.markdown(
                "<p class='agro-tip'>O Brasil aparece entre os maiores produtores mundiais, "
                "dividindo espaço com Austrália, China, Índia e outros.</p>",
                unsafe_allow_html=True,
            )
        else:
            st.info("Não há dados em ferro_world_production.")

    with col_b:
        if not ferro_world_reserves.empty:
            df = ferro_world_reserves.copy()
            df["pais_label"] = df["pais"]
            df.loc[df["pais"].str.lower() == "brasil", "pais_label"] = "🇧🇷 Brasil"
            df = df.sort_values("reservas_bilhoes_t", ascending=False)

            fig = plot_bar(
                x=df["pais_label"],
                y=df["reservas_bilhoes_t"],
                title="Reservas mundiais de minério de ferro (bilhões t)",
                xlabel="País",
                ylabel="Reservas (bilhões de t)",
                rotate_x=25,
            )
            st.pyplot(fig)
            st.markdown(
                "<p class='agro-tip'>Reservas dizem quanto tempo o país consegue manter a produção. "
                "Brasil e Austrália ficam em destaque nesse ranking.</p>",
                unsafe_allow_html=True,
            )
        else:
            st.info("Não há dados em ferro_world_reserves.")

    st.markdown('<hr class="agro-divider">', unsafe_allow_html=True)

    # Exportações x importações Brasil
    agro_section_title("Fluxo de comércio exterior de ferro do Brasil", emoji="🚢", badge="EXPORTAÇÃO & IMPORTAÇÃO")

    col_c, col_d = st.columns(2)

    with col_c:
        if not ferro_br_export_dest.empty:
            st.markdown("#### Destinos das exportações brasileiras de ferro")
            ano = safe_year_slider(ferro_br_export_dest, "Ano das exportações")
            if ano is not None:
                df_ano = ferro_br_export_dest[ferro_br_export_dest["ano"] == ano]
                top_n = st.slider(
                    "Quantos países mostrar (exportação)?",
                    min_value=3,
                    max_value=min(10, len(df_ano)),
                    value=min(8, len(df_ano)),
                    step=1,
                )
                df_top = df_ano.sort_values("valor_exportado_usd_bi", ascending=False).head(top_n)
                fig = plot_bar(
                    x=df_top["pais_destino"],
                    y=df_top["valor_exportado_usd_bi"],
                    title=f"Exportações de ferro do Brasil por destino ({ano})",
                    xlabel="País destino",
                    ylabel="Valor exportado (US$ bi)",
                    rotate_x=25,
                )
                st.pyplot(fig)
                st.markdown(
                    "<p class='agro-tip'>Aqui dá para ver para onde os navios saem carregados "
                    "com minério de ferro brasileiro.</p>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("Não há dados em ferro_br_export_dest.")

    with col_d:
        if not ferro_br_import_orig.empty:
            st.markdown("#### Origens das importações brasileiras de ferro")
            ano = safe_year_slider(ferro_br_import_orig, "Ano das importações")
            if ano is not None:
                df_ano = ferro_br_import_orig[ferro_br_import_orig["ano"] == ano]
                top_n = st.slider(
                    "Quantos países mostrar (importação)?",
                    min_value=3,
                    max_value=min(10, len(df_ano)),
                    value=min(8, len(df_ano)),
                    step=1,
                )
                df_top = df_ano.sort_values("valor_importado_usd_bi", ascending=False).head(top_n)
                fig = plot_bar(
                    x=df_top["pais_origem"],
                    y=df_top["valor_importado_usd_bi"],
                    title=f"Importações de ferro pelo Brasil por origem ({ano})",
                    xlabel="País origem",
                    ylabel="Valor importado (US$ bi)",
                    rotate_x=25,
                )
                st.pyplot(fig)
                st.markdown(
                    "<p class='agro-tip'>Mesmo sendo grande produtor, o Brasil importa alguns "
                    "itens específicos da cadeia do ferro.</p>",
                    unsafe_allow_html=True,
                )
        else:
            st.info("Não há dados em ferro_br_import_orig.")


# ============================================================================
# PÁGINA 2 — DIESEL & DERIVADOS
# ============================================================================


def page_diesel_derivados() -> None:
    agro_section_title("Diesel importado e derivados", emoji="🛢️", badge="ENERGIA & LOGÍSTICA")

    col1, col2 = st.columns(2)

    with col1:
        if diesel_import_share.empty:
            st.info("Não há dados na aba diesel_import_share.")
        else:
            st.markdown("#### Participação do óleo diesel importado por origem")

            periodos = diesel_import_share["periodo"].dropna().unique().tolist()
            origens = diesel_import_share["origem"].dropna().unique().tolist()

            colp1, colp2 = st.columns(2)
            with colp1:
                periodo_sel = st.selectbox("Período", options=periodos)
            with colp2:
                origem_sel = st.selectbox("Origem", options=["(Todas)"] + origens)

            df_f = diesel_import_share[diesel_import_share["periodo"] == periodo_sel].copy()
            if origem_sel != "(Todas)":
                df_f = df_f[df_f["origem"] == origem_sel]

            fig = plot_bar(
                x=df_f["origem"],
                y=df_f["participacao_importacoes_percent"],
                title=f"Participação do diesel nas importações ({periodo_sel})",
                xlabel="Origem",
                ylabel="Participação nas importações (%)",
                rotate_x=15,
            )
            st.pyplot(fig)
            st.markdown(
                "<p class='agro-tip'>Esse gráfico mostra o quanto nossa matriz de transporte "
                "rodoviário depende de diesel que vem de fora.</p>",
                unsafe_allow_html=True,
            )

    with col2:
        if import_variation_derivados.empty:
            st.info("Não há dados na aba import_variation_derivados.")
        else:
            st.markdown("#### Variação das importações de derivados (2024 vs 2023)")
            df_imp = import_variation_derivados.copy()
            fig = plot_bar(
                x=df_imp["produto"],
                y=df_imp["variacao_import_2024_vs_2023_percent"],
                title="Variação das importações de derivados (%)",
                xlabel="Produto",
                ylabel="Variação 24/23 (%)",
                rotate_x=20,
            )
            st.pyplot(fig)
            st.markdown(
                "<p class='agro-tip'>Valores negativos indicam queda das importações em 2024; "
                "valores positivos indicam aumento.</p>",
                unsafe_allow_html=True,
            )

    st.markdown('<hr class="agro-divider">', unsafe_allow_html=True)

    agro_section_title("Produção interna de derivados", emoji="🏭", badge="REFINO NO BRASIL")

    if production_variation_derivados.empty:
        st.info("Não há dados na aba production_variation_derivados.")
    else:
        df_prod = production_variation_derivados.copy()
        fig = plot_bar(
            x=df_prod["produto"],
            y=df_prod["variacao_producao_2024_vs_2023_percent"],
            title="Variação da produção nacional de derivados (2024 vs 2023)",
            xlabel="Produto",
            ylabel="Variação 24/23 (%)",
            rotate_x=20,
        )
        st.pyplot(fig)
        st.markdown(
            "<p class='agro-tip'>Quando a produção interna cresce, a dependência do produto importado "
            "tende a diminuir — o que ajuda na previsibilidade de frete e de preço para o agro.</p>",
            unsafe_allow_html=True,
        )


# ============================================================================
# PÁGINA 3 — FERRO MUNDO
# ============================================================================


def page_ferro_mundo() -> None:
    agro_section_title("Minério de ferro no mundo", emoji="🌍", badge="PRODUÇÃO & RESERVAS GLOBAIS")

    col1, col2 = st.columns(2)

    with col1:
        if ferro_world_production.empty:
            st.info("Não há dados em ferro_world_production.")
        else:
            st.markdown("#### Produção mundial de minério de ferro")
            df = ferro_world_production.copy()
            df["pais_label"] = df["pais"]
            df.loc[df["pais"].str.lower() == "brasil", "pais_label"] = "🇧🇷 Brasil"
            df = df.sort_values("producao_10e3_t", ascending=False)

            fig = plot_bar(
                x=df["pais_label"],
                y=df["producao_10e3_t"],
                title="Produção mundial de minério de ferro (10³ t)",
                xlabel="País",
                ylabel="Produção (milhares de t)",
                rotate_x=25,
            )
            st.pyplot(fig)

    with col2:
        if ferro_world_reserves.empty:
            st.info("Não há dados em ferro_world_reserves.")
        else:
            st.markdown("#### Reservas mundiais de minério de ferro")
            df = ferro_world_reserves.copy()
            df["pais_label"] = df["pais"]
            df.loc[df["pais"].str.lower() == "brasil", "pais_label"] = "🇧🇷 Brasil"
            df = df.sort_values("reservas_bilhoes_t", ascending=False)

            fig = plot_bar(
                x=df["pais_label"],
                y=df["reservas_bilhoes_t"],
                title="Reservas mundiais de minério de ferro (bilhões t)",
                xlabel="País",
                ylabel="Reservas (bilhões de t)",
                rotate_x=25,
            )
            st.pyplot(fig)

    st.markdown('<hr class="agro-divider">', unsafe_allow_html=True)

    agro_section_title("Participação percentual", emoji="📊", badge="SHARE GLOBAL")

    col3, col4 = st.columns(2)

    with col3:
        if not ferro_world_production.empty and "participacao_percent" in ferro_world_production.columns:
            df = ferro_world_production.copy()
            df = df.sort_values("participacao_percent", ascending=False)
            fig = plot_bar(
                x=df["pais"],
                y=df["participacao_percent"],
                title="Participação na produção mundial de ferro (%)",
                xlabel="País",
                ylabel="Participação (%)",
                rotate_x=25,
            )
            st.pyplot(fig)
        else:
            st.info("Sem coluna 'participacao_percent' em ferro_world_production.")

    with col4:
        if not ferro_world_reserves.empty and "participacao_percent" in ferro_world_reserves.columns:
            df = ferro_world_reserves.copy()
            df = df.sort_values("participacao_percent", ascending=False)
            fig = plot_bar(
                x=df["pais"],
                y=df["participacao_percent"],
                title="Participação nas reservas mundiais de ferro (%)",
                xlabel="País",
                ylabel="Participação (%)",
                rotate_x=25,
            )
            st.pyplot(fig)
        else:
            st.info("Sem coluna 'participacao_percent' em ferro_world_reserves.")

    st.markdown(
        "<p class='agro-tip'>Esses gráficos ajudam a enxergar o quão concentrado é o mercado "
        "de produção e de reservas de minério de ferro.</p>",
        unsafe_allow_html=True,
    )


# ============================================================================
# PÁGINA 4 — FERRO BRASIL
# ============================================================================


def page_ferro_brasil() -> None:
    agro_section_title("Brasil minerador", emoji="⛏️", badge="PRODUÇÃO & CORRENTE DE COMÉRCIO")

    col1, col2 = st.columns(2)

    with col1:
        if ferro_br_production.empty:
            st.info("Não há dados em ferro_br_production.")
        else:
            st.markdown("#### Produção anual de minério de ferro no Brasil")
            df = ferro_br_production.sort_values("ano")
            fig = plot_line(
                x=df["ano"],
                y=df["producao_t"] / 1_000_000,
                title="Produção brasileira de minério de ferro (Mt)",
                xlabel="Ano",
                ylabel="Produção (milhões de t)",
            )
            st.pyplot(fig)

    with col2:
        if ferro_br_production.empty or "teor_medio_fe_percent" not in ferro_br_production.columns:
            st.info("Não há coluna 'teor_medio_fe_percent' em ferro_br_production.")
        else:
            st.markdown("#### Teor médio de ferro no minério (%)")
            df = ferro_br_production.sort_values("ano")
            fig = plot_line(
                x=df["ano"],
                y=df["teor_medio_fe_percent"],
                title="Teor médio de ferro no minério produzido",
                xlabel="Ano",
                ylabel="Teor médio Fe (%)",
            )
            st.pyplot(fig)

    st.markdown('<hr class="agro-divider">', unsafe_allow_html=True)

    agro_section_title("Resumo da corrente de comércio", emoji="🚢", badge="SALDO & ESTRUTURA")

    if ferro_br_trade_summary.empty:
        st.info("Não há dados em ferro_br_trade_summary.")
    else:
        df = ferro_br_trade_summary.copy()
        st.markdown("#### Tabela consolidada — ferro Brasil (comércio exterior)")
        st.dataframe(df, use_container_width=True)
        st.markdown(
            "<p class='agro-tip'>Essa tabela junta saldo comercial, exportações, importações "
            "e a participação de IEM/ITM na corrente de comércio.</p>",
            unsafe_allow_html=True,
        )

    st.markdown('<hr class="agro-divider">', unsafe_allow_html=True)

    agro_section_title("Destinos e origens do ferro brasileiro", emoji="🌎", badge="PARA ONDE VAI / DE ONDE VEM")

    col3, col4 = st.columns(2)

    with col3:
        if ferro_br_export_dest.empty:
            st.info("Não há dados em ferro_br_export_dest.")
        else:
            st.markdown("#### Destinos das exportações brasileiras de ferro")
            ano = safe_year_slider(ferro_br_export_dest, "Ano das exportações")
            if ano is not None:
                df_ano = ferro_br_export_dest[ferro_br_export_dest["ano"] == ano]
                top_n = st.slider(
                    "Quantos países exibir (exportação)?",
                    min_value=3,
                    max_value=min(10, len(df_ano)),
                    value=min(8, len(df_ano)),
                    step=1,
                )
                df_top = df_ano.sort_values("valor_exportado_usd_bi", ascending=False).head(top_n)
                fig = plot_bar(
                    x=df_top["pais_destino"],
                    y=df_top["valor_exportado_usd_bi"],
                    title=f"Exportações de ferro do Brasil ({ano})",
                    xlabel="País destino",
                    ylabel="Valor exportado (US$ bi)",
                    rotate_x=25,
                )
                st.pyplot(fig)

    with col4:
        if ferro_br_import_orig.empty:
            st.info("Não há dados em ferro_br_import_orig.")
        else:
            st.markdown("#### Origens das importações brasileiras de ferro")
            ano = safe_year_slider(ferro_br_import_orig, "Ano das importações")
            if ano is not None:
                df_ano = ferro_br_import_orig[ferro_br_import_orig["ano"] == ano]
                top_n = st.slider(
                    "Quantos países exibir (importação)?",
                    min_value=3,
                    max_value=min(10, len(df_ano)),
                    value=min(8, len(df_ano)),
                    step=1,
                )
                df_top = df_ano.sort_values("valor_importado_usd_bi", ascending=False).head(top_n)
                fig = plot_bar(
                    x=df_top["pais_origem"],
                    y=df_top["valor_importado_usd_bi"],
                    title=f"Importações de ferro pelo Brasil ({ano})",
                    xlabel="País origem",
                    ylabel="Valor importado (US$ bi)",
                    rotate_x=25,
                )
                st.pyplot(fig)


# ============================================================================
# PÁGINA 5 — CADEIA DE PRODUTOS (IEM / ITM)
# ============================================================================


def page_cadeia_produtos() -> None:
    agro_section_title("Produtos de ferro — IEM & ITM", emoji="🏗️", badge="CADEIA DE VALOR")

    tab1, tab2 = st.tabs(["IEM — Insumos da Economia Mundial", "ITM — Insumos da Transição Mineral"])

    with tab1:
        if ferro_IEM_products.empty:
            st.info("Não há dados na aba ferro_IEM_products.")
        else:
            st.markdown("#### Ranking de produtos (IEM) por valor FOB")
            anos = ferro_IEM_products["ano"].dropna().astype(int).unique().tolist()
            anos.sort()
            ano_sel = st.selectbox("Ano (IEM)", options=anos, index=len(anos) - 1 if anos else 0)

            df_ano = ferro_IEM_products[ferro_IEM_products["ano"] == ano_sel].copy()
            top_n = st.slider(
                "Quantos produtos IEM exibir?",
                min_value=5,
                max_value=min(15, len(df_ano)),
                value=min(10, len(df_ano)),
                step=1,
            )
            df_top = df_ano.sort_values("usd_fob", ascending=False).head(top_n)

            fig = plot_bar(
                x=df_top["descricao_resumida"],
                y=df_top["usd_fob"],
                title=f"Produtos IEM — valor FOB (US$) em {ano_sel}",
                xlabel="Produto (descrição resumida)",
                ylabel="Valor FOB (US$)",
                rotate_x=25,
            )
            st.pyplot(fig)
            st.markdown(
                "<p class='agro-tip'>Os itens IEM são insumos tradicionais e pesados da economia. "
                "Aqui aparecem os códigos NCM que mais movimentam valor FOB.</p>",
                unsafe_allow_html=True,
            )

            st.markdown("#### Tabela detalhada (IEM)")
            st.dataframe(df_ano, use_container_width=True)

    with tab2:
        if ferro_ITM_products.empty:
            st.info("Não há dados na aba ferro_ITM_products.")
        else:
            st.markdown("#### Ranking de produtos (ITM) por valor FOB")
            anos = ferro_ITM_products["ano"].dropna().astype(int).unique().tolist()
            anos.sort()
            ano_sel = st.selectbox("Ano (ITM)", options=anos, index=len(anos) - 1 if anos else 0)

            df_ano = ferro_ITM_products[ferro_ITM_products["ano"] == ano_sel].copy()
            top_n = st.slider(
                "Quantos produtos ITM exibir?",
                min_value=5,
                max_value=min(15, len(df_ano)),
                value=min(10, len(df_ano)),
                step=1,
            )
            df_top = df_ano.sort_values("usd_fob", ascending=False).head(top_n)

            fig = plot_bar(
                x=df_top["descricao_resumida"],
                y=df_top["usd_fob"],
                title=f"Produtos ITM — valor FOB (US$) em {ano_sel}",
                xlabel="Produto (descrição resumida)",
                ylabel="Valor FOB (US$)",
                rotate_x=25,
            )
            st.pyplot(fig)
            st.markdown(
                "<p class='agro-tip'>Os produtos ITM se conectam à transição energética e "
                "às tecnologias mais novas. É a parte da cadeia mineral ligada ao futuro.</p>",
                unsafe_allow_html=True,
            )

            st.markdown("#### Tabela detalhada (ITM)")
            st.dataframe(df_ano, use_container_width=True)


# ============================================================================
# PÁGINA 6 — PREÇOS & CFEM
# ============================================================================


def page_precos_cfem() -> None:
    agro_section_title("Preços FOB e CFEM", emoji="💰", badge="VALOR & ARRECADAÇÃO")

    col1, col2 = st.columns(2)

    with col1:
        if ferro_prices_FOB.empty:
            st.info("Não há dados em ferro_prices_FOB.")
        else:
            st.markdown("#### Preços FOB (US$/t) por NCM / tipo")
            df = ferro_prices_FOB.copy()
            tipos = df["tipo"].dropna().unique().tolist()
            tipos_sel = st.multiselect(
                "Filtrar por tipo de produto",
                options=tipos,
                default=tipos,
            )
            df = df[df["tipo"].isin(tipos_sel)]

            ncm_sel = st.multiselect(
                "Filtrar por NCM (opcional)",
                options=df["ncm"].dropna().unique().tolist(),
                default=None,
            )
            if ncm_sel:
                df = df[df["ncm"].isin(ncm_sel)]

            if df.empty:
                st.info("Filtro ficou sem linhas. Ajuste os filtros para visualizar os dados.")
            else:
                fig, ax = plt.subplots(figsize=(8, 4))
                anos = [2021, 2022, 2023]
                for _, row in df.iterrows():
                    y = [row.get(f"preco_{ano}", np.nan) for ano in anos]
                    ax.plot(anos, y, marker="o", label=f"{row['ncm']} - {row['tipo']}")

                ax.set_title("Série de preços FOB (US$/t)", fontsize=12, fontweight="bold")
                ax.set_xlabel("Ano")
                ax.set_ylabel("Preço FOB (US$/t)")
                ax.legend(fontsize=7)
                fig.tight_layout()
                st.pyplot(fig)
                st.markdown(
                    "<p class='agro-tip'>Os preços FOB indicam quanto o produto sai do porto brasileiro. "
                    "Isso conversa direto com a receita de exportação.</p>",
                    unsafe_allow_html=True,
                )

    with col2:
        if ferro_CFEM.empty:
            st.info("Não há dados em ferro_CFEM.")
        else:
            st.markdown("#### CFEM do ferro — valores e participações")
            df = ferro_CFEM.copy()

            if "valor" in df.columns:
                fig1 = plot_bar(
                    x=df["indicador"],
                    y=df["valor"],
                    title="Valores de CFEM ligados ao ferro",
                    xlabel="Indicador",
                    ylabel="Valor (na unidade indicada)",
                    rotate_x=25,
                )
                st.pyplot(fig1)

            if "participacao_total_cfem_percent" in df.columns:
                fig2 = plot_bar(
                    x=df["indicador"],
                    y=df["participacao_total_cfem_percent"],
                    title="Participação dos itens no total da CFEM do ferro (%)",
                    xlabel="Indicador",
                    ylabel="Participação na CFEM de ferro (%)",
                    rotate_x=25,
                )
                st.pyplot(fig2)

            st.markdown(
                "<p class='agro-tip'>A CFEM é a compensação financeira pela exploração mineral. "
                "O ferro responde por uma parcela importante dessa arrecadação.</p>",
                unsafe_allow_html=True,
            )


# ============================================================================
# PÁGINA 7 — DADOS BRUTOS
# ============================================================================


def page_dados_brutos() -> None:
    agro_section_title("Dados brutos da planilha", emoji="📑", badge="VISÃO DETALHADA")

    st.markdown(
        "<p class='agro-tip'>Aqui dá para inspecionar diretamente cada aba da planilha "
        "<code>banco_comex_brasil.xlsx</code> que foi carregada para o dashboard.</p>",
        unsafe_allow_html=True,
    )

    aba = st.selectbox("Escolha a aba:", options=list(data.keys()))

    df = data.get(aba, pd.DataFrame()).copy()
    if df.empty:
        st.info(f"A aba '{aba}' está vazia ou não foi carregada corretamente.")
        return

    st.markdown("#### Filtros rápidos")

    col_f1, col_f2 = st.columns(2)

    with col_f1:
        colunas_cat = [c for c in df.columns if df[c].dtype == "object"]
        col_cat = st.selectbox(
            "Filtrar por coluna categórica (opcional)",
            options=["(Nenhum)"] + colunas_cat,
        )

    with col_f2:
        colunas_num = [c for c in df.columns if np.issubdtype(df[c].dtype, np.number)]
        col_num = st.selectbox(
            "Filtrar por coluna numérica (opcional)",
            options=["(Nenhum)"] + colunas_num,
        )

    df_f = df.copy()

    if col_cat != "(Nenhum)":
        valores = df_f[col_cat].dropna().unique().tolist()
        sel_valores = st.multiselect(
            f"Valores em '{col_cat}'",
            options=valores,
            default=valores,
        )
        df_f = df_f[df_f[col_cat].isin(sel_valores)]

    if col_num != "(Nenhum)":
        min_v = float(df_f[col_num].min())
        max_v = float(df_f[col_num].max())
        if min_v < max_v:
            v_min, v_max = st.slider(
                f"Intervalo numérico para '{col_num}'",
                min_value=min_v,
                max_value=max_v,
                value=(min_v, max_v),
            )
            df_f = df_f[(df_f[col_num] >= v_min) & (df_f[col_num] <= v_max)]
        else:
            st.caption(f"Coluna '{col_num}' tem valor único: {min_v}. Filtro numérico ignorado.")

    st.markdown("#### Tabela resultante")
    st.dataframe(df_f, use_container_width=True)
    st.markdown(
        f"<p class='agro-tip'>Linhas exibidas: <b>{len(df_f)}</b> de {len(df)} "
        f"(aba <b>{aba}</b>).</p>",
        unsafe_allow_html=True,
    )


# ============================================================================
# ROTEAMENTO
# ============================================================================

if pagina == "Visão geral":
    page_overview()
elif pagina == "Diesel & derivados":
    page_diesel_derivados()
elif pagina == "Ferro — Mundo":
    page_ferro_mundo()
elif pagina == "Ferro — Brasil":
    page_ferro_brasil()
elif pagina == "Cadeia de produtos (IEM / ITM)":
    page_cadeia_produtos()
elif pagina == "Preços & CFEM":
    page_precos_cfem()
elif pagina == "Dados brutos da planilha":
    page_dados_brutos()
