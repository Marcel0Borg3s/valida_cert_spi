"""
utils/validar_nf.py
Validação de Nota Fiscal de Importação.

Responsabilidades:
- Extrair texto de PDF
- Verificar se o documento é uma NF válida
- Detectar se é Entrada ou Saída (sistema de pontuação)
- Retornar resultado estruturado com pendências

Não usa IA — validação baseada em extração de texto + keywords + regex.
"""

import re
import io
import pdfplumber


# ==================== KEYWORDS ====================
# Palavras que DEVEM aparecer em uma NF válida
KEYWORDS_NF = [
    "nota fiscal",
    "danfe",
    "nf-e",
    "nota fiscal eletrônica",
]


# ==================== EXTRAÇÃO DE TEXTO ====================
def extrair_texto(arquivo) -> str:
    """
    Extrai texto de um PDF.

    Args:
        arquivo: UploadedFile do Streamlit (PDF)

    Returns:
        Texto extraído como string. Vazio se falhar.
    """
    nome = arquivo.name.lower()

    if nome.endswith(".pdf"):
        return _extrair_texto_pdf(arquivo)
    else:
        return ""


def _extrair_texto_pdf(arquivo) -> str:
    """Extrai texto de um PDF usando pdfplumber."""
    try:
        arquivo.seek(0)
        with pdfplumber.open(io.BytesIO(arquivo.read())) as pdf:
            texto = ""
            for pagina in pdf.pages:
                texto += pagina.extract_text() or ""
        return texto
    except Exception:
        return ""


# ==================== VALIDAÇÃO: É UMA NF? ====================
def _eh_nota_fiscal(texto: str) -> bool:
    """
    Verifica se o texto contém indicadores de ser uma Nota Fiscal.
    Basta encontrar pelo menos uma das keywords.
    """
    texto_lower = texto.lower()
    return any(kw in texto_lower for kw in KEYWORDS_NF)


# ==================== VALIDAÇÃO: ENTRADA OU SAÍDA ====================
def _detectar_tipo_nf(texto: str) -> tuple:
    """
    Detecta se a NF é de Entrada ou Saída usando sistema de pontuação.
    Combina múltiplos indicadores para chegar a uma conclusão confiável.

    Formato A (valor antes):  '0 - Entrada' / '1 - Saída 0'
        → O número antes é apenas o rótulo do campo no DANFE
        → Não usar para determinar valor

    Formato B (valor depois): 'Entrada: 0' / 'Saída: 1'
        → O número depois é o valor: 0=selecionado, 1=não selecionado

    Outros indicadores:
        → País = EXTERIOR (forte indicador de entrada/importação)
        → NATUREZA DA OPERAÇÃO (Compra vs Saída)

    Returns:
        Tupla com:
            - tipo: 'entrada', 'saida', ou None se não detectar
            - detalhes: lista de strings com os indicadores encontrados
    """
    texto_lower = texto.lower()
    pontos = {"entrada": 0, "saida": 0}
    detalhes = []

    # ── Indicador 1: Campo Entrada/Saída no formato B ──
    # Exemplo: 'Entrada: 0' e 'Saída: 1'
    m_entrada = re.search(r"entrada\s*[:\-]\s*(\d)", texto_lower)
    m_saida = re.search(r"sa[íi]da\s*[:\-]\s*(\d)", texto_lower)

    if m_entrada and m_saida:
        val_entrada = m_entrada.group(1)
        val_saida = m_saida.group(1)

        if val_entrada == "0" and val_saida == "0":
            pontos["entrada"] += 2
            detalhes.append("Campo Entrada/Saída → Entrada")
        elif val_entrada == "0" and val_saida == "1":
            pontos["saida"] += 2
            detalhes.append("Campo Entrada/Saída → Saída")

    # ── Indicador 2: País = EXTERIOR (forte — vale 3 pontos) ──
    if re.search(r"pa[íi]s\s*[\n\r\s]*exterior", texto_lower):
        pontos["entrada"] += 3
        detalhes.append("País = EXTERIOR")

    # ── Indicador 3: Referência geral ao Exterior ──
    # Exclui 'comércio exterior' que aparece em NFs de saída também
    if re.search(r"\bexterior\b", texto_lower) and not re.search(
        r"com[eê]rcio exterior", texto_lower
    ):
        pontos["entrada"] += 1
        detalhes.append("Referência a Exterior")

    # ── Indicador 4: NATUREZA DA OPERAÇÃO ──
    if re.search(r"natureza.*compra", texto_lower):
        pontos["entrada"] += 2
        detalhes.append("Natureza = Compra")

    if re.search(r"natureza.*sa[íi]da", texto_lower):
        pontos["saida"] += 2
        detalhes.append("Natureza = Saída")

    # ── Decisão final por pontuação ──
    if pontos["entrada"] > pontos["saida"]:
        tipo = "entrada"
    elif pontos["saida"] > pontos["entrada"]:
        tipo = "saida"
    else:
        tipo = None

    return tipo, detalhes


# ==================== FUNÇÃO PRINCIPAL ====================
def validar_nota_fiscal(arquivo) -> dict:
    """
    Executa todas as validações na NF.

    Args:
        arquivo: UploadedFile do Streamlit (PDF)

    Returns:
        dict com a estrutura:
        {
            "valido": bool,                ← resultado geral
            "eh_nota_fiscal": bool,        ← é uma NF?
            "tipo_nf": str | None,         ← 'entrada', 'saida', ou None
            "eh_importacao": bool,         ← é entrada (importação)?
            "detalhes_tipo": list[str],    ← indicadores que determinaram o tipo
            "texto_extraido": str,         ← texto completo (para uso posterior)
            "pendencias": list[str],       ← lista de problemas encontrados
        }
    """
    resultado = {
        "valido": False,
        "eh_nota_fiscal": False,
        "tipo_nf": None,
        "eh_importacao": False,
        "detalhes_tipo": [],
        "texto_extraido": "",
        "pendencias": [],
    }

    # ── Extrair texto do PDF ──
    texto = extrair_texto(arquivo)
    resultado["texto_extraido"] = texto

    if not texto.strip():
        resultado["pendencias"].append(
            "Não foi possível extrair texto do documento. "
            "O PDF pode estar escaneado — nesse caso não é possível extrair texto automaticamente."
        )
        return resultado

    # ── Validação 1: é uma NF? ──
    resultado["eh_nota_fiscal"] = _eh_nota_fiscal(texto)

    if not resultado["eh_nota_fiscal"]:
        resultado["pendencias"].append(
            "O documento não parece ser uma Nota Fiscal. "
            "Não foram encontrados indicadores padrão (ex: 'Nota Fiscal', 'DANFE', 'NF-e')."
        )
        return resultado  # Não adianta continuar se não for NF

    # ── Validação 2: é Entrada ou Saída? ──
    tipo, detalhes = _detectar_tipo_nf(texto)
    resultado["tipo_nf"] = tipo
    resultado["detalhes_tipo"] = detalhes

    if tipo is None:
        resultado["pendencias"].append(
            "Não foi possível determinar se a NF é de Entrada ou Saída. "
            "Verificar manualmente."
        )
    elif tipo == "saida":
        resultado["pendencias"].append(
            "A Nota Fiscal é de Saída. O sistema espera NF de Entrada (importação)."
        )
    else:
        # tipo == 'entrada' → é importação
        resultado["eh_importacao"] = True

    # ── Resultado geral ──
    resultado["valido"] = len(resultado["pendencias"]) == 0

    return resultado
