"""Casos de teste do Caso 15 (aula 5) e testes complementares e defeitos (aula 6).

Os 10 casos de teste (CT01 a CT10) são a entrega da aula 5. Os testes complementares
(TC11 a TC27) cobrem as demais regras de negócio e são executados na aula 6, junto com os casos.
Os resultados obtidos vêm da execução registrada em resultado_testes.json.
"""

RESTAURAR = "Abrir o Caso 15 no Laboratório de Sistemas e clicar em Restaurar dados de exemplo."
REGISTRAR = "Clicar em Registrar reserva."
BASE = ("Professor: Profa. Ana Souza; Disciplina: Estrutura de Dados; Laboratório: Lab 201; "
        "Data: um dia de segunda a sexta daqui a 7 dias; Início: 10:00; Duração: 2; Alunos: 30")
CERTO, ERRO = "Deve dar certo", "Deve dar erro"
RECUSA = "A reserva é recusada e aparece uma mensagem de erro."
ACEITA = "A reserva é registrada e aparece na lista."


def reserva(muda):
    return [RESTAURAR, f"Preencher o formulário Nova reserva com os dados padrão, mudando: {muda}.", REGISTRAR]


# id, RN, história, o que testar, passos, dados, resultado esperado, tipo, valor limite
CASOS = [
    ("CT01", "RN03", "H02", "Reservar com duração de 1 hora", reserva("Duração = 1"), "Duração: 1", ACEITA, CERTO,
     "Duração 1 (limite inferior)"),
    ("CT02", "RN03", "H02", "Reservar com duração de 4 horas", reserva("Duração = 4"), "Duração: 4", ACEITA, CERTO,
     "Duração 4 (limite superior)"),
    ("CT03", "RN03", "H02", "Reservar com duração de 0 hora", reserva("Duração = 0"), "Duração: 0", RECUSA, ERRO,
     "Duração 0 (abaixo do limite)"),
    ("CT04", "RN03", "H02", "Reservar com duração de 5 horas", reserva("Duração = 5"), "Duração: 5", RECUSA, ERRO,
     "Duração 5 (acima do limite)"),
    ("CT05", "RN05", "H02", "Reservar para 40 alunos", reserva("Alunos = 40"), "Alunos: 40", ACEITA, CERTO,
     "Alunos 40 (limite)"),
    ("CT06", "RN05", "H02", "Reservar para 41 alunos", reserva("Alunos = 41"), "Alunos: 41", RECUSA, ERRO,
     "Alunos 41 (acima do limite)"),
    ("CT07", "RN06", "H02", "Reservar o Lab 202 para 31 alunos", reserva("Laboratório = Lab 202 e Alunos = 31"),
     "Laboratório: Lab 202; Alunos: 31", RECUSA, ERRO, "Lab 202 com 31 alunos (acima de 30)"),
    ("CT08", "RN13", "H02", "Reservar no sábado das 10:00 às 13:00",
     reserva("Data = próximo sábado, Início = 10:00 e Duração = 3"), "Data: próximo sábado; Início: 10:00; Duração: 3",
     RECUSA, ERRO, "Sábado terminando às 13:00 (depois de 12:00)"),
    ("CT09", "RN08", "H03", "Cancelar uma reserva e reservar de novo o mesmo horário",
     [RESTAURAR, "Na lista, clicar em Cancelar na reserva do Prof. Danilo Rezende (Lab 101, 08:00 às 12:00).",
      "Preencher o formulário com os dados padrão, mudando: Laboratório = Lab 101, Data = a mesma da reserva "
      "cancelada, Início = 08:00, Duração = 4.", REGISTRAR],
     "Laboratório: Lab 101; Data: a da reserva cancelada; Início: 08:00; Duração: 4",
     "A nova reserva é registrada, porque o horário foi liberado.", CERTO, ""),
    ("CT10", "RN15", "H05", "Buscar uma reserva pelo nome da disciplina",
     [RESTAURAR, "Digitar Algoritmos no campo Buscar."], "Busca: Algoritmos",
     "A lista mostra a reserva de Algoritmos do Prof. Danilo Rezende.", CERTO, ""),
]

COMPLEMENTARES = [
    ("TC11", "RN01", "Reservar sem informar o professor", reserva("Professor = (vazio)"), "Professor: (vazio)", RECUSA, ERRO),
    ("TC12", "RN02", "Reservar com nome de professor de 2 letras", reserva("Professor = Jo"), "Professor: Jo", RECUSA, ERRO),
    ("TC13", "RN03", "Reservar com duração de 1,5 hora", reserva("Duração = 1,5"), "Duração: 1,5", RECUSA, ERRO),
    ("TC14", "RN04", "Reservar das 20:00 às 23:00", reserva("Início = 20:00 e Duração = 3"), "Início: 20:00; Duração: 3",
     RECUSA, ERRO),
    ("TC15", "RN04", "Reservar das 19:00 às 22:00 (limite)", reserva("Início = 19:00 e Duração = 3"),
     "Início: 19:00; Duração: 3", ACEITA, CERTO),
    ("TC16", "RN07", "Reservar o Lab 101 das 09:00 às 10:00 no dia da reserva do Prof. Danilo (08:00 às 12:00)",
     reserva("Laboratório = Lab 101, Data = a da reserva do Prof. Danilo, Início = 09:00 e Duração = 1"),
     "Laboratório: Lab 101; Início: 09:00; Duração: 1", RECUSA, ERRO),
    ("TC17", "RN09", "O Prof. Danilo reservar o Lab 102 das 09:00 às 10:00 no dia em que já está no Lab 101 das 08:00 às 12:00",
     reserva("Professor = Prof. Danilo Rezende, Laboratório = Lab 102, Data = a da reserva dele, Início = 09:00 e Duração = 1"),
     "Professor: Prof. Danilo Rezende; Laboratório: Lab 102; Início: 09:00; Duração: 1", RECUSA, ERRO),
    ("TC18", "RN10", "Reservar para hoje", reserva("Data = hoje e Início = 21:00 e Duração = 1"),
     "Data: hoje; Início: 21:00; Duração: 1", RECUSA, ERRO),
    ("TC19", "RN11", "Reservar para daqui a 31 dias", reserva("Data = daqui a 31 dias"), "Data: hoje + 31 dias", RECUSA, ERRO),
    ("TC20", "RN11", "Reservar para daqui a 30 dias (limite)", reserva("Data = daqui a 30 dias"), "Data: hoje + 30 dias",
     ACEITA, CERTO),
    ("TC21", "RN12", "Reservar em um domingo", reserva("Data = próximo domingo"), "Data: próximo domingo", RECUSA, ERRO),
    ("TC22", "RN13", "Reservar no sábado das 09:00 às 12:00 (limite)",
     reserva("Data = próximo sábado, Início = 09:00 e Duração = 3"), "Data: próximo sábado; Início: 09:00; Duração: 3",
     ACEITA, CERTO),
    ("TC23", "RN14", "Conferir a ordem das reservas de um mesmo dia",
     [RESTAURAR, "Olhar na lista as reservas do dia seguinte (Lab 101, Lab 102 e Lab 201)."], "Dados de exemplo",
     "As reservas do mesmo dia aparecem em ordem de horário de início.", CERTO),
    ("TC24", "RN15", "Buscar pelo professor em letras minúsculas", [RESTAURAR, "Digitar danilo no campo Buscar."],
     "Busca: danilo", "A lista mostra a reserva do Prof. Danilo Rezende.", CERTO),
    ("TC25", "RN16", "Conferir o painel Ocupação de amanhã com uma reserva cancelada",
     [RESTAURAR, "Olhar o painel Ocupação de amanhã (a reserva do Lab 201 amanhã está cancelada)."], "Dados de exemplo",
     "O Lab 201 aparece com 0 h.", CERTO),
    ("TC26", "RN17", "Conferir o contador de registros com uma reserva cancelada",
     [RESTAURAR, "Olhar o número ao lado de Registros (são 4 reservas, 1 delas cancelada)."], "Dados de exemplo",
     "O contador mostra (3).", CERTO),
    ("TC27", "RN18", "Excluir uma reserva", [RESTAURAR, "Clicar em Excluir na primeira reserva da lista."],
     "Dados de exemplo", "O sistema pede confirmação antes de excluir.", CERTO),
]

# Defeitos: nº, RN, teste que revelou, o que deveria acontecer, correção proposta.
# "O que aconteceu" vem do resultado obtido na execução.
DEFEITOS = [
    ("D01", "RN07", "TC16", "Recusar a reserva, porque o Lab 101 já está ocupado das 08:00 às 12:00.",
     "Recusar quando o início da nova reserva for antes do fim de outra e o fim for depois do início dela, no mesmo "
     "laboratório e dia, sem contar as canceladas."),
    ("D02", "RN08", "CT09", "Registrar a nova reserva, porque cancelar libera o horário.",
     "Ignorar as reservas canceladas na verificação de choque de horário."),
    ("D03", "RN15", "CT10", "Mostrar a reserva de Algoritmos.", "Incluir a disciplina nos campos procurados pela busca."),
    ("D04", "RN16", "TC25", "Mostrar Lab 201: 0 h, sem contar a reserva cancelada.",
     "Retirar as reservas canceladas antes de somar as horas do painel."),
    ("D05", "RN03", "TC13", "Recusar a reserva, porque a duração deve ser em horas inteiras.",
     "Aceitar só números inteiros no campo Duração e recusar valores com fração."),
    ("D06", "RN04", "TC14", "Recusar a reserva, porque ela terminaria às 23:00, depois de 22:00.",
     "Recusar quando início + duração passar de 22:00 (hoje o sistema só recusa depois de 23:00)."),
    ("D07", "RN05", "CT06", "Recusar a reserva, porque o máximo é 40 alunos.",
     "Recusar a partir de 41 alunos (hoje o sistema só recusa a partir de 42)."),
    ("D08", "RN06", "CT07", "Recusar a reserva, porque o Lab 202 tem 30 lugares.",
     "Verificar a capacidade do laboratório escolhido: no máximo 30 alunos no Lab 202."),
    ("D09", "RN09", "TC17", "Recusar a reserva, porque o professor já está em outro laboratório nesse horário.",
     "Recusar quando o mesmo professor tiver outra reserva ativa com horário sobreposto, em qualquer laboratório."),
    ("D10", "RN10", "TC18", "Recusar a reserva, porque é preciso reservar com 1 dia de antecedência.",
     "Aceitar só datas a partir de amanhã."),
    ("D11", "RN11", "TC19", "Recusar a reserva, porque o limite é de 30 dias à frente.",
     "Recusar datas depois de hoje + 30 dias."),
    ("D12", "RN12", "TC21", "Recusar a reserva, porque não há reservas aos domingos.", "Recusar datas que caiam em domingo."),
    ("D13", "RN13", "CT08", "Recusar a reserva, porque aos sábados as reservas terminam até 12:00.",
     "Aos sábados, recusar reservas que terminem depois de 12:00."),
    ("D14", "RN14", "TC23", "Mostrar as reservas do mesmo dia na ordem 08:00, 14:00 e 19:00.",
     "Ordenar a lista por data e, no mesmo dia, pelo horário de início."),
    ("D15", "RN17", "TC26", "Mostrar (3), sem contar a reserva cancelada.",
     "Contar só as reservas que não estão canceladas."),
]
