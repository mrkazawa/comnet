/* Player for the animated stories. A story has scenes, a scene has devices, cables and steps.
   One step: t text, mv moves, k new parcel kinds, x dropped parcels, rm removed parcels, show packet content, ch changed parts,
   tb table, on active devices, cut broken cables, off dead devices, ask a question before the step,
   out [content, tag] of the first trip when a step goes there and back. See stories.js. */
(() => {
  "use strict";
  const { W, el, sv, btn, shuffle, calm } = window.CN, DEV = window.CN_DEV, HOVER = 26;
  const NS = "http://www.w3.org/2000/svg";
  const art = name => { const g = document.createElementNS(NS, "g"); g.innerHTML = DEV[name].g; return g; };
  const LAYERS = { frame: ["p-frame", "p-ip", "p-data"], ip: ["p-ip", "p-data"], data: ["p-data"], seal: ["p-seal"], bad: ["p-bad"] };
  const PART = [["f", "Frame", "q", "MAC"], ["o", "Outer packet", "v", "IP"], ["i", "Packet", "b", "IP"], ["p", "Port", "v", ""], ["d", "Data", "y", ""]];
  const MARK = { hit: "✓", no: "–", bad: "✕", new: "new", dim: "" };
  const list = s => (s ? s.split(" ") : []);

  /* parcel: glass boxes inside each other, with a small name tag */
  const parcel = () => {
    const g = sv("g", { class: "pk" }), body = sv("g", { class: "pk-b" }), tag = sv("g", { class: "tag" }), r = sv("rect", { rx: 5, height: 24, y: -12 }), t = sv("text", { y: 5 });
    tag.append(r, t); g.append(body, tag);
    const p = { g, at: [0, 0], kind: "", place: xy => { p.at = xy; g.setAttribute("transform", `translate(${xy[0].toFixed(1)} ${xy[1].toFixed(1)})`); },
      look: (kind, text, x) => {
        if (kind !== p.kind) { p.kind = kind; body.replaceChildren(...LAYERS[kind].map((n, i, a) => { const b = art(n); if (i < a.length - 1) b.setAttribute("class", "glass"); return b; }).reverse()); }
        g.classList.toggle("dropped", !!x); body.querySelectorAll(".no").forEach(n => n.remove()); if (x) body.append(sv("path", { class: "no", d: "M-17 -17L17 17M17 -17L-17 17" }));
        t.textContent = text || ""; tag.style.display = text ? "" : "none"; if (text) { const w = text.length * 7.4 + 16; r.setAttribute("width", w); tag.setAttribute("transform", `translate(${p.left ? -28 - w : 28} 0)`); t.setAttribute("x", 8); }
      } };
    return p;
  };

  const stage = (box, story) => {
    let sc, states, k = 0, run = 0, playing = false, gate = false, P = {};
    const N = {}, L = {};
    const svg = sv("svg", { class: "sim plate stage", role: "img" }), gz = sv("g"), gl = sv("g"), gp = sv("g"), gd = sv("g"); svg.append(gz, gl, gp, gd);
    const text = el("div", { class: "st-text", "aria-live": "polite" }), pack = el("div", { class: "st-pack" }), tab = el("div", { class: "st-tab" }), dots = el("div", { class: "st-dots" }), free = el("div", { class: "bar" });
    const tabs = story.scenes.map(s => btn(s.name, () => open(s)));
    const bPlay = btn("Play", () => (playing ? stop() : play()), "go st-play"), bBack = btn("Back", () => step(k - 1, false)), bNext = btn("Next", () => step(k + 1, true)), bBig = btn("Full screen", () => (document.fullscreenElement ? document.exitFullscreen() : box.requestFullscreen()));
    if (!document.fullscreenEnabled) bBig.hidden = true;
    addEventListener("fullscreenchange", () => { bBig.textContent = document.fullscreenElement === box ? "Close full screen" : "Full screen"; });

    /* ---- drawing a scene */
    const xy = id => { const [kind, x, y] = sc.nodes[id]; return [x, y - Math.min(16, DEV[kind].up * .3)]; };
    const hover = id => { const [kind, x, y] = sc.nodes[id]; return [x, y - DEV[kind].up - HOVER]; };
    const key = (a, b) => (L[`${a}-${b}`] ? `${a}-${b}` : `${b}-${a}`);
    const draw = () => {
      const V = Object.values(sc.nodes), Z = sc.zones || [], top = Math.min(...V.map(n => n[2] - DEV[n[0]].up - HOVER - 34), ...Z.map(z => z[1] - 8)), low = Math.max(...V.map(n => n[2] + DEV[n[0]].down + (n[4] ? 52 : 34)), ...Z.map(z => z[1] + z[3] + 8));
      svg.setAttribute("viewBox", `0 ${top} 860 ${low - top}`); svg.setAttribute("aria-label", `${sc.name}. ${Object.values(sc.nodes).map(n => n[3]).join(", ")}`);
      [gz, gl, gp, gd].forEach(g => g.replaceChildren()); [N, L].forEach(o => Object.keys(o).forEach(x => delete o[x])); P = {};
      (sc.zones || []).forEach(([x, y, w, h, t]) => gz.append(sv("rect", { class: "zn", x, y, width: w, height: h, rx: 12 }), sv("text", { class: "zt", x: x + 12, y: y + h - 12 }, t)));
      sc.links.forEach(l => { const [a, b, c] = l.split(" "), p = xy(a), q = xy(b), g = sv("g", { class: `lk ${c || ""}` }), d = `M${p}L${q}`; g.append(sv("path", { class: "wire", d }), sv("text", { class: "cross", x: (p[0] + q[0]) / 2, y: (p[1] + q[1]) / 2 + 9, "text-anchor": "middle" }, "✕")); L[`${a}-${b}`] = g; gl.append(g); });
      Object.entries(sc.nodes).forEach(([id, [kind, x, y, name, sub]]) => {
        const g = sv("g", { class: "dv", transform: `translate(${x} ${y})` }), low = DEV[kind].down;
        g.append(sv("ellipse", { class: "spot", rx: Math.min(90, DEV[kind].w) / 2 + 12, ry: Math.min(90, DEV[kind].w) / 4 + 8, cy: -4 }), art(kind), sv("text", { class: "nm", y: low + 21, "text-anchor": "middle" }, name)); if (sub) g.append(sv("text", { class: "sb", y: low + 39, "text-anchor": "middle" }, sub));
        N[id] = g; gd.append(g);
      });
    };

    /* ---- every step gets its complete state, so that Back always works */
    const build = () => {
      let s = { pk: {}, show: null, tb: null, cut: "", off: "" };
      states = sc.steps.map(st => {
        const pk = {}; for (const [id, p] of Object.entries(s.pk)) if (!p.x && !list(st.rm).includes(id)) pk[id] = { ...p };
        for (const [id, v] of Object.entries(st.put || {})) pk[id] = { at: v[0], kind: v[1], tag: v[2] };
        for (const m of (st.mv || []).flat()) { const [id, way] = m.split(":"), w = way.split(">"); pk[id] = { ...(pk[id] || {}), at: w[w.length - 1] }; }
        for (const [id, v] of Object.entries(st.k || {})) Object.assign(pk[id] = pk[id] || {}, { kind: v[0], tag: v[1] });
        list(st.x).forEach(id => { pk[id].x = 1; }); list(st.gone).forEach(id => { delete pk[id]; });
        s = { pk, show: "show" in st ? st.show : s.show, tb: "tb" in st ? st.tb : s.tb, cut: "cut" in st ? st.cut : s.cut, off: "off" in st ? st.off : s.off, ch: list(st.ch), on: list(st.on) }; return s;
      });
    };

    /* ---- panels */
    const part = ([id, name, c, what], v, ch) => el("div", { class: `st-row${ch.includes(id) ? " chg" : ""}${v === 0 ? " out" : ""}` }, el("span", { class: `chip t-${c}` }, name), v === 0 ? el("span", { class: "dim" }, "opened and thrown away") : typeof v === "string" ? el("span", { class: "wide" }, v) : [el("span", {}, el("small", {}, `to${what ? " " + what : ""}`), v[0]), el("span", {}, el("small", {}, "from"), v[1], v[2] ? el("em", {}, v[2]) : null)]);
    const fillPack = s => pack.replaceChildren(el("b", {}, "Inside the packet"), ...(s.show ? PART.filter(p => s.show[p[0]] !== undefined).map(p => part(p, s.show[p[0]], s.ch)) : [el("p", { class: "dim" }, "Nothing on the way.")]));
    const fillTab = s => tab.replaceChildren(...(s.tb ? [el("b", {}, s.tb[0]), ...(s.tb.length > 1 ? s.tb.slice(1).map(x => x.filter(y => y != null)).map(r => { const c = r.length > 2 || MARK[r[1]] !== undefined ? r[r.length - 1] : "", cells = c in MARK ? r.slice(0, -1) : r; return el("div", { class: `st-line ${c in MARK ? c : ""}` }, ...cells.map(x => el("span", {}, x)), el("i", {}, MARK[c] || "")); }) : [el("p", { class: "dim" }, "Empty")])] : []));
    const fillText = (i, over) => { text.replaceChildren(over || el("p", { html: `<b class="no">${i + 1}</b>${sc.steps[i].t}` })); };
    const marks = i => { const s = states[i]; Object.entries(N).forEach(([id, g]) => { g.classList.toggle("on", s.on.includes(id)); g.classList.toggle("dead", list(s.off).includes(id)); }); Object.entries(L).forEach(([id, g]) => g.classList.toggle("cut", list(s.cut).some(c => key(...c.split("-")) === id))); };
    const buttons = () => { [...dots.children].forEach((d, i) => { d.classList.toggle("now", i === k); d.setAttribute("aria-current", i === k ? "step" : "false"); }); bPlay.textContent = playing ? "Pause" : k === sc.steps.length - 1 ? "Play again" : "Play"; };
    const parcels = s => {
      for (const id of Object.keys(P)) if (!s.pk[id]) { P[id].g.remove(); delete P[id]; }
      for (const [id, p] of Object.entries(s.pk)) { const o = P[id] || (P[id] = parcel()); if (!o.g.parentNode) gp.append(o.g); o.left = sc.nodes[p.at][1] > 600; o.look(p.kind || "frame", p.tag, p.x); o.place(hover(p.at)); }
    };
    const still = i => { k = i; gate = false; const s = states[i]; parcels(s); fillText(i); fillPack(s); fillTab(s); marks(i); buttons(); };

    /* ---- movement */
    const glide = (p, pts, me) => new Promise(done => {
      if (calm.matches || document.hidden) { p.place(pts[pts.length - 1]); return done(); }
      let i = 0; const leg = () => {
        if (me !== run || i >= pts.length) return done();
        const a = p.at, b = pts[i++], ms = Math.max(170, Math.hypot(b[0] - a[0], b[1] - a[1]) * 3.9), t0 = performance.now();
        const f = t => { if (me !== run) return done(); const u = Math.max(0, Math.min(1, (t - t0) / ms)), e = u < .5 ? 2 * u * u : 1 - 2 * (1 - u) ** 2; p.place([a[0] + (b[0] - a[0]) * e, a[1] + (b[1] - a[1]) * e]); u < 1 ? requestAnimationFrame(f) : leg(); };
        requestAnimationFrame(f);
      }; leg();
    });
    const go = async i => {
      const me = ++run, st = sc.steps[i], old = states[i - 1], s = states[i]; k = i; gate = false;
      if (old) parcels({ pk: Object.fromEntries(Object.entries(old.pk).filter(([id, p]) => s.pk[id] || (st.mv || []).flat().some(m => m.startsWith(id + ":")) ? !p.x : false)) });
      fillText(i); fillPack(st.out ? { show: st.out[0], ch: [] } : s); buttons(); if (!(st.mv || []).length) marks(i); else { list(st.cut).length && marks(i); Object.entries(N).forEach(([id, g]) => g.classList.toggle("on", (st.mv || []).flat().some(m => m.split(":")[1].startsWith(id + ">")))); }
      for (const phase of st.mv || []) {
        const out = st.out && phase === st.mv[0]; if (st.out && !out) fillPack(s);
        await Promise.all([phase].flat().map(m => {
          const [id, way] = m.split(":"), w = way.split(">"); let p = P[id]; const v = (st.k || {})[id];
          if (!p) { p = P[id] = parcel(); gp.append(p.g); p.place(hover(w[0])); }
          p.left = sc.nodes[w[w.length - 1]][1] > 600; const was = s.pk[id] || {}; p.look(v ? v[0] : was.kind || p.kind || "frame", out ? st.out[1] : v ? v[1] : was.tag, 0);
          return glide(p, [xy(w[0]), ...w.slice(1).map(xy), hover(w[w.length - 1])], me);
        })); if (me !== run) return false;
      }
      still(i); return true;
    };

    /* ---- control */
    const rest = (ms, me) => new Promise(r => { const t0 = performance.now(), f = () => (me !== run || performance.now() - t0 > ms ? r() : setTimeout(f, 80)); f(); });
    const read = t => 1500 + t.replace(/<[^>]+>/g, "").length * 42;
    const VERDICT = right => `<b>${right ? "Right." : "Not quite."}</b> Watch what happens.`;
    const ask = i => new Promise(done => {
      const a = sc.steps[i].ask; gate = true; const why = el("p", { class: "why" }), o = shuffle(a.o.map((x, j) => [x, j === 0]));
      const bs = o.map(([x, right]) => btn(x, e => { bs.forEach((b, j) => { b.disabled = true; if (o[j][1]) b.classList.add("good"); }); if (!right) e.currentTarget.classList.add("bad"); why.innerHTML = VERDICT(right); setTimeout(() => done(true), calm.matches ? 300 : 1300); }));
      fillText(i, el("div", {}, el("p", {}, el("b", {}, "What do you think? "), a.q), el("div", { class: "bar" }, bs), why)); run++; buttons();
    });
    const step = async (i, move) => {
      if (i < 0 || i >= sc.steps.length) return; const skip = gate; stop();
      if (!move) { run++; return still(i); }
      if (sc.steps[i].ask && !skip) { const s0 = sc; await ask(i); if (!gate || s0 !== sc) return; }
      go(i);
    };
    const stop = () => { if (playing) { playing = false; run++; still(k); } buttons(); };
    const play = async () => {
      playing = true; const s0 = sc; if (k === sc.steps.length - 1) { run++; still(0); } buttons();
      while (playing && s0 === sc && k < sc.steps.length - 1) {
        if (!gate) { const me = ++run; await rest(read(sc.steps[k].t), me); if (me !== run || !playing) return; }
        if (sc.steps[k + 1].ask) { await ask(k + 1); if (!playing || !gate || s0 !== sc) return; }
        if (!(await go(k + 1))) return;
      }
      if (s0 === sc) { playing = false; buttons(); }
    };

    /* ---- keep the page still: reserve the height of the longest step */
    const fit = () => { if (!text.clientWidth) return; const keep = k, wide = box.clientWidth > 560; let a = 0, b = 0, c = 0; [text, pack, tab].forEach(n => { n.style.minHeight = ""; }); states.forEach((s, i) => { fillText(i); fillPack(s); fillTab(s); a = Math.max(a, text.offsetHeight); b = Math.max(b, pack.offsetHeight); c = Math.max(c, tab.offsetHeight); const x = sc.steps[i].ask; if (x && wide) { fillText(i, el("div", {}, el("p", {}, el("b", {}, "What do you think? "), x.q), el("div", { class: "bar" }, x.o.map(o => btn(o, () => {}))), el("p", { class: "why", html: VERDICT(false) }))); a = Math.max(a, text.offsetHeight); } }); text.style.minHeight = `${a}px`; pack.style.minHeight = `${b}px`; tab.style.minHeight = `${c}px`; fillText(keep); fillPack(states[keep]); fillTab(states[keep]); };
    const load = (i = 0) => { build(); dots.replaceChildren(...sc.steps.map((_, j) => el("button", { type: "button", "aria-label": `Step ${j + 1}`, on: { click: () => { stop(); run++; still(j); } } }, j + 1))); still(i); fit(); };
    const open = s => { playing = false; run++; sc = { nodes: story.nodes, links: story.links, zones: story.zones, ...s }; tabs.forEach((t, i) => { const on = story.scenes[i] === s; t.classList.toggle("on", on); t.setAttribute("aria-pressed", on); }); free.replaceChildren(); draw(); if (s.free) s.free({ bar: free, sc, load, play }); load(); };

    box.append(el("div", { class: "bar st-scenes" }, tabs), svg, free, el("div", { class: "bar st-ctl" }, bPlay, bBack, bNext, dots, bBig), text, el("div", { class: "cols st-cols" }, pack, tab));
    box.addEventListener("keydown", e => { if (/SELECT|INPUT/.test(e.target.tagName)) return; const d = { ArrowRight: 1, ArrowLeft: -1 }[e.key]; if (d) { e.preventDefault(); step(k + d, d > 0); } });
    open(story.scenes[0]); let w = 0; new ResizeObserver(e => { const x = Math.round(e[0].contentRect.width); if (x !== w) { w = x; if (!playing && !gate) fit(); } }).observe(box);
    box.stage = { get k() { return k; }, get n() { return sc.steps.length; }, get text() { return text.textContent; }, open: i => open(story.scenes[i]), still, go, states: () => states, scenes: story.scenes };
  };

  const S = window.CN.stories = {};
  W.story = (box, d) => stage(box, S[d.id]);
})();
