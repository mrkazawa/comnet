/* Simulations of modules 1 and 2 */
(() => {
  "use strict";
  const { W, el, sv, btn, say, q, bar, range, set, rnd, pick, shuffle, wait, move, store } = window.CN;
  const ip = n => [24, 16, 8, 0].map(s => (n >>> s) & 255).join("."), num = a => { const p = a.trim().split("."); return p.length === 4 && p.every(x => /^\d{1,3}$/.test(x) && +x < 256) ? p.reduce((s, x) => s * 256 + +x, 0) >>> 0 : null; };
  const size = p => 2 ** (32 - p), netOf = (a, p) => Math.floor(a / size(p)) * size(p);
  window.CN.net = { ip, num, size, netOf };

  /* ------------------------------------------------------------ week 1: encapsulation */
  W.layers = box => {
    const L = [["Application", "2 lattes", "y"], ["Transport", "port 443", "v"], ["Internet", "IP address", "b"], ["Network access", "MAC address", "q"]], tw = 82, H = 60;
    const svg = sv("svg", { viewBox: "0 0 860 268", class: "sim", role: "img", "aria-label": "A message goes down four layers, travels, and goes up again" });
    const col = (x, who) => L.map(([n], i) => { const r = sv("rect", { x, y: 26 + i * H, width: 150, height: H - 10, rx: 6, class: "bx" }); svg.append(r, sv("text", { x: x + 75, y: 55 + i * H, class: "tx", "text-anchor": "middle" }, n)); if (!i) svg.append(sv("text", { x: x + 75, y: 16, class: "tx b", "text-anchor": "middle" }, who)); return r; });
    const A = col(4, "Your phone"), B = col(706, "Shop server"), msg = sv("g", {}); svg.append(sv("path", { d: `M160 ${26 + 3 * H + 25}H700`, class: "wire" }), msg);
    const tiles = n => msg.replaceChildren(...L.slice(0, n).map(([, t, c], i) => sv("g", { transform: `translate(${(n - 1 - i) * tw} 0)` }, sv("rect", { width: tw - 3, height: 30, rx: 4, class: "t-" + c }), sv("text", { x: (tw - 3) / 2, y: 19.5, class: "tt", "text-anchor": "middle" }, t))));
    const s = say(), T = ["The app writes the message.", "Transport adds the port: which app should get it?", "Internet adds the IP address: which device in the world?", "Network access adds the MAC address: which device is next on this Wi-Fi?", "One long packet travels.", "The server opens the outer label first.", "Is this IP address mine? Yes.", "Which app? Port 443, the web server.", "The app reads: 2 lattes. Nothing was lost."];
    let k = 0, busy = false; const y = i => 36 + i * H, xl = 166, xr = n => 694 - n * tw;
    const go = async j => {
      k = j; [...A, ...B].forEach(r => r.classList.remove("on")); set(s, `<b>${j + 1} of 9.</b> ${T[j]}`);
      if (j < 4) { A[j].classList.add("on"); if (j) await move(msg, [[xl, y(j - 1)], [xl, y(j)]], 260); tiles(j + 1); msg.setAttribute("transform", `translate(${xl} ${y(j)})`); }
      else if (j === 4) await move(msg, [[xl, y(3)], [xr(4), y(3)]], 1100);
      else { const i = 8 - j, n = i + 1; B[i].classList.add("on"); if (n < 4) await move(msg, [[xr(n + 1), y(i + 1)], [xr(n + 1), y(i)]], 260); tiles(n); msg.setAttribute("transform", `translate(${xr(n)} ${y(i)})`); }
    };
    const one = async f => { if (busy) return; busy = true; await f(); busy = false; };
    box.append(q("Send an order and watch the labels"), svg, s, bar(btn("Send", () => one(async () => { for (let j = 0; j < 9; j++) { await go(j); await wait(1500); } }), "go"), btn("One step", () => one(() => go((k + 1) % 9))), btn("Start again", () => one(() => go(0)))));
    go(0);
  };

  /* ------------------------------------------------------------ week 2 */
  W.mac = box => {
    const K = { "B8:27:EB": "Raspberry Pi", "3C:2A:F4": "Brother, a printer maker", "48:8F:5A": "MikroTik (Routerboard)", "00:50:56": "VMware, a virtual computer" }, s = say();
    const inp = el("input", { type: "text", value: "B8:27:EB:4A:11:02", maxlength: 17, "aria-label": "MAC address", spellcheck: "false" });
    const show = () => {
      const h = inp.value.toUpperCase().replace(/[^0-9A-F]/g, ""); if (h.length !== 12) return set(s, "A MAC address has 12 characters: 0 to 9 and A to F.");
      const m = h.match(/../g), a = m.slice(0, 3).join(":"), b = m.slice(3).join(":"), f = parseInt(m[0], 16);
      const kind = h === "FFFFFFFFFFFF" ? "This is the <b>broadcast</b> address: everyone listens." : f & 1 ? "A <b>group</b> address, for several devices at once." : f & 2 ? "The second character is <b>2, 6, A or E</b>: this address is <b>invented</b>, for privacy or for a virtual device." : `A real maker address. ${K[a] ? `Maker: <b>${K[a]}</b>.` : "Look up the maker in the Wireshark OUI tool."}`;
      set(s, `<span class="tile yel">${a}</span> maker part <span class="tile">${b}</span> device part<br>${kind}`);
    };
    box.append(q("Type your own MAC address, or try one of these"), bar(inp, btn("Read it", show, "go")), bar(...[["Printer", "3C:2A:F4:09:7E:20"], ["A new phone", "DA:41:9C:07:5E:33"], ["Router", "48:8F:5A:12:0B:C4"], ["Everyone", "FF:FF:FF:FF:FF:FF"]].map(([n, v]) => btn(n, () => { inp.value = v; show(); }))), s);
    inp.addEventListener("keydown", e => { if (e.key === "Enter") show(); }); show();
  };

  W.switch = box => {
    const H = [["Tablet", "AA", 90, 50], ["Printer", "BB", 610, 50], ["Camera", "CC", 90, 230], ["Laptop", "DD", 610, 230]], C = [350, 140];
    const svg = sv("svg", { viewBox: "0 0 700 280", class: "sim", role: "img", "aria-label": "Four devices on one switch" });
    H.forEach(([n, m, x, y], i) => { svg.append(sv("path", { d: `M${x} ${y}L${C[0]} ${C[1]}`, class: "wire" })); });
    svg.append(sv("rect", { x: 270, y: 112, width: 160, height: 56, rx: 7, class: "t-b" }), sv("text", { x: 350, y: 145, class: "tt", "text-anchor": "middle" }, "Switch"));
    const boxes = H.map(([n, m, x, y], i) => { const r = sv("rect", { x: x - 72, y: y - 26, width: 144, height: 52, rx: 7, class: "bx" }); svg.append(r, sv("text", { x, y: y - 3, class: "tx b", "text-anchor": "middle" }, n), sv("text", { x, y: y + 15, class: "tx", "text-anchor": "middle" }, `MAC ${m} · port ${i + 1}`)); return r; });
    const tbl = {}, tb = el("div"), s = say(); let busy = false, shout = 0, quiet = 0;
    const opt = (v, lab) => el("select", { "aria-label": lab }, H.map(([n], i) => el("option", { value: i, selected: i === v }, n))), from = opt(0, "From"), to = opt(1, "To");
    const draw = () => tb.replaceChildren(el("b", {}, "MAC table of the switch"), el("div", { class: "tiles" }, Object.keys(tbl).length ? Object.entries(tbl).map(([m, p]) => el("span", { class: "tile" }, `${m} is on port ${p + 1}`)) : el("span", { class: "dim" }, "Empty. The switch knows nobody.")), el("p", { class: "dim" }, `Sent to everyone: ${shout}. Sent to one: ${quiet}.`));
    const fly = async (a, b, c) => { const d = sv("circle", { r: 9, class: c }); svg.append(d); await move(d, [a, b], 650); d.remove(); };
    const send = async () => {
      if (busy) return; const a = +from.value, b = +to.value; if (a === b) return set(s, "Choose two different devices."); busy = true; boxes.forEach(x => x.classList.remove("on", "dimmed"));
      set(s, `${H[a][0]} sends to MAC ${H[b][1]}.`); await fly([H[a][2], H[a][3]], C, "p-y");
      const isNew = tbl[H[a][1]] === undefined; tbl[H[a][1]] = a; draw(); await wait(350);
      if (tbl[H[b][1]] === undefined) { shout++; set(s, `${isNew ? `The switch writes: ${H[a][1]} is on port ${a + 1}. ` : ""}It does not know ${H[b][1]}, so it sends to <b>everyone</b>.`); await Promise.all(H.map((h, i) => i === a ? 0 : fly(C, [h[2], h[3]], i === b ? "p-g" : "p-n"))); }
      else { quiet++; set(s, `${isNew ? `The switch writes: ${H[a][1]} is on port ${a + 1}. ` : ""}It knows ${H[b][1]}: <b>only port ${b + 1}</b>.`); await fly(C, [H[b][2], H[b][3]], "p-g"); }
      boxes[b].classList.add("on"); draw(); busy = false;
    };
    box.append(q("Can you make the switch stop shouting?"), svg, bar(el("span", {}, "From "), from, el("span", {}, "to "), to, btn("Send frame", send, "go"), btn("Forget all", () => { if (busy) return; Object.keys(tbl).forEach(k => delete tbl[k]); shout = quiet = 0; draw(); set(s, "The switch was restarted. Its table is empty."); })), s, tb); draw();
  };

  /* ------------------------------------------------------------ week 3 */
  W.tcpudp = box => {
    const pic = encodeURIComponent('<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 160 120"><rect width="160" height="120" fill="#f6c46b"/><circle cx="118" cy="38" r="17" fill="#fff1c9"/><path d="M0 84l40-34 30 26 26-20 64 44v20H0z" fill="#4d7c98"/><path d="M0 98l52-24 44 26 64-18v38H0z" fill="#2f5a4a"/><path d="M62 66h30v20a15 13 0 0 1-30 0zM92 70h6a7 7 0 0 1 0 13h-7" fill="#fff" stroke="#1e2a33" stroke-width="2"/><path d="M70 60q-4-6 0-11M80 60q-4-6 0-11" fill="none" stroke="#fff" stroke-width="2.4"/></svg>');
    const N = 48, c = 8; let loss = 15, busy = false; const s = say(), lab = el("b", {}, "15%");
    const grid = () => { const t = Array.from({ length: N }, (_, i) => el("i", { style: `background-image:url("data:image/svg+xml,${pic}");background-position:${(i % c) / (c - 1) * 100}% ${Math.floor(i / c) / 5 * 100}%` })); return [el("div", { class: "photo", role: "img", "aria-label": "Photo in 48 pieces" }, t), t]; };
    const [g1, t1] = grid(), [g2, t2] = grid(), a = el("p", {}), b = el("p", {});
    const clear = () => { [...t1, ...t2].forEach(x => { x.className = ""; }); a.textContent = b.textContent = "Waiting"; };
    const run = async () => {
      if (busy) return; busy = true; clear(); set(s, ""); let ms = 0, mu = 0, again = 0, miss = 0;
      const tcp = async () => { let todo = t1.map((_, i) => i); while (todo.length) { const lost = []; for (const i of todo) { ms += 4; if (Math.random() * 100 < loss) { lost.push(i); t1[i].className = "lost"; } else t1[i].className = "in"; a.textContent = `${ms} ms`; await wait(38); } if (lost.length) { again += lost.length; ms += 60; a.textContent = `${ms} ms, ${lost.length} missing, sends again`; await wait(650); } todo = lost; } a.textContent = `Complete after ${ms} ms. ${again} sent again.`; };
      const udp = async () => { for (let i = 0; i < N; i++) { mu += 4; if (Math.random() * 100 < loss) { miss++; t2[i].className = "lost"; } else t2[i].className = "in"; b.textContent = `${mu} ms`; await wait(38); } b.textContent = `Done after ${mu} ms. ${miss} pieces are gone.`; };
      await Promise.all([tcp(), udp()]); set(s, loss === 0 ? "Without loss, both look the same." : `<b>TCP took ${ms - mu} ms longer and lost nothing.</b> For a payment that is perfect. For a live call, ${ms - mu} ms can be too late.`); busy = false;
    };
    box.append(q("Send the same photo twice"), el("div", { class: "cols" }, el("div", {}, el("b", {}, "TCP"), g1, a), el("div", {}, el("b", {}, "UDP"), g2, b)), el("label", {}, "Packets that get lost: ", lab, range(0, 40, 15, v => { loss = v; lab.textContent = v + "%"; }, "Loss in percent", 5)), bar(btn("Send photo", run, "go")), s); clear();
  };

  W.web = box => {
    const P = [["A server in your city", 5], ["Singapore", 30], ["Tokyo", 90], ["Europe or USA", 200]], R = [["HTTP, no encryption", [["TCP hello", 1, "v"], ["Page", 1, "y"]]], ["HTTPS with HTTP/2", [["TCP hello", 1, "v"], ["TLS lock", 1, "b"], ["Page", 1, "y"]]], ["HTTPS with HTTP/3", [["Hello and lock", 1, "b"], ["Page", 1, "y"]]], ["HTTP/3, second visit", [["Page at once", 1, "y"]]]];
    const out = el("div", { class: "bars" }), s = say(); let cur = 1; const bs = P.map(([n], i) => btn(n, () => { cur = i; draw(); }));
    const draw = () => {
      const t = P[cur][1]; bs.forEach((b, i) => { b.classList.toggle("go", i === cur); b.setAttribute("aria-pressed", i === cur); });
      out.replaceChildren(...R.map(([n, st]) => el("div", { class: "row" }, el("span", {}, n), el("div", { class: "tl" }, st.map(([x, r, c]) => el("i", { class: "t-" + c, style: `width:${r / 3 * 100}%` }, x))), el("b", {}, `${st.length * t} ms`))));
      set(s, `One round trip to this place takes about <b>${t} ms</b>. ${t > 50 ? `Every trip you save is worth ${t} ms, for every visitor.` : "So near, nobody feels the difference."}`);
    };
    box.append(q("Where is the server? Time until the first piece of the page"), bar(...bs), out, s, el("p", { class: "dim" }, "Typical values, without DNS and without the time the server needs.")); draw();
  };

  /* ------------------------------------------------------------ week 5 */
  W.bits = box => {
    const V = [128, 64, 32, 16, 8, 4, 2, 1], on = V.map(() => 0), s = say(), big = el("span", { class: "big" }, "0"), goal = el("b"); let target = 192, won = 0;
    const bs = V.map((v, i) => btn("", () => { on[i] ^= 1; draw(); }));
    const draw = () => { const n = V.reduce((a, v, i) => a + v * on[i], 0); bs.forEach((b, i) => { b.innerHTML = `<small>${V[i]}</small>${on[i]}`; b.classList.toggle("on", !!on[i]); b.setAttribute("aria-pressed", !!on[i]); b.setAttribute("aria-label", `Bit worth ${V[i]}: ${on[i]}`); }); big.textContent = n; goal.textContent = target; if (n === target) { won++; set(s, `<b>${target}.</b> ${V.filter((v, i) => on[i]).join(" + ") || "All off"}. Solved: ${won}.`); } };
    box.append(el("p", { class: "q" }, "Make this number: ", goal), el("div", { class: "bits" }, bs), el("p", {}, "Now: ", big), bar(btn("New number", () => { target = pick([10, 172, 168, 224, 240, 77, 100, 129, 255, 45, 200].filter(x => x !== target)); on.fill(0); set(s, ""); draw(); }, "go")), s); draw();
  };

  W.prefix = box => {
    let p = 24; const a = el("input", { type: "text", value: "192.168.10.25", "aria-label": "Your address" }), b = el("input", { type: "text", value: "192.168.10.200", "aria-label": "Other address" }), g = el("div", { class: "b32", "aria-hidden": "true" }), s = say(), lab = el("b");
    const draw = () => {
      const x = num(a.value), y = num(b.value); lab.textContent = "/" + p; if (x === null || y === null) return set(s, "Type two addresses, such as 192.168.10.25.");
      const bits = x.toString(2).padStart(32, "0"); g.replaceChildren(...[0, 8, 16, 24].map(o => el("span", {}, [...bits.slice(o, o + 8)].map((c, i) => el("i", { class: o + i < p ? "net" : "" }, c)))));
      const n = netOf(x, p), same = n === netOf(y, p); set(s, `Network <b>${ip(n)}/${p}</b>, places for <b>${(size(p) - 2).toLocaleString("en")}</b> devices.<br>${ip(y)} is ${same ? "in the <b>same network</b>: they talk directly." : "in <b>another network</b>: the packet goes to the gateway."}`);
    };
    box.append(q("Move the border between street and house"), bar(el("label", {}, "Me ", a), el("label", {}, "Other device ", b)), el("label", {}, "Prefix ", lab, range(8, 30, 24, v => { p = v; draw(); }, "Prefix")), g, el("p", { class: "dim" }, "Blue: network. White: host."), s); [a, b].forEach(n => n.addEventListener("input", draw)); draw();
  };

  W.v6 = box => {
    let ok = 0, all = 0; const s = say(), qx = el("code"), o = bar();
    const next = () => {
      const h = () => (rnd(65520) + 16).toString(16), k = 2 + rnd(3), head = ["2001", "db8", h()], tail = Array.from({ length: 5 - k }, h), full = [...head, ...Array(k).fill("0"), ...tail];
      const right = head.join(":") + "::" + tail.join(":"), bad1 = head.join(":") + ":" + tail.join(":"), bad2 = head[0] + "::" + head[2] + "::" + tail.join(":");
      qx.textContent = full.map(x => x.padStart(4, "0")).join(":"); set(s, "");
      const bs = shuffle([[right, "Right. One :: for the row of zeros, and leading zeros may go."], [bad1, "The zeros are gone without a sign. Now there are too few parts."], [bad2, "Two :: are not allowed. Nobody knows how many zeros belong to each."]]).map(([t, w], i) => { const b = btn(t, () => { all++; const good = t === right; if (good) ok++; bs.forEach(z => { z.disabled = true; if (z.textContent === right) z.classList.add("good"); }); if (!good) b.classList.add("bad"); set(s, `<b>${ok} of ${all}.</b> ${w}`); }); return b; });
      o.replaceChildren(...bs);
    };
    box.append(q("Which short form is right?"), el("p", {}, qx), o, s, bar(btn("Next address", next, "go"))); next();
  };

  /* ------------------------------------------------------------ week 6 */
  const map256 = () => { const c = Array.from({ length: 256 }, () => el("i")); return [el("div", { class: "map", "aria-hidden": "true" }, c), c]; };
  W.cut = box => {
    let p = 24; const [m, c] = map256(), s = say(), lab = el("b"), list = el("div", { class: "tiles" });
    const draw = () => { const z = size(p), n = 256 / z; lab.textContent = `/${p}`; c.forEach((x, i) => { x.className = `c${Math.floor(i / z) % 6}` + (i % z === 0 || i % z === z - 1 ? " edge" : ""); x.title = `.${i}`; }); set(s, `<b>${n} network${n > 1 ? "s" : ""}</b> with ${z} addresses each: <b>${z - 2} for devices</b>. Lost to names and broadcasts: ${n * 2}.`); list.replaceChildren(...Array.from({ length: Math.min(n, 8) }, (_, i) => el("span", { class: `tile c${i % 6}` }, `.${i * z} to .${i * z + z - 1}`)), n > 8 ? el("span", { class: "dim" }, `and ${n - 8} more`) : ""); };
    box.append(q("192.168.1.0/24: 256 squares, 256 addresses"), el("div", { class: "cols" }, m, el("div", {}, el("label", {}, "Cut with ", lab, range(24, 30, 24, v => { p = v; draw(); }, "Prefix")), s, list))); draw();
  };

  W.drill = box => {
    let a, p, k, streak = 0; const s = say(), ask = el("p", { class: "q" }), inp = el("input", { type: "text", inputmode: "numeric", "aria-label": "Your answer" }), pre = el("span"), best = el("b", {}, store.get("streak") || 0), now = el("b", {}, 0);
    const Q = [["the network address", () => netOf(a, p) % 256], ["the broadcast address", () => (netOf(a, p) + size(p) - 1) % 256], ["the first address for a device", () => (netOf(a, p) + 1) % 256], ["the last address for a device", () => (netOf(a, p) + size(p) - 2) % 256], ["the number of devices that fit", () => size(p) - 2]];
    const next = () => { p = 25 + rnd(6); a = num(pick(["192.168.1", "10.0.5", "172.16.8", "192.168.40"]) + "." + rnd(256)); k = rnd(5); ask.textContent = `${ip(a)}/${p}: what is ${Q[k][0]}?`; pre.textContent = k === 4 ? "" : ip(a).replace(/\d+$/, ""); inp.value = ""; };
    const check = () => {
      if (!inp.value.trim()) return; const r = Q[k][1](), n = netOf(a, p) % 256, z = size(p), good = +inp.value.split(".").pop() === r; streak = good ? streak + 1 : 0; now.textContent = streak; if (streak > (store.get("streak") || 0)) { store.set("streak", streak); best.textContent = streak; }
      set(s, `<b>${good ? (streak === 10 ? "Ten in a row. Impressive." : "Right.") : `Not quite. It is ${k === 4 ? r : "." + r}.`}</b> Block size ${z}: network .${n}, next network ${n + z > 255 ? "after .255" : "." + (n + z)}, broadcast .${n + z - 1}.`); next(); inp.focus({ preventScroll: true });
    };
    box.append(ask, bar(pre, inp, btn("Check", check, "go")), s, el("p", {}, "Streak: ", now, ". Your record: ", best, ".")); inp.addEventListener("keydown", e => { if (e.key === "Enter") check(); }); next();
  };

  /* ------------------------------------------------------------ week 7 */
  W.vlsm = box => {
    const NAMES = ["Cinema", "Food court", "Fashion store", "Coffee shop", "Bookshop", "Phone kiosk", "Cameras", "Router line"], [m, c] = map256(), s = say(), rows = el("div"); let T, use;
    const fit = n => { for (let p = 30; p >= 24; p--) if (size(p) - 2 >= n) return p; };
    const fresh = () => { do { T = [50 + rnd(12), 22 + rnd(8), 22 + rnd(8), 8 + rnd(6), 3 + rnd(3), 2].map((n, i) => ({ name: i === 5 ? "Router line" : null, need: n, p: null, at: null })); } while (T.reduce((a, t) => a + size(fit(t.need)), 0) > 200); const nm = shuffle(NAMES.slice(0, 7)); T.forEach((t, i) => { t.name = t.name || nm[i]; }); T = shuffle(T); use = Array(256).fill(-1); set(s, "Needs include the router. Who goes first?"); draw(); };
    const place = (i, p) => {
      const t = T[i], z = size(p); if (z - 2 < t.need) return set(s, `<b>${t.name} does not fit.</b> /${p} has ${z - 2} places, but ${t.need} are needed.`);
      for (let a = 0; a + z <= 256; a += z) if (use.slice(a, a + z).every(x => x < 0)) { t.p = p; t.at = a; use.fill(i, a, a + z); draw(); const left = T.filter(x => x.at === null).length; let run = 0, big = 0; use.forEach(x => { run = x < 0 ? run + 1 : 0; big = Math.max(big, run); });
        const w = T.reduce((q, x) => q + (x.at === null ? 0 : size(x.p) - size(fit(x.need))), 0); return set(s, left ? `${t.name} gets <b>192.168.10.${a}/${p}</b>.` : `<b>Mall open.</b> Longest free row: ${big} addresses. ${w ? `You gave away ${w} addresses more than needed. Growth or waste? Have a reason.` : "Every tenant has the tightest fit. Is there room to grow?"}`); }
      set(s, `<b>No clean place for a /${p}.</b> There may be enough free squares, but not in one block. Remove a tenant and try another order.`);
    };
    const draw = () => {
      c.forEach((x, i) => { x.className = use[i] < 0 ? "" : `c${use[i] % 6}` + (i === T[use[i]].at || i === T[use[i]].at + size(T[use[i]].p) - 1 ? " edge" : ""); });
      rows.replaceChildren(...T.map((t, i) => { const sel = el("select", { "aria-label": `Prefix for ${t.name}` }, [25, 26, 27, 28, 29, 30].map(p => el("option", { value: p, selected: p === 27 }, "/" + p))); return el("div", { class: "rule" }, el("i", { class: `dot c${i % 6}` }), el("span", {}, el("b", {}, t.name), ` needs ${t.need}`), t.at === null ? el("div", { class: "bar", style: "margin:0" }, sel, btn("Place", () => place(i, +sel.value), "go")) : el("div", { class: "bar", style: "margin:0" }, el("span", {}, `.${t.at}/${t.p}`), btn("Remove", () => { use = use.map(x => x === i ? -1 : x); t.at = t.p = null; set(s, ""); draw(); }))); }));
    };
    box.append(q("192.168.10.0/24. Give everyone a place"), el("div", { class: "cols" }, m, rows), s, bar(btn("New tenants", fresh))); fresh();
  };
})();
