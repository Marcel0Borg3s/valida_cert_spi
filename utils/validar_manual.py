"""
utils/validar_manual.py
Validação de Manual de uso/operação.

Responsabilidades:
- Extrair texto de PDF
- Verificar se o documento é um Manual (palavras-chave)
- Verificar se está em português do Brasil
- Retornar resultado estruturado com pendências

Não usa IA — validação baseada em extração de texto + keywords + detecção de idioma.
"""

import re
import io
import pdfplumber


# ==================== KEYWORDS ====================
# Palavras que indicam que é um Manual
KEYWORDS_MANUAL = [
    "manual",
    "instrução",
    "instruções",
    "operação",
    "operacao",
    "instalação",
    "instalacao",
    "usuário",
    "usuario",
    "manutenção",
    "manutencao",
    "funcionamento",
    "utilização",
    "utilizacao",
    "cuidado"
    "cuidados",
    "segurança",
    "montagem",
    "nota",
    "recomendada",
    "recomendadas",
]

# Palavras comuns em português brasileiro (para detecção de idioma)
PALAVRAS_PT_BR = [
    "o",
    "a",
    "de",
    "para",
    "com",
    "por",
    "em",
    "do",
    "da",
    "no",
    "na",
    "os",
    "as",
    "que",
    "não",
    "nao",
    "ser",
    "são",
    "sao",
    "como",
    "quando",
    "onde",
    "este",
    "esta",
    "deve",
    "podem",
    "através",
    "atraves",
    "durante",
    "após",
    "apos",
    "antes",
    "sobre",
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
            # Extrair apenas primeiras 5 páginas para performance
            for pagina in pdf.pages[:5]:
                texto += pagina.extract_text() or ""
        return texto
    except Exception:
        return ""


# ==================== VALIDAÇÕES ====================
def _eh_manual(texto: str) -> tuple[bool, list[str]]:
    """
    Verifica se o documento é um Manual.
    Busca por palavras-chave relacionadas a manuais/instruções.

    Returns:
        Tupla com:
            - bool: True se for manual
            - list: palavras-chave encontradas
    """
    texto_lower = texto.lower()
    palavras_encontradas = []

    for keyword in KEYWORDS_MANUAL:
        if keyword in texto_lower:
            palavras_encontradas.append(keyword)

    # É manual se encontrou pelo menos 2 palavras-chave
    eh_manual = len(palavras_encontradas) >= 2

    return eh_manual, palavras_encontradas


def _eh_portugues_br(texto: str) -> tuple[bool, float]:
    """
    Detecta se o texto está em português.
    
    Estratégia simples:
    - Conta quantas palavras comuns em PT-BR aparecem no texto
    - Calcula percentual de palavras PT-BR vs total de palavras
    - Se > 30% das palavras são PT-BR, considera português

    Returns:
        Tupla com:
            - bool: True se for português
            - float: confiança (0.0 a 1.0)
    """
    # Extrair palavras do texto (apenas letras, lowercase)
    palavras_texto = re.findall(r'\b[a-záàâãéêíóôõúç]+\b', texto.lower())

    if not palavras_texto:
        return False, 0.0

    # Contar quantas são palavras comuns em PT-BR
    count_pt = sum(1 for palavra in palavras_texto if palavra in PALAVRAS_PT_BR)

    # Calcular percentual
    percentual = count_pt / len(palavras_texto)

    # Considera PT-BR se > 30% das palavras são comuns em português
    eh_pt = percentual > 0.30

    return eh_pt, percentual


# ==================== FUNÇÃO PRINCIPAL ====================
def validar_manual(arquivo) -> dict:
    """
    Executa todas as validações no Manual.

    Args:
        arquivo: UploadedFile do Streamlit (PDF)

    Returns:
        dict com a estrutura:
        {
            "valido": bool,                 ← resultado geral
            "eh_manual": bool,              ← é um manual?
            "keywords_encontradas": list,   ← palavras-chave que identificaram como manual
            "eh_portugues": bool,           ← está em português?
            "confianca_idioma": float,      ← confiança da detecção (0.0 a 1.0)
            "texto_extraido": str,          ← texto completo (primeiras páginas)
            "pendencias": list[str],        ← lista de problemas encontrados
        }
    """
    resultado = {
        "valido": False,
        "eh_manual": False,
        "keywords_encontradas": [],
        "eh_portugues": False,
        "confianca_idioma": 0.0,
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

    # ── Validação 1: é um Manual? ──
    eh_manual, keywords = _eh_manual(texto)
    resultado["eh_manual"] = eh_manual
    resultado["keywords_encontradas"] = keywords

    if not eh_manual:
        resultado["pendencias"].append(
            f"O documento não parece ser um Manual. "
            f"Foram encontradas apenas {len(keywords)} palavras-chave relacionadas a manuais "
            f"(necessário pelo menos 2)."
        )
        return resultado  # Não adianta continuar se não for manual

    # ── Validação 2: está em Português? ──
    eh_pt, confianca = _eh_portugues_br(texto)
    resultado["eh_portugues"] = eh_pt
    resultado["confianca_idioma"] = confianca

    if not eh_pt:
        resultado["pendencias"].append(
            f"O Manual não parece estar em Português. "
            f"Apenas {confianca*100:.1f}% das palavras são comuns em PT-BR "
            f"(necessário > 30%)."
        )

    # ── Resultado geral ──
    resultado["valido"] = len(resultado["pendencias"]) == 0

    return resultado
