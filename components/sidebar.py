"""
components/sidebar.py
Toda a estrutura da barra lateral:
- Campo do número do projeto
- Uploads por categoria
- Botão de análise
- Info do sistema
Retorna um dicionário com todos os dados coletados.
"""

import streamlit as st
from datetime import datetime


def renderizar_sidebar() -> dict:
    """
    Monta a sidebar completa e retorna os dados coletados.

    Returns:
        dict com as chaves:
            - projeto_numero (str)
            - certificados (list de UploadedFile)
            - nota_fiscal (UploadedFile ou None)
            - fotos (list de UploadedFile)
            - isos (list de UploadedFile)
            - btn_analisar (bool)
    """
    with st.sidebar:
        st.markdown("### 📁 Upload de Documentos")
        st.markdown("---")

        # ── Número do projeto ──
        projeto_numero = st.text_input(
            "Número do Projeto",
            placeholder="ex: 181234.1",
            help="Informe o número padrão do projeto",
        )

        if projeto_numero:
            st.success(f"📂 Projeto: **{projeto_numero}**")

        st.markdown("---")

        # ── Uploads por categoria ──
        st.markdown("#### Certificados IECEX/ATEX, ...")
        certificados = st.file_uploader(
            "Certificados",
            type=["pdf", "jpg", "jpeg", "png"],
            accept_multiple_files=True,
            key="cert",
            label_visibility="collapsed",
        )

        st.markdown("#### Nota Fiscal")
        nota_fiscal = st.file_uploader(
            "Nota Fiscal",
            type=["pdf", "jpg", "jpeg", "png"],
            key="nf",
            label_visibility="collapsed",
        )

        st.markdown("#### Fotos do Produto")
        fotos = st.file_uploader(
            "Fotos com etiquetas Ex",
            type=["pdf", "jpg", "jpeg", "png"],
            accept_multiple_files=True,
            key="fotos",
            label_visibility="collapsed",
        )

        st.markdown("#### Documentos ISO")
        isos = st.file_uploader(
            "ISOs",
            type=["pdf", "jpg", "jpeg", "png"],
            accept_multiple_files=True,
            key="iso",
            label_visibility="collapsed",
        )

        st.markdown("#### Manual de Uso/Operação")
        manual = st.file_uploader(
            "Manual",
            type=["pdf"],
            key="manual",
            label_visibility="collapsed",
        )

        st.markdown("---")

        # ── Botão de análise ──
        btn_analisar = st.button(
            "🔍 Iniciar Análise",
            type="primary",
            use_container_width=True,
            disabled=not projeto_numero,
        )

        st.markdown("---")

        # ── Info do sistema ──
        st.markdown("### ℹ️ Sistema")
        st.caption("Versão: 1.0.0")
        st.caption(f"Data: {datetime.now().strftime('%d/%m/%Y')}")

    return {
        "projeto_numero": projeto_numero,
        "certificados": certificados if certificados else [],
        "nota_fiscal": nota_fiscal,
        "fotos": fotos if fotos else [],
        "isos": isos if isos else [],
        "manual": manual,
        "btn_analisar": btn_analisar,
    }
