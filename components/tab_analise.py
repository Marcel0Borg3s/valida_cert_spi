"""
components/tab_analise.py
Aba "Análise em Andamento":
- Checklist de documentos quando ainda não iniciou
- Progress bar durante a análise
- Será aqui que a lógica real de processamento vai entrar nas próximas etapas
"""

import streamlit as st
import time

from utils.validar_nf import validar_nota_fiscal
from utils.validar_manual import validar_manual


def renderizar_tab_analise(dados: dict):
    """
    Renderiza a aba de análise.

    Args:
        dados: dicionário retornado pela sidebar com os arquivos e btn_analisar.
    """
    certificados = dados["certificados"]
    nota_fiscal = dados["nota_fiscal"]
    fotos = dados["fotos"]
    isos = dados["isos"]
    btn_analisar = dados["btn_analisar"]

    if btn_analisar:
        _executar_analise(dados)
    else:
        _mostrar_checklist(certificados, nota_fiscal, fotos, isos)


# ── Checklist (antes de iniciar) ──
def _mostrar_checklist(certificados, nota_fiscal, fotos, isos):
    st.info("👈 Clique em 'Iniciar Análise' na barra lateral para começar")
    st.markdown("#### 📋 Checklist de Documentos")

    st.checkbox("Certificado IECEX ou ATEX", value=bool(certificados), disabled=True)
    st.checkbox("Nota Fiscal de Importação", value=bool(nota_fiscal), disabled=True)
    st.checkbox("Fotos do produto com etiquetas", value=bool(fotos), disabled=True)
    st.checkbox("Documento ISO (opcional)", value=bool(isos), disabled=True)


# ── Execução da análise ──
def _executar_analise(dados: dict):
    nota_fiscal = dados["nota_fiscal"]
    manual = dados["manual"]

    st.markdown("### 🔄 Análise em Andamento...")
    st.markdown("---")

    # ── Validação da Nota Fiscal ──
    if nota_fiscal:
        st.markdown("#### 🧾 Nota Fiscal")
        with st.spinner("Validando Nota Fiscal..."):
            resultado_nf = validar_nota_fiscal(nota_fiscal)
        _renderizar_resultado_nf(resultado_nf)
    else:
        st.markdown("#### 🧾 Nota Fiscal")
        st.warning("⚠️ Nenhuma Nota Fiscal enviada.")

    st.markdown("---")

    # ── Validação do Manual ──
    if manual:
        st.markdown("#### 📖 Manual de Uso/Operação")
        with st.spinner("Validando Manual..."):
            resultado_manual = validar_manual(manual)
        _renderizar_resultado_manual(resultado_manual)
    else:
        st.markdown("#### 📖 Manual de Uso/Operação")
        st.warning("⚠️ Nenhum Manual enviado.")

    st.markdown("---")

    # ── Certificados (ainda sem validador — próxima etapa) ──
    st.markdown("#### 📜 Certificados IECEX/ATEX")
    st.info("⏳ Validação de certificados será implementada na próxima etapa.")

    st.markdown("---")

    # ── Fotos (ainda sem validador) ──
    st.markdown("#### 📸 Fotos do Produto")
    st.info("⏳ Validação de fotos será implementada na próxima etapa.")

    st.markdown("---")

    # ── ISOs (ainda sem validador) ──
    st.markdown("#### 📋 Documentos ISO")
    st.info("⏳ Validação de ISOs será implementada na próxima etapa.")


# ── Renderizar resultado da NF ──
def _renderizar_resultado_nf(resultado: dict):
    """Monta a visualização estruturada do resultado da validação da NF."""

    if resultado["valido"]:
        st.success("✅ Nota Fiscal válida — importação confirmada.")
    else:
        st.warning("⚠️ Pendências encontradas na Nota Fiscal.")

    # Detalhes das validações
    col1, col2 = st.columns(2)

    with col1:
        label = "✅ É Nota Fiscal" if resultado["eh_nota_fiscal"] else "❌ Não é Nota Fiscal"
        st.metric("Tipo de Documento", label)

    with col2:
        if resultado["tipo_nf"] == "entrada":
            label = "✅ Entrada (Importação)"
        elif resultado["tipo_nf"] == "saida":
            label = "❌ Saída"
        else:
            label = "❓ Não determinado"
        st.metric("Entrada / Saída", label)

    # Indicadores que determinaram o tipo
    if resultado["detalhes_tipo"]:
        st.markdown("\n**Indicadores encontrados:**")
        for d in resultado["detalhes_tipo"]:
            st.markdown(f"- 🔍 {d}")

    st.markdown("---")

    # Dados extraídos da NF
    st.markdown("#### 📋 Dados Extraídos")
    
    col1, col2 = st.columns(2)
    
    with col1:
        importador = resultado.get("importador") or "Não identificado"
        st.markdown(f"**Importador:**  \n{importador}")
        
        nf_numero = resultado.get("nf_numero") or "Não identificado"
        st.markdown(f"**Número NF:**  \n{nf_numero}")
    
    with col2:
        nf_data = resultado.get("nf_data") or "Não identificado"
        st.markdown(f"**Data Emissão:**  \n{nf_data}")
        
        endereco = resultado.get("endereco") or "Não identificado"
        st.markdown(f"**Endereço:**  \n{endereco}")

    # Lista de pendências
    if resultado["pendencias"]:
        st.markdown("\n**Pendências:**")
        for p in resultado["pendencias"]:
            st.markdown(f"- ⚠️ {p}")


# ── Renderizar resultado do Manual ──
def _renderizar_resultado_manual(resultado: dict):
    """Monta a visualização estruturada do resultado da validação do Manual."""

    if resultado["valido"]:
        st.success("✅ Manual válido — documento está em PT-BR.")
    else:
        st.warning("⚠️ Pendências encontradas no Manual.")

    # Detalhes das validações
    col1, col2 = st.columns(2)

    with col1:
        label = "✅ É Manual" if resultado["eh_manual"] else "❌ Não é Manual"
        st.metric("Tipo de Documento", label)
        
        # Mostrar keywords encontradas
        if resultado["keywords_encontradas"]:
            keywords_str = ", ".join(resultado["keywords_encontradas"][:5])
            if len(resultado["keywords_encontradas"]) > 5:
                keywords_str += "..."
            st.caption(f"Keywords: {keywords_str}")

    with col2:
        if resultado["eh_portugues"]:
            label = "✅ Português (BR)"
            confianca = resultado["confianca_idioma"]
            st.metric("Idioma", f"{label} ({confianca*100:.0f}%)")
        else:
            label = "❌ Outro idioma"
            confianca = resultado["confianca_idioma"]
            st.metric("Idioma", f"{label} ({confianca*100:.0f}%)")

    # Lista de pendências
    if resultado["pendencias"]:
        st.markdown("\n**Pendências:**")
        for p in resultado["pendencias"]:
            st.markdown(f"- ⚠️ {p}")
