/* Same definitions as src/k0shield. No network access. Checked against Python by demo/test. */
"use strict";
const UNKNOWN = "unknown";

function entropy(counts) {
  const live = counts.filter(c => c > 0), total = live.reduce((a, b) => a + b, 0);
  return Math.max(0, -live.reduce((s, c) => s + c / total * Math.log2(c / total), 0));
}

/* events: {id, time, group, parent}. Windows are [start, end). Returns {value, state}. */
function measure(events, groups, start, end, previous) {
  const byId = new Map(events.map(e => [e.id, e])), tops = new Map();
  const top = event => {
    const path = [];
    let e = event, found;
    while (!found) {
      path.push(e.id);
      if (tops.has(e.id)) found = tops.get(e.id);
      else if (e.parent === null) found = { known: true, name: e.id };
      else if (e.parent === UNKNOWN) found = { known: false, name: e.id };
      else if (!byId.has(e.parent)) found = { known: false, name: e.parent };
      else e = byId.get(e.parent);
    }
    for (const id of path) tops.set(id, found);
    return found;
  };
  const look = (a, b) => {
    const inside = events.filter(e => e.time >= a && e.time < b), known = new Map(), open = new Set();
    for (const e of inside) {
      const t = top(e);
      if (t.known) known.set(t.name, (known.get(t.name) || 0) + 1); else open.add(t.name);
    }
    return { inside, known, open, active: new Set(inside.map(e => e.group)).size };
  };
  const now = look(start, end), n = now.inside.length;
  const none = { value: null, state: "missing" }, state = now.open.size ? "estimated" : "derived";
  const traced = [...now.known.values()].reduce((a, b) => a + b, 0);
  const out = {
    N: { value: n, state: "observed" },
    U: { value: now.known.size, state: n ? state : "derived" },
    U_low: { value: Math.max(now.known.size, Math.min(n, 1)), state: "derived" },
    U_high: { value: now.known.size + now.open.size, state: "derived" },
    traced: n ? { value: traced / n, state: "derived" } : none,
    H_G: n ? { value: entropy(groups.map(g => now.inside.filter(e => e.group === g).length)) / Math.log2(groups.length), state: "derived" } : none,
    H_S: now.known.size ? { value: entropy([...now.known.values()]), state } : none,
    V: none, C: none
  };
  if (previous) {
    const old = look(...previous), step = end - previous[1];
    out.V = {
      value: [(now.known.size - old.known.size) / step, (now.active - old.active) / step],
      state: now.open.size || old.open.size ? "estimated" : "derived"
    };
  }
  return out;
}

function links(n, edges) {
  const out = Array.from({ length: n }, () => []);
  for (const [i, j] of edges) { out[i].push(j); out[j].push(i); }
  return out;
}

/* Step at which each person first shares, or -1. origins: starter -> number of its origin. */
function spread(graph, starters, k, origins, checkers) {
  const when = graph.map(() => -1), carried = graph.map(() => 0);
  for (const s of starters) { when[s] = 0; carried[s] = 1 << origins[s]; }
  const bits = x => { let c = 0; for (; x; x &= x - 1) c++; return c; };
  for (let step = 1; ; step++) {
    const fresh = [];
    graph.forEach((friends, i) => {
      if (when[i] >= 0) return;
      const sharing = friends.filter(f => when[f] >= 0);
      const heard = sharing.reduce((a, f) => a | carried[f], 0);
      if (sharing.length >= k && (!checkers.has(i) || bits(heard) >= k)) fresh.push([i, heard]);
    });
    if (!fresh.length) return when;
    for (const [i, heard] of fresh) { when[i] = step; carried[i] = heard; }
  }
}

/* Small generator with a seed, so that every page shows the same pictures. */
function random(seed) {
  return () => {
    seed = seed + 0x6D2B79F5 | 0;
    let t = Math.imul(seed ^ seed >>> 15, 1 | seed);
    t = t + Math.imul(t ^ t >>> 7, 61 | t) ^ t;
    return ((t ^ t >>> 14) >>> 0) / 4294967296;
  };
}

/* Two streams with equal times and groups. Only the chains differ. */
function twoStreams(n, origins, lost, groups, seed = 7) {
  const r = random(seed);
  const base = Array.from({ length: n }, (_, i) => ({
    id: "e" + i, time: 60 * ((i + r() * 0.8) / n) ** 1.3, group: groups[Math.floor(r() * groups.length)],
    pick: r(), rank: i ? r() : -1, luck: r()
  }));
  const chosen = new Set([...base].sort((a, b) => a.rank - b.rank).slice(0, origins).map(e => e.id));
  const build = direct => base.map((e, i) => {
    const truth = direct(e) ? null : "e" + Math.floor(e.pick * i);
    return { id: e.id, time: e.time, group: e.group, truth, parent: e.luck < lost ? UNKNOWN : truth };
  });
  return [build(e => e.id === "e0"), build(e => chosen.has(e.id))];
}

/* The text with invisible characters shown, and a mark that nothing in it imitates. See prompt.py. */
const HIDDEN = /(?![\n\t])[\p{Cc}\p{Cf}\p{Co}\p{Cs}\p{Zl}\p{Zp}\u{fe00}-\u{fe0e}\u{e0100}-\u{e01ef}\u{34f}\u{115f}\u{1160}\u{3164}\u{ffa0}]/gu;
function fence(raw) {
  const text = raw.replaceAll("\r\n", "\n").replace(/^[ \t\n]+|[ \t\n]+$/g, "");
  const bare = text.normalize("NFKC").toLowerCase().replace(/[^a-z0-9]/g, ""), used = new Set();
  for (const [, digits] of bare.matchAll(/k0data([0-9]{1,9})/g)) for (let i = 1; i <= digits.length; i++) used.add(digits.slice(0, i));
  let number = 1;
  while (used.has(String(number))) number++;
  const shown = text.replace(HIDDEN, c => `[U+${c.codePointAt(0).toString(16).toUpperCase().padStart(4, "0")}]`);
  return [shown || "(none)", `K0-DATA-${number}`];
}

if (typeof module !== "undefined") module.exports = { entropy, measure, links, spread, twoStreams, fence, UNKNOWN };
