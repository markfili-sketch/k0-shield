"use strict";
const TEXT = {
  en: {
    title: "One hundred repetitions or ten confirmations?",
    intro: "A warning reaches you from every side. Did many people see the problem themselves, or did one message travel around? The number of reports cannot tell you. Their origins can.",
    example: "Example", cyber: "Suspicious email", information: "News in communities",
    reports: "Reports", origins: "Direct sources on the right", lost: "Origins nobody recorded",
    left: "One source, repeated", right: n => `${n} direct sources`,
    leftNote: { cyber: "One person received the email. Everybody else forwards the warning.", information: "One person saw the event. Everybody else repeats the post." },
    rightNote: { cyber: "Each of these people received the email. The others forward.", information: "Each of these people saw the event. The others repeat." },
    legend: ["Direct source", "Repeats someone", "Origin unknown"], time: "minutes",
    measure: "Measure", value: "Value", state: "State",
    names: { N: "Reports (N)", U: "Known origins (U)", range: "True number of origins", traced: "Reports with known origin", H_G: "Spread over groups (H_G)", H_S: "Variety of origins (H_S)", V: "New origins per minute (V)", C: "Confidence in the links (C)" },
    states: { observed: "observed", derived: "calculated", estimated: "estimated", missing: "missing" },
    bits: "bits", between: (a, b) => a === b ? `${a}` : `${a} to ${b}`,
    same: (n, h) => `Both sides have ${n} reports and the same spread over groups (${h}).`,
    gap: (a, b) => `Known origins: ${a} on the left, ${b} on the right.`,
    gone: "With no recorded origins the two sides look the same. The honest answer is “we do not know”.",
    caution: "Independent does not mean true. A harmless newsletter can also have a hundred direct receivers.",
    netTitle: "Who should check the origins?",
    netIntro: "200 people in four groups. A person shares after hearing the message from two contacts. Checkers also ask for two different origins. Five people start.",
    ties: "Ties between groups", from: "Origins behind the five starters", checking: "People who check", place: "Who checks",
    places: { random: "Random people", bridges: "Bridges first" }, step: "Step", back: "Previous step", next: "Next step", play: "Go to the end",
    netLegend: ["Starter", "Shares", "Checker, does not share", "Does not share"],
    result: (t, a, b) => `Step ${t}: ${a} of 200 people share, ${b} of 150 outside the first group.`,
    lessons: {
      1: "One origin: checkers never pass it on. Move the slider to see how many are needed.",
      2: "Two origins are enough to pass the check. Inventing a second source defeats most of the defence.",
      5: "Five different origins: checkers change nothing. In this model, checking costs nothing when the sources really are different."
    },
    lessonNote: "One network and one start. The averages over 1,000 networks are in the paper.",
    promptTitle: "A careful question for an external assistant",
    promptIntro: "Paste a text. The page adds the measures of the right-hand side above and marks the text as untrusted. Nothing is sent: you copy it and decide where to use it. This lowers the risk of hidden instructions but does not remove it.",
    paste: "Text to examine", copy: "Copy the prompt", copied: "Copied", select: "Press Ctrl+C to copy",
    limits: "What this page does not show",
    limitList: ["All data are invented.", "Nobody has tested whether these measures help real people. We claim no protection.", "Real chains are hard to rebuild. Copies that look original are more dangerous than missing origins.", "The page never judges truth, intent or people."],
    offline: "Works without internet. Nothing you type leaves this page."
  },
  it: {
    title: "Cento ripetizioni o dieci conferme?",
    intro: "Un avviso ti arriva da ogni parte. Molte persone hanno visto il problema di persona, o un solo messaggio ha fatto il giro? Il numero di segnalazioni non può dirtelo. Le origini sì.",
    example: "Esempio", cyber: "Email sospetta", information: "Notizia nelle comunità",
    reports: "Segnalazioni", origins: "Fonti dirette a destra", lost: "Origini che nessuno ha registrato",
    left: "Una fonte, ripetuta", right: n => `${n} fonti dirette`,
    leftNote: { cyber: "Una persona ha ricevuto l’email. Tutti gli altri inoltrano l’avviso.", information: "Una persona ha visto il fatto. Tutti gli altri ripetono il messaggio." },
    rightNote: { cyber: "Ognuna di queste persone ha ricevuto l’email. Le altre inoltrano.", information: "Ognuna di queste persone ha visto il fatto. Le altre ripetono." },
    legend: ["Fonte diretta", "Ripete qualcuno", "Origine ignota"], time: "minuti",
    measure: "Misura", value: "Valore", state: "Stato",
    names: { N: "Segnalazioni (N)", U: "Origini note (U)", range: "Numero vero di origini", traced: "Segnalazioni con origine nota", H_G: "Distribuzione fra gruppi (H_G)", H_S: "Varietà delle origini (H_S)", V: "Nuove origini al minuto (V)", C: "Fiducia nei collegamenti (C)" },
    states: { observed: "osservato", derived: "calcolato", estimated: "stimato", missing: "mancante" },
    bits: "bit", between: (a, b) => a === b ? `${a}` : `da ${a} a ${b}`,
    same: (n, h) => `I due lati hanno ${n} segnalazioni e la stessa distribuzione fra gruppi (${h}).`,
    gap: (a, b) => `Origini note: ${a} a sinistra, ${b} a destra.`,
    gone: "Senza origini registrate i due lati sembrano uguali. La risposta onesta è «non lo sappiamo».",
    caution: "Indipendente non vuol dire vero. Anche una newsletter innocua può avere cento destinatari diretti.",
    netTitle: "Chi deve controllare le origini?",
    netIntro: "200 persone in quattro gruppi. Una persona condivide dopo aver sentito il messaggio da due contatti. Chi controlla chiede anche due origini diverse. Cominciano in cinque.",
    ties: "Legami fra gruppi", from: "Origini dietro ai cinque iniziali", checking: "Persone che controllano", place: "Chi controlla",
    places: { random: "Persone a caso", bridges: "Prima i ponti" }, step: "Passo", back: "Passo precedente", next: "Passo successivo", play: "Vai alla fine",
    netLegend: ["Iniziale", "Condivide", "Controlla, non condivide", "Non condivide"],
    result: (t, a, b) => `Passo ${t}: condividono ${a} persone su 200, ${b} su 150 fuori dal primo gruppo.`,
    lessons: {
      1: "Una sola origine: chi controlla non la fa passare. Muovi il cursore per vedere quante persone servono.",
      2: "Due origini bastano per superare il controllo. Chi inventa una seconda fonte annulla quasi tutta la difesa.",
      5: "Cinque origini diverse: chi controlla non cambia nulla. In questo modello controllare non costa niente, se le fonti sono davvero diverse."
    },
    lessonNote: "Una rete e una partenza. Le medie su 1.000 reti sono nell’articolo.",
    promptTitle: "Una domanda prudente per un assistente esterno",
    promptIntro: "Incolla un testo. La pagina aggiunge le misure del lato destro qui sopra e segna il testo come non affidabile. Non viene inviato nulla: copi tu e decidi dove usarlo. Il rischio di istruzioni nascoste diminuisce, ma non sparisce. Il testo da copiare è in inglese.",
    paste: "Testo da esaminare", copy: "Copia il prompt", copied: "Copiato", select: "Premi Ctrl+C per copiare",
    limits: "Che cosa questa pagina non mostra",
    limitList: ["Tutti i dati sono inventati.", "Nessuno ha provato se queste misure aiutano persone reali. Non promettiamo protezione.", "Ricostruire le catene vere è difficile. Le copie che sembrano originali sono più pericolose delle origini mancanti.", "La pagina non giudica mai verità, intenzioni o persone."],
    offline: "Funziona senza internet. Ciò che scrivi non esce da questa pagina."
  }
};
const GROUPS = {
  cyber: { en: ["Accounts", "Sales", "Support", "Warehouse"], it: ["Contabilità", "Vendite", "Assistenza", "Magazzino"] },
  information: { en: ["Forum", "Group chat", "Neighbours", "School"], it: ["Forum", "Chat", "Vicini", "Scuola"] }
};
const $ = id => document.getElementById(id), svgNS = "http://www.w3.org/2000/svg";
let lang = "en", step = 0, times = [], streams = [], right = null;

function node(name, attributes, text) {
  const e = document.createElementNS(svgNS, name);
  for (const k in attributes) e.setAttribute(k, attributes[k]);
  if (text !== undefined) e.textContent = text;
  return e;
}
const number = (v, digits) => v.toLocaleString(lang, { minimumFractionDigits: digits, maximumFractionDigits: digits });

function drawStream(svg, events, label) {
  const groups = [0, 1, 2, 3], W = 480, H = 236, left = 86, x = t => left + (W - left - 12) * t / 60;
  const place = new Map(), names = GROUPS[$("example").value][lang];
  svg.replaceChildren(node("title", {}, label));
  groups.forEach(g => {
    const y = 28 + 50 * g;
    svg.append(node("line", { x1: left, x2: W - 6, y1: y, y2: y, class: "lane" }), node("text", { x: left - 10, y: y + 4, "text-anchor": "end" }, names[g]));
  });
  for (const t of [0, 20, 40, 60]) svg.append(node("text", { x: x(t), y: H - 12, "text-anchor": "middle", class: "soft" }, t === 60 ? `60 ${TEXT[lang].time}` : t));
  svg.lastChild.setAttribute("text-anchor", "end");
  events.forEach((e, i) => place.set(e.id, [x(e.time), 28 + 50 * e.group + ((i * 7) % 5 - 2) * 5]));
  for (const e of events) if (e.parent && e.parent !== UNKNOWN) {
    const [a, b] = place.get(e.parent), [c, d] = place.get(e.id);
    svg.append(node("path", { d: `M${a} ${b}Q${(a + c) / 2 + (b - d) / 6} ${(b + d) / 2} ${c} ${d}`, class: "link" }));
  }
  for (const e of events) {
    const [a, b] = place.get(e.id);
    svg.append(e.parent === null ? node("circle", { cx: a, cy: b, r: 6, class: "source" })
      : node("circle", { cx: a, cy: b, r: 3.2, class: e.parent === UNKNOWN ? "open" : "copy" }));
  }
}

function fillTable(body, m) {
  const t = TEXT[lang], missing = "–";
  const show = {
    N: v => v, U: v => v, traced: v => number(100 * v, 0) + "%", H_G: v => number(v, 2),
    H_S: v => `${number(v, 2)} ${t.bits}`, V: v => number(v[0], 2), C: v => number(v, 2)
  };
  const rows = [["N", m.N], ["U", m.U], ["range", null], ["traced", m.traced], ["H_G", m.H_G], ["H_S", m.H_S], ["V", m.V], ["C", m.C]];
  body.replaceChildren(...rows.map(([key, v]) => {
    const row = document.createElement("tr"), head = document.createElement("th");
    head.scope = "row"; head.textContent = t.names[key]; row.append(head);
    const text = key === "range" ? t.between(m.U_low.value, m.U_high.value) : v.value === null ? missing : show[key](v.value);
    for (const cell of [text, t.states[key === "range" ? "derived" : v.state]]) row.append(Object.assign(document.createElement("td"), { textContent: cell }));
    if (key === "U" || key === "range") row.className = "key";
    return row;
  }));
}

function updateStreams() {
  const t = TEXT[lang], n = +$("reports").value, slider = $("origins"), kind = $("example").value;
  slider.max = n;
  const origins = +slider.value, lost = +$("lost").value;
  $("reportsOut").textContent = n; $("originsOut").textContent = origins; $("lostOut").textContent = lost + "%";
  streams = twoStreams(n, origins, lost / 100, [0, 1, 2, 3]);
  const [a, b] = streams.map(s => measure(s, [0, 1, 2, 3], 30, 61, [0, 30])), whole = streams.map(s => measure(s, [0, 1, 2, 3], 0, 61));
  whole[0].V = a.V; whole[1].V = b.V; right = whole[1];
  $("rightTitle").textContent = t.right(origins);
  $("leftNote").textContent = t.leftNote[kind]; $("rightNote").textContent = t.rightNote[kind];
  drawStream($("leftPlot"), streams[0], t.left); drawStream($("rightPlot"), streams[1], t.right(origins));
  fillTable($("leftTable"), whole[0]); fillTable($("rightTable"), whole[1]);
  $("compare").textContent = `${t.same(n, number(whole[0].H_G.value, 2))} ${lost === 100 ? t.gone : t.gap(whole[0].U.value, whole[1].U.value)}`;
  updatePrompt();
}

function checkersOf(net) {
  const order = $("place").value === "bridges" ? net.bridges : net.random;
  return new Set(order.slice(0, 2 * $("checking").value));
}

function updateNetwork(reset) {
  const t = TEXT[lang], net = DATA.nets[$("ties").value], count = +$("from").value;
  const origins = {}; net.starters.forEach((s, i) => { origins[s] = i % count; });
  const checkers = checkersOf(net);
  times = spread(links(200, net.edges), net.starters, 2, origins, checkers);
  const last = Math.max(...times);
  if (reset) step = last;
  step = Math.max(0, Math.min(step, last));
  $("checkingOut").textContent = $("checking").value + "%"; $("step").max = last; $("step").value = step; $("stepOut").textContent = `${step} / ${last}`;
  $("back").disabled = step === 0; $("next").disabled = $("play").disabled = step === last;
  const on = times.map(x => x >= 0 && x <= step), all = on.filter(Boolean).length;
  $("result").textContent = t.result(step, all, all - on.slice(0, 50).filter(Boolean).length);
  $("lesson").textContent = t.lessons[count];
  drawNetwork(net, on, checkers);
}

function drawNetwork(net, on, checkers) {
  const canvas = $("net"), c = canvas.getContext("2d"), css = getComputedStyle(document.body), colour = n => css.getPropertyValue(n).trim();
  const scale = window.devicePixelRatio || 1, W = 640, H = 600;
  if (canvas.width !== W * scale) { canvas.width = W * scale; canvas.height = H * scale; }
  c.setTransform(scale, 0, 0, scale, 0, 0); c.clearRect(0, 0, W, H);
  const at = i => {
    const g = i / 50 | 0, a = 2 * Math.PI * (i % 50) / 50 - Math.PI / 2;
    return [170 + 300 * (g % 2) + 122 * Math.cos(a), 150 + 300 * (g >> 1) + 122 * Math.sin(a)];
  };
  c.lineWidth = 0.7;
  for (const live of [false, true]) {
    c.strokeStyle = colour(live ? "--accent" : "--line"); c.globalAlpha = live ? 0.35 : 0.5; c.beginPath();
    for (const [i, j] of net.edges) if ((on[i] && on[j]) === live) { c.moveTo(...at(i)); c.lineTo(...at(j)); }
    c.stroke();
  }
  c.globalAlpha = 1;
  const starters = new Set(net.starters);
  for (let i = 0; i < 200; i++) {
    const [x, y] = at(i); c.beginPath();
    if (starters.has(i)) c.rect(x - 7, y - 7, 14, 14);
    else if (checkers.has(i) && !on[i]) { c.moveTo(x, y - 7); c.lineTo(x + 7, y); c.lineTo(x, y + 7); c.lineTo(x - 7, y); c.closePath(); }
    else c.arc(x, y, 5, 0, 7);
    c.fillStyle = colour(starters.has(i) ? "--ink" : on[i] ? "--accent" : checkers.has(i) ? "--warm" : "--paper"); c.fill();
    c.lineWidth = 1.4; c.strokeStyle = colour(on[i] ? "--accent" : checkers.has(i) ? "--warm" : "--soft"); c.stroke();
  }
  c.fillStyle = colour("--ink"); c.textAlign = "center"; c.font = "600 22px system-ui, sans-serif";
  for (let g = 0; g < 4; g++) c.fillText(`${"ABCD"[g]} ${on.slice(50 * g, 50 * g + 50).filter(Boolean).length}/50`, 170 + 300 * (g % 2), 158 + 300 * (g >> 1));
  canvas.setAttribute("aria-label", $("result").textContent);
}

function promptText(text) {
  const show = v => v.value === null ? "missing" : `${(Array.isArray(v.value) ? v.value : [v.value]).map(x => +x.toPrecision(3)).join(", ")} [${v.state}]`;
  let mark = 1;
  while (new RegExp(`K0-DATA-${mark}(?!\\d)`).test(text)) mark++;
  const signals = DATA.names.map(([key, label]) => `${label}: ${show(right[key])}`).join("\n");
  const parts = { domain: $("example").value, signals, mark: `K0-DATA-${mark}`, text: text.trim() || "(none)" };
  return DATA.template.replace(/\{(domain|signals|mark|text)\}/g, (_, name) => parts[name]);
}
function updatePrompt() { $("prompt").value = promptText($("paste").value); $("copy").textContent = TEXT[lang].copy; }

function translate() {
  const t = TEXT[lang];
  document.documentElement.lang = lang; document.title = `K0 Shield | ${t.title}`;
  document.querySelectorAll("[data-t]").forEach(e => { e.textContent = t[e.dataset.t]; });
  for (const o of $("example").options) o.textContent = t[o.value];
  for (const o of $("place").options) o.textContent = t.places[o.value];
  document.querySelectorAll("#legend .item > span").forEach((e, i) => { e.textContent = t.legend[i]; });
  document.querySelectorAll("#netLegend .item > span").forEach((e, i) => { e.textContent = t.netLegend[i]; });
  $("limitList").replaceChildren(...t.limitList.map(x => Object.assign(document.createElement("li"), { textContent: x })));
  $("back").setAttribute("aria-label", t.back); $("next").setAttribute("aria-label", t.next);
  for (const b of document.querySelectorAll("[data-lang]")) b.setAttribute("aria-pressed", b.dataset.lang === lang);
  updateStreams(); updateNetwork(false);
}

for (const id of ["example", "reports", "origins", "lost"]) $(id).addEventListener("input", updateStreams);
for (const id of ["ties", "from", "checking", "place"]) $(id).addEventListener("input", () => updateNetwork(true));
$("step").addEventListener("input", () => { step = +$("step").value; updateNetwork(false); });
$("back").addEventListener("click", () => { step--; updateNetwork(false); });
$("next").addEventListener("click", () => { step++; updateNetwork(false); });
$("play").addEventListener("click", () => updateNetwork(true));
$("paste").addEventListener("input", updatePrompt);
$("copy").addEventListener("click", async () => {
  const t = TEXT[lang];
  $("prompt").select();
  try { await navigator.clipboard.writeText($("prompt").value); $("copy").textContent = t.copied; }
  catch { $("copy").textContent = t.select; }
});
for (const b of document.querySelectorAll("[data-lang]")) b.addEventListener("click", () => { lang = b.dataset.lang; translate(); });
matchMedia("(prefers-color-scheme: dark)").addEventListener("change", () => updateNetwork(false));
if ((navigator.language || "").toLowerCase().startsWith("it")) lang = "it";
updateNetwork(true); translate();
