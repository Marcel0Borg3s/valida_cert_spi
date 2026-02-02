"""
app.py — Entrada principal do sistema.

Sistema de Pré-Análise de Certificações Ex
Validação de certificados IECEX, ATEX, NF, Fotos e ISOs
para emissão de certificado Inmetro modelo SPI.

Estrutura:
    app.py                      ← este arquivo (orquestrador)
    styles/
        styles.css              ← estilos visuais
    components/
        sidebar.py              ← sidebar com uploads e campos
        tab_documentos.py       ← aba de documentos enviados
        tab_analise.py          ← aba de análise
        tab_relatorio.py        ← aba de relatório
    utils/
        ui_helpers.py           ← CSS, header, footer, tela inicial
"""

import streamlit as st

from utils.ui_helpers import carregar_css, renderizar_header, renderizar_footer, renderizar_tela_inicial
from components.sidebar import renderizar_sidebar
from components.tab_documentos import renderizar_tab_documentos
from components.tab_analise import renderizar_tab_analise
from components.tab_relatorio import renderizar_tab_relatorio


# ── Configuração da página ──
st.set_page_config(
    page_title="Análise Certificação Ex modelo SPI",
    page_icon="📋",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── CSS global ──
carregar_css()

# ── Sidebar (coleta todos os dados do usuário) ──
dados = renderizar_sidebar()

# ── Header ──
renderizar_header()

# ── Área principal ──
if not dados["projeto_numero"]:
    # Nenhum projeto informado → tela de informação
    renderizar_tela_inicial()

else:
    # Projeto informado → abas de trabalho
    tab_documentos, tab_analise, tab_relatorio = st.tabs([
        "📤 Documentos Enviados",
        "🔍 Análise em Andamento",
        "📊 Relatório Final",
    ])

    with tab_documentos:
        renderizar_tab_documentos(dados)

    with tab_analise:
        renderizar_tab_analise(dados)

    with tab_relatorio:
        renderizar_tab_relatorio(dados)

# ── Footer ──
renderizar_footer()
