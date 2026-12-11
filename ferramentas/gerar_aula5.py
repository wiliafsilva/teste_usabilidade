"""Gera a entrega da Aula 5 (casos de teste): .tex, .docx e a planilha .xlsx.

Uso: python gerar_aula5.py <pasta da entrega> <nome base dos arquivos>
O desenvolvimento do artigo é copiado do arquivo do artigo (seção 3).
"""
import os
import sys

from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from casos_teste import BASE, CASOS  # noqa: E402
from docx_base import REFS, Entrega  # noqa: E402
from tex_docx import desenvolvimento_docx, desenvolvimento_tex  # noqa: E402

pasta, nome = sys.argv[1], sys.argv[2]
TITULO = "Aula 5 · 28/11 · Escrever casos de teste"
LIMITES = [
    ("RN03 · Duração de 1 a 4 horas", "0, 1, 4 e 5 horas", "CT03, CT01, CT02 e CT04"),
    ("RN05 · Até 40 alunos", "40 e 41 alunos", "CT05 e CT06"),
    ("RN06 · Lab 202 com 30 lugares", "31 alunos no Lab 202", "CT07"),
    ("RN13 · Sábado até 12:00", "Término às 13:00 no sábado", "CT08"),
]
INTRO = ("Os 10 casos de teste foram escritos a partir das histórias de usuário da Aula 1 (H02 reservar, "
         "H03 cancelar e H05 buscar) e das regras de negócio mostradas na tela do sistema. Antes de cada caso, os "
         "dados de exemplo são restaurados. Quando o caso cadastra uma reserva, usa os dados padrão abaixo e muda "
         "só o que está na coluna Dados. Os passos detalhados de cada caso estão na planilha.")
CERTOS = [c[0] for c in CASOS if c[7].endswith("certo")]
ERROS = [c[0] for c in CASOS if c[7].endswith("erro")]


def esc(s):
    return s.replace("&", r"\&").replace("%", r"\%").replace("#", r"\#").replace("_", r"\_")


# ------------------------------------------------------------------ .tex
linhas_casos = "\n".join(
    f"  {c[0]} & {c[1]} & {c[2]} & {esc(c[3])} & {esc(c[5])} & {esc(c[6])} & {c[7].replace('Deve dar ', '')} \\\\ \\hline"
    for c in CASOS)
linhas_lim = "\n".join(f"  {esc(a)} & {esc(b)} & {c} \\\\ \\hline" for a, b, c in LIMITES)
tex = rf"""% =====================================================================
% PROJETO DE ENGENHARIA DE SOFTWARE — AULA 5 (até 28/11)
% Escrever casos de teste
% Caso 15 · Reserva de laboratórios da faculdade
% Arquivo gerado por ferramentas/gerar_aula5.py (os casos ficam em
% ferramentas/casos_teste.py e o desenvolvimento vem do artigo).
% =====================================================================

\documentclass[a4paper,12pt]{{article}}

\usepackage[utf8]{{inputenc}}
\usepackage[T1]{{fontenc}}
\usepackage[brazilian]{{babel}}
\usepackage{{times}}
\usepackage[a4paper,top=3cm,left=3cm,right=3cm,bottom=2.5cm]{{geometry}}
\usepackage{{xltabular}}
\usepackage{{array}}
\usepackage{{titlesec}}
\usepackage{{setspace}}
\usepackage{{caption}}

\setlength{{\parindent}}{{0pt}}
\setlength{{\parskip}}{{6pt}}
\renewcommand{{\arraystretch}}{{1.3}}
\captionsetup{{font=small,labelfont=bf,labelsep=period}}

\titleformat{{\section}}{{\fontsize{{13}}{{15}}\bfseries}}{{\thesection.}}{{1em}}{{}}
\titleformat{{\subsection}}{{\fontsize{{12}}{{14}}\bfseries}}{{\thesubsection.}}{{1em}}{{}}

\newcolumntype{{Y}}{{>{{\raggedright\arraybackslash}}X}}

\begin{{document}}
\pagestyle{{plain}}

\begin{{center}}
  {{\small\bfseries PROJETO DE ENGENHARIA DE SOFTWARE}}\\[4pt]
  {{\fontsize{{16}}{{20}}\selectfont\bfseries {TITULO}}}\\[6pt]
  {{\large Caso 15 · Reserva de laboratórios da faculdade}}
\end{{center}}

\vspace{{6pt}}

\begin{{xltabular}}{{\linewidth}}{{|l|Y|}}
  \hline
  \textbf{{Professor}} & Sérgio Santana \\ \hline
  \textbf{{Disciplina}} & Laboratório de Engenharia de Software \\ \hline
  \textbf{{Integrante}} & Wilia Francisco da Silva \\ \hline
  \textbf{{Regra para testar}} & Reservas de 1 a 4 horas, para até 40 alunos \\ \hline
\end{{xltabular}}

% ---------------------------------------------------------------------
\section{{Casos de teste}}

{INTRO}

\textbf{{Dados padrão:}} {esc(BASE)}.

{{\footnotesize
\begin{{xltabular}}{{\linewidth}}{{|l|l|l|>{{\raggedright\arraybackslash}}p{{2.6cm}}|Y|Y|l|}}
  \hline
  \textbf{{Nº}} & \textbf{{RN}} & \textbf{{Hist.}} & \textbf{{O que testar}} & \textbf{{Dados}} & \textbf{{Resultado esperado}} & \textbf{{Tipo}} \\ \hline
  \endhead
{linhas_casos}
\end{{xltabular}}
}}

Devem dar certo: {", ".join(CERTOS)}. Devem dar erro: {", ".join(ERROS)}.

% ---------------------------------------------------------------------
\section{{Valores limite}}

A regra do caso é \emph{{reservas de 1 a 4 horas, para até 40 alunos}}. Para a duração, foram testados os 4
valores limite: 0 e 5 horas, que devem ser recusados, e 1 e 4 horas, que devem ser aceitos. Para a quantidade de
alunos, foram testados 40, que deve ser aceito, e 41, que deve ser recusado. Também foram testados os limites de
duas regras ligadas a essa: a capacidade do Lab 202 e o horário de sábado.

\begin{{xltabular}}{{\linewidth}}{{|>{{\raggedright\arraybackslash}}p{{5.2cm}}|Y|l|}}
  \hline
  \textbf{{Regra}} & \textbf{{Valores testados}} & \textbf{{Casos}} \\ \hline
  \endhead
{linhas_lim}
\end{{xltabular}}

% ---------------------------------------------------------------------
\section{{Artigo: desenvolvimento}}
\setcounter{{table}}{{0}} % as tabelas do artigo voltam a ser 1, 2 e 3

{desenvolvimento_tex()}

\subsection*{{Referências citadas no desenvolvimento}}

{{\small
BANGOR, A.; KORTUM, P. T.; MILLER, J. T. An empirical evaluation of the System Usability Scale. \emph{{International Journal of Human-Computer Interaction}}, v. 24, n. 6, p. 574--594, 2008. DOI: 10.1080/10447310802205776.

BROOKE, J. SUS: a ``quick and dirty'' usability scale. In: JORDAN, P. W. et al. (Ed.). \emph{{Usability Evaluation in Industry}}. London: Taylor \& Francis, 1996. p. 189--194.

NIELSEN, J.; LANDAUER, T. K. A mathematical model of the finding of usability problems. In: \emph{{Proceedings of the INTERCHI'93 Conference on Human Factors in Computing Systems}}. Amsterdam: ACM, 1993. p. 206--213. DOI: 10.1145/169059.169166.

NIELSEN, J.; MOLICH, R. Heuristic evaluation of user interfaces. In: \emph{{Proceedings of the SIGCHI Conference on Human Factors in Computing Systems (CHI'90)}}. Seattle: ACM, 1990. p. 249--256. DOI: 10.1145/97243.97281.
}}

\end{{document}}
"""
open(os.path.join(pasta, nome + ".tex"), "w", encoding="utf-8").write(tex)
print("tex gerado")

# ------------------------------------------------------------------ .docx
e = Entrega()
e.cabecalho(TITULO)
e.secao("1. Casos de teste")
e.par(INTRO)
e.rico([("Dados padrão: ", True), (BASE + ".", False)])
t = e.tabela(["Nº", "RN", "Hist.", "O que testar", "Dados", "Resultado esperado", "Tipo"],
             [[c[0], c[1], c[2], c[3], c[5], c[6], c[7].replace("Deve dar ", "")] for c in CASOS],
             [1.2, 1.3, 1.1, 3.2, 3.2, 3.6, 1.4])
for row in t.rows:
    for cell in row.cells:
        for p in cell.paragraphs:
            for r in p.runs:
                r.font.size = Pt(9)
e.par(f"Devem dar certo: {', '.join(CERTOS)}. Devem dar erro: {', '.join(ERROS)}.")
e.secao("2. Valores limite")
e.rico([("A regra do caso é ", False), ("reservas de 1 a 4 horas, para até 40 alunos", False, True),
        (". Para a duração, foram testados os 4 valores limite: 0 e 5 horas, que devem ser recusados, e 1 e 4 horas, "
         "que devem ser aceitos. Para a quantidade de alunos, foram testados 40, que deve ser aceito, e 41, que deve "
         "ser recusado. Também foram testados os limites de duas regras ligadas a essa: a capacidade do Lab 202 e o "
         "horário de sábado.", False)])
e.tabela(["Regra", "Valores testados", "Casos"], [list(x) for x in LIMITES], [5.5, 5.0, 4.5])
e.secao("3. Artigo: desenvolvimento")
desenvolvimento_docx(e)
e.par("Referências citadas no desenvolvimento", bold=True)
for k in ("F4", "F3", "F1", "F2"):
    e.rico(REFS[k], size=10)
e.salvar(os.path.join(pasta, nome + ".docx"))

# ------------------------------------------------------------------ .xlsx
wb = Workbook()
ws = wb.active
ws.title = "Casos de teste"
fonte = "Arial"
fino = Side(style="thin", color="999999")
borda = Border(left=fino, right=fino, top=fino, bottom=fino)
ws["A1"] = "Casos de teste · Caso 15 · Reserva de laboratórios da faculdade"
ws["A1"].font = Font(name=fonte, bold=True, size=13)
ws["A2"] = "Regra para testar: reservas de 1 a 4 horas, para até 40 alunos (Lab 202: 30). Integrante: Wilia Francisco da Silva."
ws["A3"] = "Dados padrão das reservas: " + BASE + "."
ws["A4"] = ("Legenda: as colunas amarelas (Resultado obtido e Situação) são preenchidas na Aula 6, ao executar os "
            "testes. Em Situação, escolha Passou ou Falhou na lista.")
for c in ("A2", "A3", "A4"):
    ws[c].font = Font(name=fonte, size=10)
cab = ["Nº", "RN", "História", "O que testar", "Passos", "Dados", "Resultado esperado", "Tipo", "Valor limite",
       "Resultado obtido", "Situação"]
larg = [7, 7, 9, 30, 55, 32, 34, 14, 26, 34, 11]
for k, (h, w) in enumerate(zip(cab, larg), start=1):
    c = ws.cell(row=6, column=k, value=h)
    c.font = Font(name=fonte, bold=True, color="FFFFFF")
    c.fill = PatternFill("solid", fgColor="305496")
    c.alignment = Alignment(wrap_text=True, vertical="center")
    c.border = borda
    ws.column_dimensions[c.column_letter].width = w
amarelo = PatternFill("solid", fgColor="FFF2CC")
for i, (cid, rn, h, oq, passos, dados, esp, tipo, lim) in enumerate(CASOS, start=7):
    vals = [cid, rn, h, oq, "\n".join(f"{k}. {p}" for k, p in enumerate(passos, 1)), dados, esp, tipo, lim or "—", None, None]
    for k, v in enumerate(vals, start=1):
        c = ws.cell(row=i, column=k, value=v)
        c.font = Font(name=fonte, size=10)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        c.border = borda
        if k >= 10:
            c.fill = amarelo
dv = DataValidation(type="list", formula1='"Passou,Falhou"', allow_blank=True)
ws.add_data_validation(dv)
dv.add(f"K7:K{6 + len(CASOS)}")
ws.freeze_panes = "B7"
r = 8 + len(CASOS)
ws.cell(row=r, column=1, value="Resumo").font = Font(name=fonte, bold=True)
resumo = [("Casos que devem dar certo", f'=COUNTIF(H7:H16,"Deve dar certo")'),
          ("Casos que devem dar erro", f'=COUNTIF(H7:H16,"Deve dar erro")'),
          ("Casos com valor limite", f'=COUNTIF(I7:I16,"<>—")'),
          ("Passaram (Aula 6)", '=COUNTIF(K7:K16,"Passou")'),
          ("Falharam (Aula 6)", '=COUNTIF(K7:K16,"Falhou")')]
for k, (rot, f) in enumerate(resumo, start=r + 1):
    ws.cell(row=k, column=1, value=rot).font = Font(name=fonte, size=10)
    ws.merge_cells(start_row=k, start_column=1, end_row=k, end_column=3)
    c = ws.cell(row=k, column=4, value=f)
    c.font = Font(name=fonte, size=10, bold=True)
    c.alignment = Alignment(horizontal="left")
ws.page_setup.orientation = "landscape"
ws.page_setup.fitToWidth = 1
destino = os.path.join(pasta, nome + ".xlsx")
wb.save(destino)
print("xlsx gerado:", destino)
