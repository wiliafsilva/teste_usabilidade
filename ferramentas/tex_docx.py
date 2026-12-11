"""Leva a seção Desenvolvimento do artigo (LaTeX) para as entregas: como LaTeX (.tex) e como Word (.docx)."""
import os
import re

from docx.shared import Pt

RAIZ = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
ARTIGO = os.path.join(RAIZ, "Artigo", "Artigo_entrega", "artigo-teste-usabilidade.tex")


def desenvolvimento_tex():
    """Texto da seção 3 do artigo, com as subseções sem número (padrão das entregas)."""
    art = open(ARTIGO, encoding="utf-8").read()
    a = art.index(r"\section{Desenvolvimento}") + len(r"\section{Desenvolvimento}")
    b = art.rindex("% ====", 0, art.index("% 4. CONSIDERAÇÕES FINAIS"))
    return art[a:b].strip().replace(r"\subsection{", r"\subsection*{")


def _inline(txt, rotulos):
    """LaTeX de um parágrafo -> lista de partes (texto, negrito, itálico)."""
    txt = re.sub(r"\s+", " ", txt).strip()
    txt = re.sub(r"Tabela~\\ref\{([^}]*)\}", lambda m: f"Tabela {rotulos[m.group(1)]}", txt)
    txt = (txt.replace("``", "“").replace("''", "”").replace(r"\%", "%").replace(r"\&", "&")
           .replace("--", "–").replace("~", " ").replace(r"\,", " "))
    partes = []
    for tok in re.split(r"(\\emph\{[^}]*\}|\\textbf\{[^}]*\})", txt):
        if not tok:
            continue
        if tok.startswith(r"\emph{"):
            partes.append((tok[6:-1], False, True))
        elif tok.startswith(r"\textbf{"):
            partes.append((tok[8:-1], True))
        else:
            partes.append((tok, False))
    return partes


def desenvolvimento_docx(e, tabela_inicial=1):
    """Escreve a seção 3 do artigo no documento Word e (e, classe Entrega)."""
    tex = desenvolvimento_tex()
    rotulos = {lab: str(tabela_inicial + k) for k, lab in enumerate(re.findall(r"\\label\{([^}]*)\}", tex))}
    blocos = re.split(r"(\\begin\{table\}.*?\\end\{table\})", tex, flags=re.S)
    for bloco in blocos:
        if bloco.startswith(r"\begin{table}"):
            leg = re.search(r"\\caption\{([^}]*)\}", bloco).group(1)
            lab = re.search(r"\\label\{([^}]*)\}", bloco).group(1)
            corpo = re.search(r"\\begin\{tabularx?\}(?:\{[^}]*\})?\{[^}]*\}(.*?)\\end\{tabularx?\}", bloco, re.S).group(1)
            linhas = [l.strip() for l in corpo.replace(r"\hline", "").split(r"\\") if l.strip()]
            celulas = [[_inline(c, rotulos) for c in l.split(" & ")] for l in linhas]
            n = len(celulas[0])
            larg = {3: [3.5, 5.75, 5.75], 4: [5.2, 3.0, 3.4, 3.4], 6: [1.1, 1.3, 5.6, 1.1, 3.6, 1.6]}[n]
            e.legenda(f"Tabela {rotulos[lab]}. {leg}.")
            e.tabela(None, celulas, larg)
            continue
        for trecho in re.split(r"\n\s*\n", bloco):
            trecho = trecho.strip()
            if not trecho:
                continue
            m = re.match(r"\\subsection\*\{([^}]*)\}", trecho)
            if m:
                e.par(m.group(1), bold=True, size=12).paragraph_format.space_before = Pt(8)
                trecho = trecho[m.end():].strip()
                if not trecho:
                    continue
            e.rico(_inline(trecho, rotulos), just=True)
