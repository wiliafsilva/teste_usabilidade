// Uso: node executar_testes.js <laboratorio-de-sistemas.html> <saida.json>   (requer: npm install jsdom@24.1.3)
// Executa os casos de teste no sistema real (Caso 15), pela interface: preenche o formulário,
// clica nos botões e lê a tela. Cada teste começa com os dados de exemplo (navegador limpo).
const fs = require("fs");
const { JSDOM, VirtualConsole } = require("jsdom");
const HTML = fs.readFileSync(process.argv[2], "utf8");

const pad = (n) => String(n).padStart(2, "0");
const iso = (d) => `${d.getFullYear()}-${pad(d.getMonth() + 1)}-${pad(d.getDate())}`;
const br = (s) => s.split("-").reverse().join("/");
const hoje = new Date(); hoje.setHours(12, 0, 0, 0);
const mais = (n) => { const d = new Date(hoje); d.setDate(d.getDate() + n); return d; };
const proximo = (dow, min = 1) => { for (let k = min; k < 60; k++) if (mais(k).getDay() === dow) return iso(mais(k)); };
const diaUtil = (min) => { for (let k = min; k < 60; k++) if (mais(k).getDay() >= 1 && mais(k).getDay() <= 5) return iso(mais(k)); };

function abrir() {
  const dom = new JSDOM(HTML, { runScripts: "dangerously", url: "http://localhost/#caso-15", pretendToBeVisual: true,
    virtualConsole: new VirtualConsole() });  // silencia "scrollTo não implementado"
  const w = dom.window;
  w.scrollTo = () => {};
  w.dispatchEvent(new w.HashChangeEvent("hashchange"));
  const $ = (s) => w.document.querySelector(s);
  const app = {
    w, $,
    preencher(r) {
      for (const [k, v] of Object.entries(r)) {
        const el = w.document.querySelector(`#form [name="${k}"]`);
        el.value = v;
      }
    },
    registrar(r) {
      app.preencher(r);
      $("#form").dispatchEvent(new w.Event("submit", { bubbles: true, cancelable: true }));
      const box = $("#errs");
      return box && !box.hidden ? [...box.querySelectorAll("span")].map((s) => s.textContent) : [];
    },
    linhas() {
      return [...w.document.querySelectorAll("tbody tr")].filter((tr) => !tr.querySelector(".empty")).map((tr) => {
        const td = [...tr.querySelectorAll("td")].map((t) => t.textContent.trim());
        return { lab: td[0], data: td[1], horario: td[2], professor: td[3], disciplina: td[4], alunos: td[5], situacao: td[6], tr };
      });
    },
    clicar(linha, texto) {
      const b = [...linha.tr.querySelectorAll("button")].find((x) => x.textContent.trim() === texto);
      if (!b) throw new Error(`botão ${texto} não encontrado`);
      b.click();
      return b;
    },
    buscar(q) {
      const i = w.document.querySelector('.search input');
      i.value = q;
      i.dispatchEvent(new w.Event("input", { bubbles: true }));
    },
    contador() { return $(".count").textContent.trim(); },
    painel() { return [...w.document.querySelectorAll(".extra li")].map((l) => l.textContent.trim()); },
  };
  return app;
}

const base = { professor: "Profa. Ana Souza", disciplina: "Estrutura de Dados", lab: "Lab 201",
  data: diaUtil(7), inicio: "10:00", duracao: "2", alunos: "30" };
const aceitou = (app, antes, erros) => erros.length === 0 && app.linhas().length === antes + 1;
const msg = (erros) => (erros.length ? `Mensagem: "${erros.join(" / ")}"` : "Nenhuma mensagem de erro.");

// cada teste: [id, rn, historia, titulo, dados, esperado, função que executa e devolve {passou, obtido}]
function reserva(dados, deveAceitar) {
  return () => {
    const app = abrir(); const antes = app.linhas().length;
    const erros = app.registrar({ ...base, ...dados });
    const ok = aceitou(app, antes, erros);
    return { passou: ok === deveAceitar, obtido: ok ? `Reserva registrada. ${msg(erros)}` : `Reserva recusada. ${msg(erros)}` };
  };
}
const sab = proximo(6, 1), dom_ = proximo(0, 1);
const amanhaDanilo = (app) => app.linhas().find((l) => l.professor.includes("Danilo"));
const isoDe = (txt) => { const [d, m, a] = txt.slice(0, 10).split("/"); return `${a}-${m}-${d}`; };

const CASOS = [
  ["CT01", "RN03", "H02", "Reservar com duração de 1 hora (limite inferior)", { duracao: "1" }, "Reserva registrada", reserva({ duracao: "1" }, true)],
  ["CT02", "RN03", "H02", "Reservar com duração de 4 horas (limite superior)", { duracao: "4" }, "Reserva registrada", reserva({ duracao: "4" }, true)],
  ["CT03", "RN03", "H02", "Reservar com duração de 0 hora (abaixo do limite)", { duracao: "0" }, "Recusar com mensagem de erro", reserva({ duracao: "0" }, false)],
  ["CT04", "RN03", "H02", "Reservar com duração de 5 horas (acima do limite)", { duracao: "5" }, "Recusar com mensagem de erro", reserva({ duracao: "5" }, false)],
  ["CT05", "RN05", "H02", "Reservar para 40 alunos (limite máximo)", { alunos: "40" }, "Reserva registrada", reserva({ alunos: "40" }, true)],
  ["CT06", "RN05", "H02", "Reservar para 41 alunos (acima do limite)", { alunos: "41" }, "Recusar com mensagem de erro", reserva({ alunos: "41" }, false)],
  ["CT07", "RN06", "H02", "Reservar o Lab 202 para 31 alunos (acima da capacidade)", { lab: "Lab 202", alunos: "31" }, "Recusar com mensagem de erro", reserva({ lab: "Lab 202", alunos: "31" }, false)],
  ["CT08", "RN13", "H02", "Reservar no sábado das 10:00 às 13:00", { data: sab, inicio: "10:00", duracao: "3" }, "Recusar com mensagem de erro", reserva({ data: sab, inicio: "10:00", duracao: "3" }, false)],
  ["CT09", "RN08", "H03", "Cancelar uma reserva e reservar de novo o mesmo horário",
    { acao: "Cancelar a reserva do Prof. Danilo (Lab 101, 08:00) e registrar outra no mesmo laboratório, data e horário" },
    "A segunda reserva é registrada", () => {
      const app = abrir(); const d = amanhaDanilo(app);
      app.clicar(d, "Cancelar");
      const antes = app.linhas().length;
      const erros = app.registrar({ ...base, lab: "Lab 101", data: isoDe(d.data), inicio: "08:00", duracao: "4", alunos: "30" });
      const ok = aceitou(app, antes, erros);
      return { passou: ok, obtido: ok ? "Reserva registrada." : `Reserva recusada. ${msg(erros)}` };
    }],
  ["CT10", "RN15", "H05", "Buscar uma reserva pelo nome da disciplina", { busca: "Algoritmos" },
    "A lista mostra a reserva de Algoritmos do Prof. Danilo", () => {
      const app = abrir(); app.buscar("Algoritmos");
      const l = app.linhas();
      const ok = l.some((x) => x.disciplina === "Algoritmos");
      return { passou: ok, obtido: ok ? `A lista mostra ${l.length} reserva(s), incluindo a de Algoritmos.` : `A lista ficou vazia: "${app.$("tbody").textContent.trim()}"` };
    }],
];

const COMPLEMENTARES = [
  ["TC11", "RN01", "Reservar sem informar o professor", { professor: "" }, "Recusar com mensagem de erro", reserva({ professor: "" }, false)],
  ["TC12", "RN02", "Reservar com nome de professor de 2 letras", { professor: "Jo" }, "Recusar com mensagem de erro", reserva({ professor: "Jo" }, false)],
  ["TC13", "RN03", "Reservar com duração de 1,5 hora (não inteira)", { duracao: "1.5" }, "Recusar com mensagem de erro", reserva({ duracao: "1.5" }, false)],
  ["TC14", "RN04", "Reservar das 20:00 às 23:00", { inicio: "20:00", duracao: "3" }, "Recusar com mensagem de erro", reserva({ inicio: "20:00", duracao: "3" }, false)],
  ["TC15", "RN04", "Reservar das 19:00 às 22:00 (limite)", { inicio: "19:00", duracao: "3" }, "Reserva registrada", reserva({ inicio: "19:00", duracao: "3" }, true)],
  ["TC16", "RN07", "Reservar o Lab 101 das 09:00 às 10:00 no dia da reserva do Prof. Danilo (08:00 às 12:00)",
    { lab: "Lab 101", inicio: "09:00", duracao: "1" }, "Recusar com mensagem de erro", () => {
      const app = abrir(); const d = amanhaDanilo(app); const antes = app.linhas().length;
      const erros = app.registrar({ ...base, lab: "Lab 101", data: isoDe(d.data), inicio: "09:00", duracao: "1" });
      const ok = aceitou(app, antes, erros);
      return { passou: !ok, obtido: ok ? "Reserva registrada, com horário sobreposto." : `Reserva recusada. ${msg(erros)}` };
    }],
  ["TC17", "RN09", "O Prof. Danilo reservar o Lab 102 das 09:00 às 10:00 no mesmo dia em que já está no Lab 101 das 08:00 às 12:00",
    { professor: "Prof. Danilo Rezende", lab: "Lab 102", inicio: "09:00", duracao: "1" }, "Recusar com mensagem de erro", () => {
      const app = abrir(); const d = amanhaDanilo(app); const antes = app.linhas().length;
      const erros = app.registrar({ ...base, professor: "Prof. Danilo Rezende", lab: "Lab 102", data: isoDe(d.data), inicio: "09:00", duracao: "1" });
      const ok = aceitou(app, antes, erros);
      return { passou: !ok, obtido: ok ? "Reserva registrada: o professor ficou em dois laboratórios ao mesmo tempo." : `Reserva recusada. ${msg(erros)}` };
    }],
  ["TC18", "RN10", "Reservar para hoje", { data: iso(hoje) }, "Recusar com mensagem de erro", reserva({ data: iso(hoje), inicio: "21:00", duracao: "1" }, false)],
  ["TC19", "RN11", "Reservar para daqui a 31 dias", { data: iso(mais(31)) }, "Recusar com mensagem de erro", reserva({ data: iso(mais(31)) }, false)],
  ["TC20", "RN11", "Reservar para daqui a 30 dias (limite)", { data: iso(mais(30)) }, "Reserva registrada", reserva({ data: iso(mais(30)) }, true)],
  ["TC21", "RN12", "Reservar em um domingo", { data: dom_ }, "Recusar com mensagem de erro", reserva({ data: dom_ }, false)],
  ["TC22", "RN13", "Reservar no sábado das 09:00 às 12:00 (limite)", { data: sab, inicio: "09:00", duracao: "3" }, "Reserva registrada", reserva({ data: sab, inicio: "09:00", duracao: "3" }, true)],
  ["TC23", "RN14", "Conferir a ordem das reservas de um mesmo dia", {}, "Reservas do mesmo dia em ordem de horário de início", () => {
      const app = abrir(); const d = amanhaDanilo(app).data;
      const doDia = app.linhas().filter((l) => l.data === d).map((l) => l.horario.slice(0, 5));
      const ok = doDia.every((h, k) => k === 0 || doDia[k - 1] <= h);
      return { passou: ok, obtido: `Ordem exibida no dia ${d.slice(0, 10)}: ${doDia.join(", ")}.` };
    }],
  ["TC24", "RN15", "Buscar pelo professor em minúsculas", { busca: "danilo" }, "A lista mostra a reserva do Prof. Danilo", () => {
      const app = abrir(); app.buscar("danilo"); const l = app.linhas();
      const ok = l.some((x) => x.professor.includes("Danilo"));
      return { passou: ok, obtido: ok ? "A lista mostra a reserva do Prof. Danilo." : "A lista ficou vazia." };
    }],
  ["TC25", "RN16", "Conferir o painel Ocupação de amanhã com uma reserva cancelada", {}, "Lab 201 com 0 h (a única reserva dele amanhã está cancelada)", () => {
      const app = abrir(); const p = app.painel(); const l201 = p.find((x) => x.startsWith("Lab 201"));
      return { passou: /: 0 h$/.test(l201), obtido: `O painel mostra "${l201}".` };
    }],
  ["TC26", "RN17", "Conferir o contador de registros com uma reserva cancelada", {}, "Contador (3): 4 reservas, 1 cancelada", () => {
      const app = abrir(); const c = app.contador();
      return { passou: c === "(3)", obtido: `O contador mostra ${c} com 4 reservas, sendo 1 cancelada.` };
    }],
  ["TC27", "RN18", "Excluir uma reserva", {}, "O sistema pede confirmação antes de excluir", () => {
      const app = abrir(); const antes = app.linhas().length; const b = app.clicar(app.linhas()[0], "Excluir");
      const ok = app.linhas().length === antes && b.textContent.trim() === "Confirmar exclusão";
      return { passou: ok, obtido: ok ? 'O botão mudou para "Confirmar exclusão" e nada foi excluído.' : "A reserva foi excluída sem confirmação." };
    }],
];

const fmt = (d) => Object.entries(d).map(([k, v]) => `${k}: ${/^\d{4}-\d\d-\d\d$/.test(v) ? br(v) : v}`).join("; ");
const out = { hoje: iso(hoje), base, casos: [], complementares: [] };
for (const [id, rn, h, titulo, dados, esperado, f] of CASOS) {
  const r = f(); out.casos.push({ id, rn, historia: h, titulo, dados: fmt(dados), esperado, ...r });
}
for (const [id, rn, titulo, dados, esperado, f] of COMPLEMENTARES) {
  const r = f(); out.complementares.push({ id, rn, titulo, dados: fmt(dados), esperado, ...r });
}
fs.writeFileSync(process.argv[3], JSON.stringify(out, null, 1));
for (const t of [...out.casos, ...out.complementares]) console.log(`${t.passou ? "PASSOU" : "FALHOU"} ${t.id} ${t.rn} ${t.titulo} -> ${t.obtido}`);
