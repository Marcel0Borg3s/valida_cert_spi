"""
components/tab_relatorio.py
Aba "Relatório Final":
- Placeholder até a análise ser executada
- Estrutura pronta para receber os dados reais nas próximas etapas
"""

import streamlit as st


def renderizar_tab_relatorio(dados: dict):
    """
    Renderiza a aba de relatório.

    Args:
        dados: dicionário retornado pela sidebar.
               Futuramente vai receber também os resultados da análise.
    """
    st.markdown("### 📊 Relatório de Pré-Análise")

    # Placeholder até a análise estar implementada
    st.info("Execute a análise para visualizar o relatório completo")

    # Preview da estrutura do relatório
    with st.expander("👁️ Preview do Relatório"):
        st.markdown(
            """
            O relatório final conterá:

            **1. Status Geral**
            - ✅ Aprovado para análise final
            - ⚠️ Pendências encontradas

            **2. Documentos Analisados**
            - Lista completa de arquivos processados

            **3. Validações Realizadas**
            - Código de importação
            - Produtos na NF
            - Marcações Ex nas fotos
            - Correspondência certificado x produto

            **4. Dados Extraídos**
            - Informações prontas para preenchimento do SPI

            **5. Pendências (se houver)**
            - Lista detalhada do que está faltando
            """
        )
