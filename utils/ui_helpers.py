"""
utils/ui_helpers.py
Funções compartilhadas de interface:
- Carregamento do CSS
- Header e Footer
- Tela de informação inicial (sem projeto)
"""

import streamlit as st
import os


def carregar_css():
    """Lê o arquivo styles.css e injeta no Streamlit."""
    css_path = os.path.join(os.path.dirname(__file__), "..", "styles", "styles.css")
    with open(css_path, "r", encoding="utf-8") as f:
        css = f.read()
    st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)


def renderizar_header():
    """Cabeçalho principal da página."""
    st.markdown(
        '<div class="main-header">🔐 Sistema de Pré-Análise de Certificações Ex</div>',
        unsafe_allow_html=True,
    )
    st.markdown(
        '<div class="sub-header">Análise automatizada para emissão de certificado Inmetro modelo SPI</div>',
        unsafe_allow_html=True,
    )


def renderizar_footer():
    """Rodapé da página."""
    st.markdown("---")
    st.caption(
        """
        Sistema de Pré-Análise de Certificações Ex SPI | Desenvolvido por Marcelo Borges
        """
    )


def renderizar_tela_inicial():
    """Tela que aparece quando nenhum projeto está informado."""
    st.info("👈 Informe o número do projeto na barra lateral para começar")

    col1, col2, col3 = st.columns(3)

    with col1:
        st.markdown(
            """
        #### 📋 Documentos Aceitos
        - Certificados IECEX/ATEX (PDF)
        - Nota Fiscal de Importação (PDF)
        - Fotos com etiquetas Ex (JPG/PNG)
        - Documentos ISO (PDF)
        """
        )

    with col2:
        st.markdown(
            """
        #### ✅ Validações Realizadas
        - Código de importação NF = 0
        - Produto consta na NF
        - Etiquetas Ex nas fotos
        - Correspondência certificado x produto
        """
        )

    with col3:
        st.markdown(
            """
        #### 🎯 Resultado
        - Status: Aprovado ou Pendente
        - Lista de documentos
        - Pendências detalhadas
        - Dados extraídos para SPI
        """
        )
