"""Gera a entrega da Aula 6 (executar os testes): .tex, .docx e a planilha .xlsx com o resultado e os defeitos.

Uso: python gerar_aula6.py <pasta da entrega> <nome base dos arquivos> <resultado_testes.json>
O JSON vem de ferramentas/executar_testes.js, que executa os testes no sistema pela interface.
"""
import json
import os
import sys

from docx.shared import Pt
from openpyxl import Workbook
from openpyxl.styles import Alignment, Border, Font, PatternFill, Side
from openpyxl.worksheet.datavalidation import DataValidation

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from casos_teste import BASE, CASOS, COMPLEMENTARES, DEFEITOS  # noqa: E402
from docx_base import Entrega  # noqa: E402

pasta, nome, arq = sys.argv[1], sys.argv[2], sys.argv[3]
res = json.load(open(arq, encoding="utf-8"))
obt = {t["id"]: t for t in res["casos"] + res["complementares"]}
data_exec = "/".join(reversed(res["hoje"].split("-")))
TITULO = "Aula 6 · 30/11 · Executar os testes e apresentar"

# o que aconteceu em cada defeito (conferido com o resultado obtido de cada teste)
ordem_dia = obt["TC23"]["obtido"].split(": ", 1)[1].rstrip(".")
ACONTECEU = {
    "D01": "A reserva do Lab 101 das 09:00 às 10:00 foi registrada, com o laboratório já ocupado das 08:00 às 12:00.",
    "D02": "Depois do cancelamento, a nova reserva foi recusada com a mensagem “O Lab 101 já está reservado nesse horário.”",
    "D03": "A busca por Algoritmos não encontrou nada: “Nada encontrado para essa busca.”",
    "D04": "O painel mostra “Lab 201: 2 h”, contando a reserva cancelada.",
    "D05": "A reserva de 1,5 hora foi registrada, sem mensagem de erro.",
    "D06": "A reserva das 20:00 às 23:00 foi registrada, sem mensagem de erro.",
    "D07": "A reserva para 41 alunos foi registrada, sem mensagem de erro.",
    "D08": "A reserva do Lab 202 para 31 alunos foi registrada, sem mensagem de erro.",
    "D09": "A reserva foi registrada, e o Prof. Danilo ficou em dois laboratórios no mesmo horário.",
    "D10": "A reserva para hoje foi registrada, sem mensagem de erro.",
    "D11": "A reserva para daqui a 31 dias foi registrada, sem mensagem de erro.",
    "D12": "A reserva no domingo foi registrada, sem mensagem de erro.",
    "D13": "A reserva de sábado das 10:00 às 13:00 foi registrada, sem mensagem de erro.",
    "D14": f"As reservas do mesmo dia aparecem na ordem {ordem_dia}.",
    "D15": "O contador mostra (4), contando a reserva cancelada.",
}
for d in DEFEITOS:  # cada defeito precisa vir de um teste que falhou
    assert not obt[d[2]]["passou"], f"{d[0]}: o teste {d[2]} passou"
falhas = [t for t in obt.values() if not t["passou"]]
assert len(falhas) == len(DEFEITOS), (len(falhas), len(DEFEITOS))

TESTES = ([(c[0], c[1], c[3], c[4], c[5], c[6], c[7]) for c in CASOS]
          + [(c[0], c[1], c[2], c[3], c[4], c[5], c[6]) for c in COMPLEMENTARES])
sit = lambda i: "Passou" if obt[i]["passou"] else "Falhou"  # noqa: E731
n_pass = sum(obt[t[0]]["passou"] for t in TESTES)
n_ct_pass = sum(obt[c[0]]["passou"] for c in CASOS)
regras_ok = sorted({t[1] for t in TESTES} - {d[1] for d in DEFEITOS})
INTRO = (f"Foram executados os 10 casos de teste da Aula 5 (CT01 a CT10) e mais 17 testes complementares (TC11 a "
         f"TC27), escritos do mesmo modo para cobrir as demais regras de negócio da tela, de RN01 a RN18. Os testes "
         f"foram executados em {data_exec} no sistema do Caso 15 (Laboratório de Sistemas, versão 1.0). Antes de cada "
         f"teste, os dados de exemplo foram restaurados. A execução foi feita por um script que preenche o formulário "
         f"e clica nos botões do próprio sistema, como um usuário faria, e registra o que aparece na tela.")
RESUMO = (f"Dos 27 testes, {n_pass} passaram e {27 - n_pass} falharam. Entre os 10 casos de teste da Aula 5, "
          f"{n_ct_pass} passaram: os quatro valores limite da duração (0, 1, 4 e 5 horas) e o limite de 40 alunos "
          f"funcionaram, mas o sistema aceitou 41 alunos. Cada teste que falhou revelou um defeito diferente, num "
          f"total de {len(DEFEITOS)} defeitos, um em cada uma de {len(DEFEITOS)} regras de negócio. Funcionaram "
          f"corretamente as regras {', '.join(regras_ok[:-1])} e {regras_ok[-1]}.")


def esc(s):
    return (s.replace("&", r"\&").replace("%", r"\%").replace("#", r"\#").replace("_", r"\_")
            .replace("“", "``").replace("”", "''"))


# ------------------------------------------------------------------ .tex
SIT_TEX = {True: "Passou", False: r"\textbf{Falhou}"}
lin_testes = "\n".join(
    f"  {t[0]} & {t[1]} & {esc(t[2])} & {esc(t[5])} & {esc(obt[t[0]]['obtido'])} & "
    f"{SIT_TEX[obt[t[0]]['passou']]} \\\\ \\hline" for t in TESTES)
lin_def = "\n".join(f"  {d[0]} & {d[1]} & {d[2]} & {esc(ACONTECEU[d[0]])} & {esc(d[3])} \\\\ \\hline" for d in DEFEITOS)
lin_cor = "\n".join(f"  {d[0]} & {d[1]} & {esc(d[4])} \\\\ \\hline" for d in DEFEITOS)
tex = rf"""% =====================================================================
% PROJETO DE ENGENHARIA DE SOFTWARE — AULA 6 (30/11)
% Executar os testes e apresentar
% Caso 15 · Reserva de laboratórios da faculdade
% Arquivo gerado por ferramentas/gerar_aula6.py a partir do resultado da
% execução (ferramentas/resultado_testes.json).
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

\setlength{{\parindent}}{{0pt}}
\setlength{{\parskip}}{{6pt}}
\renewcommand{{\arraystretch}}{{1.3}}

\titleformat{{\section}}{{\fontsize{{13}}{{15}}\bfseries}}{{\thesection.}}{{1em}}{{}}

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
\section{{Execução dos testes}}

{INTRO}

\textbf{{Dados padrão das reservas:}} {esc(BASE)}. Os passos de cada teste estão na planilha.

{RESUMO}

{{\footnotesize
\begin{{xltabular}}{{\linewidth}}{{|l|l|>{{\raggedright\arraybackslash}}p{{3.0cm}}|Y|Y|l|}}
  \hline
  \textbf{{Nº}} & \textbf{{RN}} & \textbf{{Teste}} & \textbf{{Resultado esperado}} & \textbf{{Resultado obtido}} & \textbf{{Situação}} \\ \hline
  \endhead
{lin_testes}
\end{{xltabular}}
}}

% ---------------------------------------------------------------------
\section{{Lista de defeitos}}

Cada defeito indica a regra de negócio que não foi cumprida, o teste que o revelou (os passos estão na
planilha), o que aconteceu e o que deveria acontecer. Os defeitos D01 a D04 já tinham sido observados nas
Aulas 1 e 2 e foram confirmados nesta execução.

{{\footnotesize
\begin{{xltabular}}{{\linewidth}}{{|l|l|l|Y|Y|}}
  \hline
  \textbf{{Nº}} & \textbf{{RN}} & \textbf{{Teste}} & \textbf{{O que aconteceu}} & \textbf{{O que deveria acontecer}} \\ \hline
  \endhead
{lin_def}
\end{{xltabular}}
}}

% ---------------------------------------------------------------------
\section{{Correções propostas}}

{{\footnotesize
\begin{{xltabular}}{{\linewidth}}{{|l|l|Y|}}
  \hline
  \textbf{{Nº}} & \textbf{{RN}} & \textbf{{Correção proposta para a versão 2.0}} \\ \hline
  \endhead
{lin_cor}
\end{{xltabular}}
}}

\end{{document}}
"""
open(os.path.join(pasta, nome + ".tex"), "w", encoding="utf-8").write(tex)
print("tex gerado")


# ------------------------------------------------------------------ .docx
def pequena(t):
    for row in t.rows:
        for cell in row.cells:
            for p in cell.paragraphs:
                for r in p.runs:
                    r.font.size = Pt(9)


e = Entrega()
e.cabecalho(TITULO)
e.secao("1. Execução dos testes")
e.par(INTRO)
e.rico([("Dados padrão das reservas: ", True), (BASE + ". Os passos de cada teste estão na planilha.", False)])
e.par(RESUMO)
pequena(e.tabela(["Nº", "RN", "Teste", "Resultado esperado", "Resultado obtido", "Situação"],
                 [[t[0], t[1], t[2], t[5], obt[t[0]]["obtido"],
                   [("Falhou", True)] if not obt[t[0]]["passou"] else "Passou"] for t in TESTES],
                 [1.2, 1.3, 3.4, 3.7, 4.0, 1.4]))
e.secao("2. Lista de defeitos")
e.par("Cada defeito indica a regra de negócio que não foi cumprida, o teste que o revelou (os passos estão na "
      "planilha), o que aconteceu e o que deveria acontecer. Os defeitos D01 a D04 já tinham sido observados nas "
      "Aulas 1 e 2 e foram confirmados nesta execução.")
pequena(e.tabela(["Nº", "RN", "Teste", "O que aconteceu", "O que deveria acontecer"],
                 [[d[0], d[1], d[2], ACONTECEU[d[0]], d[3]] for d in DEFEITOS], [1.2, 1.3, 1.3, 5.6, 5.6]))
e.secao("3. Correções propostas")
pequena(e.tabela(["Nº", "RN", "Correção proposta para a versão 2.0"], [[d[0], d[1], d[4]] for d in DEFEITOS],
                 [1.2, 1.3, 12.5]))
e.salvar(os.path.join(pasta, nome + ".docx"))

# ------------------------------------------------------------------ .xlsx
F = "Arial"
fino = Side(style="thin", color="999999")
borda = Border(left=fino, right=fino, top=fino, bottom=fino)
azul = PatternFill("solid", fgColor="305496")
verm = PatternFill("solid", fgColor="F8CBAD")
verde = PatternFill("solid", fgColor="C6EFCE")


def cabecalho(ws, linha, cols):
    for k, (h, w) in enumerate(cols, start=1):
        c = ws.cell(row=linha, column=k, value=h)
        c.font = Font(name=F, bold=True, color="FFFFFF")
        c.fill = azul
        c.alignment = Alignment(wrap_text=True, vertical="center")
        c.border = borda
        ws.column_dimensions[c.column_letter].width = w


def celula(ws, r, k, v, **kw):
    c = ws.cell(row=r, column=k, value=v)
    c.font = Font(name=F, size=10, bold=kw.get("bold", False))
    c.alignment = Alignment(wrap_text=True, vertical="top")
    c.border = borda
    return c


wb = Workbook()
ws = wb.active
ws.title = "Resultado dos testes"
ws["A1"] = "Resultado dos testes · Caso 15 · Reserva de laboratórios da faculdade"
ws["A1"].font = Font(name=F, bold=True, size=13)
ws["A2"] = f"Executados em {data_exec} no Laboratório de Sistemas, versão 1.0, restaurando os dados de exemplo antes de cada teste."
ws["A3"] = "Dados padrão das reservas: " + BASE + "."
ws["A4"] = "CT01 a CT10: casos de teste da Aula 5. TC11 a TC27: testes complementares para as demais regras."
for c in ("A2", "A3", "A4"):
    ws[c].font = Font(name=F, size=10)
cabecalho(ws, 6, [("Nº", 7), ("RN", 7), ("Teste", 34), ("Passos", 55), ("Dados", 30), ("Resultado esperado", 32),
                  ("Tipo", 14), ("Resultado obtido", 40), ("Situação", 11), ("Defeito", 9)])
def_de = {d[2]: d[0] for d in DEFEITOS}
for r, t in enumerate(TESTES, start=7):
    vals = [t[0], t[1], t[2], "\n".join(f"{k}. {p}" for k, p in enumerate(t[3], 1)), t[4], t[5], t[6],
            obt[t[0]]["obtido"], sit(t[0]), def_de.get(t[0], "—")]
    for k, v in enumerate(vals, start=1):
        c = celula(ws, r, k, v, bold=(k == 9))
        if k == 9:
            c.fill = verde if v == "Passou" else verm
ult = 6 + len(TESTES)
dv = DataValidation(type="list", formula1='"Passou,Falhou"', allow_blank=True)
ws.add_data_validation(dv)
dv.add(f"I7:I{ult}")
ws.freeze_panes = "C7"
r = ult + 2
ws.cell(row=r, column=1, value="Resumo").font = Font(name=F, bold=True)
for k, (rot, f) in enumerate([
        ("Testes executados", f'=COUNTA(A7:A{ult})'),
        ("Passaram", f'=COUNTIF(I7:I{ult},"Passou")'),
        ("Falharam", f'=COUNTIF(I7:I{ult},"Falhou")'),
        ("Casos da Aula 5 que passaram (CT01 a CT10)", '=COUNTIF(I7:I16,"Passou")'),
        ("Defeitos registrados", "=COUNTA(Defeitos!A5:A40)")], start=r + 1):
    ws.cell(row=k, column=1, value=rot).font = Font(name=F, size=10)
    ws.merge_cells(start_row=k, start_column=1, end_row=k, end_column=3)
    c = ws.cell(row=k, column=4, value=f)
    c.font = Font(name=F, size=10, bold=True)
    c.alignment = Alignment(horizontal="left")

wd = wb.create_sheet("Defeitos")
wd["A1"] = "Lista de defeitos · Caso 15"
wd["A1"].font = Font(name=F, bold=True, size=13)
wd["A2"] = "Os passos de cada defeito são os do teste que o revelou (aba Resultado dos testes)."
wd["A2"].font = Font(name=F, size=10)
cabecalho(wd, 4, [("Nº", 7), ("RN", 7), ("Teste", 8), ("O que aconteceu", 48), ("O que deveria acontecer", 44),
                  ("Correção proposta", 50)])
for r, d in enumerate(DEFEITOS, start=5):
    for k, v in enumerate([d[0], d[1], d[2], ACONTECEU[d[0]], d[3], d[4]], start=1):
        celula(wd, r, k, v)
wd.freeze_panes = "B5"
for w in (ws, wd):
    w.page_setup.orientation = "landscape"
    w.page_setup.fitToWidth = 1
destino = os.path.join(pasta, nome + ".xlsx")
wb.save(destino)
print("xlsx gerado:", destino)
