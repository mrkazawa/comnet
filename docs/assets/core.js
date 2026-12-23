/* Helpers, sorting and step exercises, quiz with completion code, progress. Nothing is sent anywhere:
   progress lives in this browser only. */
(() => {
  "use strict";
  const el = (tag, attrs = {}, ...kids) => {
    const n = document.createElement(tag);
    for (const [k, v] of Object.entries(attrs)) {
      if (k === "on") for (const [e, f] of Object.entries(v)) n.addEventListener(e, f);
      else if (k === "html") n.innerHTML = v;
      else if (v === true) n.setAttribute(k, "");
      else if (v !== false && v != null) n.setAttribute(k, v);
    }
    for (const c of kids.flat()) if (c != null && c !== "") n.append(c);
    return n;
  };
  const NS = "http://www.w3.org/2000/svg";
  const sv = (tag, attrs = {}, ...kids) => { const n = document.createElementNS(NS, tag); for (const [k, v] of Object.entries(attrs)) if (v != null) n.setAttribute(k, v); for (const c of kids.flat()) if (c != null) n.append(c); return n; };
  const btn = (t, f, c = "") => el("button", { type: "button", class: c, on: { click: f } }, t);
  const say = () => el("div", { class: "say", "aria-live": "polite" });
  const q = t => el("p", { class: "q" }, t);
  const bar = (...k) => el("div", { class: "bar" }, ...k);
  const range = (min, max, val, f, label, step = 1) => el("input", { type: "range", min, max, value: val, step, "aria-label": label, on: { input: e => f(+e.target.value) } });
  const set = (n, h) => { n.innerHTML = h; };
  const rnd = n => Math.floor(Math.random() * n);
  const pick = a => a[rnd(a.length)];
  const shuffle = a => { a = [...a]; for (let i = a.length - 1; i > 0; i--) { const j = rnd(i + 1); [a[i], a[j]] = [a[j], a[i]]; } return a; };
  const calm = matchMedia("(prefers-reduced-motion: reduce)");
  const wait = ms => new Promise(r => setTimeout(r, calm.matches ? 0 : ms));
  /* move an SVG node along points; resolves at the end */
  const move = (n, pts, ms) => new Promise(done => {
    const at = ([x, y]) => n.setAttribute("transform", `translate(${x} ${y})`);
    if (calm.matches) { at(pts[pts.length - 1]); return done(); }
    const seg = pts.slice(1).map((p, i) => Math.hypot(p[0] - pts[i][0], p[1] - pts[i][1])), all = seg.reduce((a, b) => a + b, 0) || 1, t0 = performance.now();
    const step = t => {
      let d = Math.min(1, (t - t0) / ms) * all, i = 0;
      while (i < seg.length - 1 && d > seg[i]) d -= seg[i++];
      const k = seg[i] ? Math.min(1, d / seg[i]) : 1;
      at([pts[i][0] + (pts[i + 1][0] - pts[i][0]) * k, pts[i][1] + (pts[i + 1][1] - pts[i][1]) * k]);
      t - t0 < ms ? requestAnimationFrame(step) : done();
    };
    at(pts[0]); requestAnimationFrame(step);
  });
  const store = {
    get: k => { try { return JSON.parse(localStorage.getItem("comnet." + k)); } catch { return null; } },
    set: (k, v) => { try { localStorage.setItem("comnet." + k, JSON.stringify(v)); } catch { /* private mode */ } },
  };
  /* Completion code. A nudge, not a lock: the formula is public. tools/code.py computes the same for the lecturer. */
  const code = (nim, week) => {
    let h = 2166136261;
    for (const c of `comnet-2027|${nim}|${week}`) { h ^= c.charCodeAt(0); h = Math.imul(h, 16777619) >>> 0; }
    h ^= h >>> 15; h = Math.imul(h, 2246822507) >>> 0; h = (h ^ (h >>> 13)) >>> 0;
    const A = "ACDEFHJKLMNPQRTUVWXY34679"; let s = "";
    for (let i = 0; i < 6; i++) { s += A[h % 25]; h = Math.floor(h / 25) + (i === 2 ? 7919 : 0); }
    return s;
  };

  const W = {};

  W.sort = (box, d) => {
    let done = 0, first = 0;
    const s = say();
    box.append(q(d.q));
    d.items.forEach(([t, right, why]) => {
      let tried = false;
      const note = el("div", { class: "why", "aria-live": "polite" });
      const bs = d.bins.map((b, i) => btn(b, () => {
        if (i === right) {
          bs[i].classList.add("good"); bs.forEach(x => { x.disabled = true; }); note.textContent = why;
          done++; if (!tried) first++;
          if (done === d.items.length) set(s, `<b>${first} of ${done} right at the first try.</b>`);
        } else { bs[i].classList.add("bad"); bs[i].disabled = true; tried = true; note.textContent = "Not this one. Try again."; }
      }));
      box.append(el("div", { class: d.bins.length > 3 || d.bins.join("").length > 34 ? "item many" : "item" }, el("span", {}, t), bar(...bs), note));
    });
    box.append(s);
  };

  W.steps = (box, d) => {
    let i = 0;
    const marks = [...box.querySelectorAll(".mk")], out = el("div", { class: "stepbox", "aria-live": "polite" });
    const tabs = d.items.map((it, j) => btn(`${j + 1}. ${it[0]}`, () => go(j)));
    const fmt = t => t.replace(/&/g, "&amp;").replace(/</g, "&lt;").replace(/\*\*(.+?)\*\*/g, "<b>$1</b>").replace(/\*(.+?)\*/g, "<i>$1</i>").replace(/`(.+?)`/g, "<code>$1</code>");
    const back = btn("Back", () => go(i - 1)), next = btn("Next step", () => go(i + 1), "go");
    const go = j => {
      i = Math.max(0, Math.min(d.items.length - 1, j));
      tabs.forEach((t, k) => { t.classList.toggle("go", k === i); t.setAttribute("aria-current", k === i ? "step" : "false"); });
      marks.forEach(m => m.classList.toggle("on", +m.dataset.n === i + 1));
      out.innerHTML = fmt(d.items[i][1]); back.disabled = i === 0; next.disabled = i === d.items.length - 1;
    };
    marks.forEach(m => m.addEventListener("click", () => go(+m.dataset.n - 1)));
    box.prepend(q(d.q)); box.append(bar(...tabs), out, bar(back, next)); go(0);
  };

  W.order = (box, d) => {
    let o = shuffle(d.items.map((_, i) => i)); const list = el("div"), s = say(), notes = el("div", { class: "notes" });
    const mv = (i, k) => { const j = i + k; if (j < 0 || j >= o.length) return; [o[i], o[j]] = [o[j], o[i]]; draw(); };
    const draw = () => list.replaceChildren(...o.map((x, i) => el("div", { class: "rule" }, el("b", {}, i + 1), el("span", {}, d.items[x][0]), el("div", { class: "bar", style: "margin:0" }, el("button", { type: "button", "aria-label": `Move step ${i + 1} up`, on: { click: () => mv(i, -1) } }, "Up"), el("button", { type: "button", "aria-label": `Move step ${i + 1} down`, on: { click: () => mv(i, 1) } }, "Down")))));
    box.append(q(d.q), list, bar(btn("Compare", () => { const n = o.filter((x, i) => x === i).length; set(s, n === o.length ? "<b>Perfect order.</b>" : `<b>${n} of ${o.length} in the same place as ours.</b> Our order, with reasons:`); notes.replaceChildren(...d.items.map(([t, w], i) => el("div", {}, el("b", {}, `${i + 1}. ${t}. `), el("span", { class: "dim" }, w)))); }, "go")), s, notes);
    draw();
  };

  /* One question at a time. d: week (0 = review), n asked, need to pass, bank */
  W.quiz = (box, d) => {
    const plain = t => t.replace(/`(.+?)`/g, "<code>$1</code>");
    const intro = () => {
      const best = d.week ? (store.get("done") || {})[d.week] : null;
      box.replaceChildren(...[el("p", { class: "q" }, d.week ? "Ready? Show what you know." : "Review quiz"),
        el("p", {}, `${d.n} questions, one at a time. ${d.week ? `Get ${d.need} right to unlock your completion code. ` : "Practice only, no grade. "}Try as often as you like, the questions change.`),
        best ? el("p", {}, el("b", {}, `Your best: ${best} of ${d.n}. `), "You can still get your code below.") : null,
        bar(btn(best ? "Play again" : "Start", run, "go")), best ? codeBox() : null].filter(Boolean));
    };
    const codeBox = () => {
      const out = el("p", { class: "big code", "aria-live": "polite" }), nim = el("input", { type: "text", inputmode: "numeric", maxlength: 20, placeholder: "Your NIM", "aria-label": "Your NIM", value: store.get("nim") || "" });
      const make = () => { const v = nim.value.replace(/\D/g, ""); if (v.length < 6) { out.textContent = ""; tip.textContent = "Type your full NIM."; return; } store.set("nim", v); out.textContent = code(v, d.week); tip.textContent = `Week ${d.week}. Enter this code in e-Learn before class.`; };
      const tip = el("p", { class: "dim" }, "Your NIM stays in this browser.");
      return el("div", { class: "codebox" }, el("b", {}, "Completion code"), bar(nim, btn("Show my code", make, "go")), out, tip);
    };
    const run = () => {
      const list = shuffle(d.bank).slice(0, d.n), wrong = []; let i = 0, ok = 0;
      const dots = list.map(() => el("i"));
      const show = () => {
        const [t, opts, why] = list[i], note = el("div", { class: "why", "aria-live": "polite" }), next = btn(i + 1 < list.length ? "Next" : "See my result", () => { ++i < list.length ? show() : end(); }, "go"); next.hidden = true;
        const o = shuffle(opts.map((x, k) => [x, k === 0])), bs = o.map(([x, right]) => { const b = btn("", () => {
          bs.forEach((y, k) => { y.disabled = true; if (o[k][1]) y.classList.add("good"); });
          right ? ok++ : (b.classList.add("bad"), wrong.push(list[i])); dots[i].className = right ? "ok" : "no";
          set(note, `<b>${right ? "Right." : "Not quite."}</b> ${plain(why)}`); next.hidden = false; next.focus({ preventScroll: true }); }); b.innerHTML = plain(x); return b; });
        box.replaceChildren(el("div", { class: "dots", "aria-hidden": "true" }, dots), el("p", { class: "dim" }, `Question ${i + 1} of ${list.length}`), el("p", { class: "q", html: plain(t) }), el("div", { class: "opts" }, bs), note, bar(next));
      };
      const end = () => {
        const pass = ok >= d.need; if (d.week && pass) { const done = store.get("done") || {}; done[d.week] = Math.max(done[d.week] || 0, ok); store.set("done", done); paint(); }
        box.replaceChildren(...[el("p", {}, el("span", { class: "big" }, `${ok} of ${list.length}`)), el("p", {}, pass ? (ok === list.length ? "Perfect. See you in class." : "You are ready for class.") : `Almost. You need ${d.need}. Read the parts below once more, then try again.`),
          ...wrong.map(([t, o, why]) => el("div", { class: "qq" }, el("p", { html: `<b>${plain(t)}</b>` }), el("p", { html: `${plain(o[0])}. <span class="dim">${plain(why)}</span>` }))),
          bar(btn("Try again", run, pass ? "" : "go")), d.week && pass ? codeBox() : null].filter(Boolean));
      };
      show();
    };
    intro();
  };

  /* Home page: your business grows with every finished lesson */
  W.progress = (box, d) => {
    const done = store.get("done") || {}, n = d.weeks.filter(w => done[w]).length, lv = Math.min(3, Math.floor(n / 3));
    const next = d.weeks.find(w => !done[w]);
    const plate = [...box.querySelectorAll("[data-g]")];
    plate.forEach(g => g.classList.toggle("off", +g.dataset.g.slice(1) > (n >= 12 ? 3 : lv)));
    box.append(el("p", { class: "q" }, n >= 12 ? "Your franchise is running." : `Your business: ${d.names[lv]}`),
      el("div", { class: "track", role: "img", "aria-label": `${n} of ${d.weeks.length} lessons finished` }, d.weeks.map(w => el("i", { class: done[w] ? "ok" : "" }))),
      el("p", {}, n ? `${n} of ${d.weeks.length} lessons finished. ` : "Every lesson you finish makes your business grow. ", next ? el("a", { href: `learn/week-${String(next).padStart(2, "0")}/` }, n ? `Continue with week ${next}` : "Start with week 1") : "Well done."));
  };

  const paint = () => {
    const done = store.get("done") || {};
    document.querySelectorAll("[data-week]").forEach(n => n.classList.toggle("isdone", !!done[n.dataset.week]));
  };
  const words = b => {
    let off = false; const ms = [...b.querySelectorAll(".m")];
    const t = btn("Hide the meanings", () => { off = !off; t.textContent = off ? "Show all" : "Hide the meanings"; ms.forEach(m => m.classList.toggle("hid", off)); });
    ms.forEach(m => m.addEventListener("click", () => m.classList.remove("hid")));
    b.querySelector(".bar").append(t);
  };
  const start = () => {
    paint();
    document.querySelectorAll(".words").forEach(words);
    document.querySelectorAll(".w[data-w]").forEach(b => { if (b.dataset.ready) return; b.dataset.ready = 1; const d = JSON.parse(b.dataset.w); W[d.t](b, d); });
    document.querySelectorAll(".scene.side, .scene.wide").forEach(f => {
      const on = n => f.querySelectorAll("[data-n]").forEach(x => x.classList.toggle("on", x.dataset.n === n));
      f.querySelectorAll("[data-n]").forEach(x => ["mouseenter", "click"].forEach(e => x.addEventListener(e, () => on(x.dataset.n))));
      f.addEventListener("mouseleave", () => on(""));
    });
  };
  window.CN = { W, el, sv, btn, say, q, bar, range, set, rnd, pick, shuffle, wait, move, store, code, calm };
  document.readyState === "complete" ? start() : addEventListener("DOMContentLoaded", start);
})();
