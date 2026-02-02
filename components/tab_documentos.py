"""
components/tab_documentos.py
Aba "Documentos Enviados":
- Métricas de quantidade por tipo
- Listagem dos arquivos com nome e tamanho
"""

import streamlit as st


def renderizar_tab_documentos(dados: dict):
    """
    Renderiza a aba de documentos enviados.

    Args:
        dados: dicionário retornado pela sidebar com os arquivos.
    """
    projeto_numero = dados["projeto_numero"]
    certificados = dados["certificados"]
    nota_fiscal = dados["nota_fiscal"]
    fotos = dados["fotos"]
    isos = dados["isos"]
    manual = dados["manual"]

    st.markdown(f"### Projeto: {projeto_numero}")

    # ── Métricas ──
    col1, col2, col3, col4, col5 = st.columns(5)

    with col1:
        st.metric("Certificados", len(certificados))
    with col2:
        st.metric("Nota Fiscal", 1 if nota_fiscal else 0)
    with col3:
        st.metric("Fotos", len(fotos))
    with col4:
        st.metric("ISOs", len(isos))
    with col5:
        st.metric("Manual", 1 if manual else 0)

    st.markdown("---")

    # ── Listagem dos arquivos ──
    tem_arquivos = certificados or nota_fiscal or fotos or isos or manual

    if not tem_arquivos:
        st.info("Nenhum documento enviado ainda. Use a barra lateral para fazer upload.")
        return

    st.markdown("#### 📄 Arquivos Recebidos:")

    if certificados:
        st.markdown("**Certificados:**")
        for cert in certificados:
            st.write(f"- 📜 {cert.name} ({cert.size / 1024:.1f} KB)")

    if nota_fiscal:
        st.markdown("**Nota Fiscal:**")
        st.write(f"- 🧾 {nota_fiscal.name} ({nota_fiscal.size / 1024:.1f} KB)")

    if fotos:
        st.markdown("**Fotos:**")
        for foto in fotos:
            st.write(f"- 📸 {foto.name} ({foto.size / 1024:.1f} KB)")

    if isos:
        st.markdown("**ISOs:**")
        for iso in isos:
            st.write(f"- 📋 {iso.name} ({iso.size / 1024:.1f} KB)")

    if manual:
        st.markdown("**Manual:**")
        st.write(f"- 📖 {manual.name} ({manual.size / 1024:.1f} KB)")
