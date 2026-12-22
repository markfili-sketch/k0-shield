/* One participant, one group. Nothing is sent: the answers leave only as a file saved by hand. */
const main = document.getElementById("main"), random = n => crypto.getRandomValues(new Uint32Array(1))[0] % n;
const shuffle = list => { const out = [...list]; for (let i = out.length - 1; i > 0; i--) { const j = random(i + 1); [out[i], out[j]] = [out[j], out[i]]; } return out; };
const fill = (text, values) => text.replace(/\{(\w+)\}/g, (_, name) => values[name]);
const el = (tag, props = {}, ...children) => { const e = Object.assign(document.createElement(tag), props); e.append(...children); return e; };
const forced = /^#[AB]$/.test(location.hash) ? location.hash[1] : null;
let lang = navigator.language.startsWith("it") ? "it" : "en", place = -1, since = 0;
const result = { version: 1, participant: "person", group: forced || "AB"[random(2)], language: lang, answers: [] };
const order = shuffle(DATA.cases);
const options = Object.fromEntries(["origins", "action", "proof"].map(q => [q, shuffle(Object.keys(DATA.text.en.questions[q].options))]));

function panel(p, t) {
  const first = p.contact.length === 2 ? fill(t.contact2, { a: p.contact[0], b: p.contact[1] }) : fill(t.contact1, { a: p.contact[0] });
  const lines = [fill(t.panelN, { n: p.N }), fill(t.panelU, { u: p.U, low: p.low, high: p.high }), fill(t.panelTraced, { share: p.traced }), first, t.panelNote];
  return el("aside", { className: "panel" }, el("strong", { textContent: t.panelTitle }), el("ul", {}, ...lines.map(x => el("li", { textContent: x }))));
}

function choice(name, title, pairs, row = false) {
  return el("fieldset", { className: row ? "row" : "" }, el("legend", { textContent: title }), ...pairs.map(([key, label]) =>
    el("label", {}, el("input", { type: "radio", name, value: key, required: true }), label)));
}

/* Our own message: the bubble of some browsers swallows the next click. */
function complain(form, text) {
  form.querySelector(".problem").textContent = text;
  form.querySelector(":invalid:not(fieldset)").focus();
}

function showCase(c, t) {
  const came = r => r.parent === null ? (r.source ? fill(t.source, { name: r.source }) : t.direct) : r.parent === "unknown" ? t.lost : fill(t.copy, { id: r.parent });
  const rows = c.records.map(r => el("tr", {}, ...["#" + r.id, r.time, r.group, came(r)].map(x => el("td", { textContent: x }))));
  const form = el("form", { noValidate: true },
    el("p", { className: "soft", textContent: `${t.case} ${place + 1} ${t.of} ${order.length}` }), el("h1", { textContent: c.claim[lang] }),
    el("table", {}, el("thead", {}, el("tr", {}, ...[t.id, t.time, t.group, t.came].map(x => el("th", { textContent: x })))), el("tbody", {}, ...rows)));
  form.append(el("p", { className: "soft", textContent: t.task }));
  if (result.group === "B") form.append(panel(c.panel, t));
  for (const q of ["origins", "action", "proof"]) form.append(choice(q, t.questions[q].ask, options[q].map(k => [k, t.questions[q].options[k]])));
  form.append(choice("sure", t.sure, ["1", "2", "3", "4", "5"].map(x => [x, x]), true), el("p", { className: "problem", role: "alert" }), el("button", { textContent: t.next }));
  form.addEventListener("submit", event => {
    event.preventDefault();
    if (!form.checkValidity()) { complain(form, t.missing); return; }
    const given = Object.fromEntries(new FormData(form));
    result.answers.push({ case: c.id, origins: given.origins, action: given.action, proof: given.proof, sure: +given.sure, seconds: Math.round((performance.now() - since) / 1000) });
    place++; show();
  });
  return [form];
}

function start(t) {
  const agree = el("input", { type: "checkbox", required: true });
  const form = el("form", { noValidate: true }, el("label", { className: "check" }, agree, t.adult), el("p", { className: "problem", role: "alert" }), el("button", { textContent: t.start }));
  form.addEventListener("submit", event => { event.preventDefault(); if (!agree.checked) { complain(form, t.adult); return; } result.language = lang; place = 0; show(); });
  return [el("h1", { textContent: t.title }), ...[t.intro, t.task, t.consent].map(x => el("p", { textContent: x })), form];
}

function end(t) {
  const note = el("textarea", { rows: 3, id: "note" }), save = el("button", { textContent: t.save, id: "save" });
  save.addEventListener("click", () => {
    const url = URL.createObjectURL(new Blob([JSON.stringify({ ...result, note: note.value }, null, 1)], { type: "application/json" }));
    el("a", { href: url, download: `answers-${result.group}-${random(1e9)}.json` }).click();
    setTimeout(() => URL.revokeObjectURL(url), 1000);
  });
  return [el("h1", { textContent: t.last }), el("label", {}, el("b", { textContent: t.hard }), note), el("p", { textContent: t.done }), save, el("p", { className: "soft", textContent: t.explain })];
}

function show() {
  const t = DATA.text[lang];
  document.documentElement.lang = lang; document.title = t.title;
  document.querySelector("nav").hidden = place >= 0;
  for (const b of document.querySelectorAll("[data-lang]")) b.setAttribute("aria-pressed", b.dataset.lang === lang);
  main.replaceChildren(...(place < 0 ? start(t) : place < order.length ? showCase(order[place], t) : end(t)));
  scrollTo(0, 0); main.focus({ preventScroll: true }); since = performance.now();
}
for (const b of document.querySelectorAll("[data-lang]")) b.addEventListener("click", () => { lang = b.dataset.lang; show(); });
show();
