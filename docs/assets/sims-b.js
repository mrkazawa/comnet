/* Simulations of modules 3 and 4 */
(() => {
  "use strict";
  const { W, el, sv, btn, say, q, bar, range, set, rnd, pick, shuffle, wait, move, calm } = window.CN, { ip, num, netOf } = window.CN.net;

  /* ------------------------------------------------------------ week 9 */
  W.dhcp = box => {
    let pool = 10, lease = 8, hour = 0, id = 0, away = 0, L = [], busy = false; const s = say(), msgs = el("div", { class: "chat" }), tiles = el("div", { class: "tiles" }), lp = el("b"), ll = el("b"), clock = el("b");
    const draw = () => { lp.textContent = pool; ll.textContent = `${lease} h`; clock.textContent = `${8 + hour}:00`; tiles.replaceChildren(...Array.from({ length: pool }, (_, i) => { const x = L.find(l => l.i === i); return el("span", { class: "tile" + (x ? (x.gone ? " yel" : " blu") : "") }, `.${i + 10}${x ? (x.gone ? " left" : ` guest ${x.g}`) : " free"}`); })); };
    const free = () => { for (let i = 0; i < pool; i++) if (!L.some(l => l.i === i)) return i; return -1; };
    const join = quiet => { const i = free(), g = ++id; if (i < 0) { away++; if (!quiet) { msgs.replaceChildren(el("p", {}, `Guest ${g}: Discover. Is there an address for me?`), el("p", { class: "no" }, "Silence. The pool is empty.")); set(s, `<b>Guest ${g} stays offline</b> and gets 169.254.x.x.`); } return null; } L.push({ i, g, end: hour + lease, stay: hour + 1, gone: false }); return [i, g]; };
    const one = async () => { if (busy) return; busy = true; msgs.replaceChildren(); const r = join(false); if (r) { const a = `192.168.10.${r[0] + 10}`; for (const [w, t] of [["guest", `Guest ${r[1]}: Discover. Is there an address for me?`], ["router", `Router: Offer. You can have ${a}.`], ["guest", `Guest ${r[1]}: Request. Yes, ${a} please.`], ["router", `Router: Acknowledge. Yours for ${lease} hours. Gateway and DNS: 192.168.10.1.`]]) { msgs.append(el("p", { class: w }, t)); await wait(420); } set(s, ""); } draw(); busy = false; };
    const tick = () => { hour++; L.forEach(l => { if (hour >= l.stay) l.gone = true; }); L = L.filter(l => !(l.gone && hour >= l.end)); };
    const day = async () => { if (busy) return; busy = true; reset(); msgs.replaceChildren(); for (let h = 0; h < 8; h++) { for (let k = 0; k < 6; k++) join(true); draw(); set(s, `Hour ${h + 1}. Six new guests. Turned away so far: <b>${away}</b>.`); await wait(520); if (h < 7) tick(); } draw(); set(s, away ? `<b>${away} of 48 guests stayed offline.</b> Many addresses belong to guests who left. Change the lease or the pool.` : `<b>All 48 guests were online</b>, with only ${pool} addresses.`); busy = false; };
    const reset = () => { hour = id = away = 0; L = []; draw(); };
    box.append(q("Six guests per hour, each stays one hour"), el("div", { class: "cols" }, el("label", {}, "Addresses in the pool: ", lp, range(6, 40, 10, v => { pool = v; reset(); }, "Pool size")), el("label", {}, "Lease time: ", ll, range(1, 24, 8, v => { lease = v; reset(); }, "Lease in hours"))), bar(btn("One guest arrives", one), btn("Run a whole day", day, "go")), msgs, s, el("p", {}, "Time ", clock, ". Blue: in use. Yellow: guest left, address still reserved."), tiles); draw();
  };

  /* ------------------------------------------------------------ week 10 */
  W.route = box => {
    const R = [["10.0.0.0", 8, "Head office"], ["10.20.0.0", 16, "Branch Malang"], ["10.20.30.0", 24, "Cameras Malang"], ["192.168.10.0", 24, "This shop"], ["0.0.0.0", 0, "Internet"]]; let d, ok = 0, all = 0; const s = say(), ask = el("p", { class: "q" });
    const bin = (a, p) => { const b = num(a).toString(2).padStart(32, "0"); return b.slice(0, p); };
    const bs = R.map(([n, p, t], i) => btn("", () => { const fit = R.map(([a, b], k) => [k, b, netOf(num(d), b) === num(a)]).filter(x => x[2]), best = fit.sort((a, b) => b[1] - a[1])[0][0]; all++; if (i === best) ok++; bs.forEach((b, k) => { b.disabled = true; if (k === best) b.classList.add("good"); }); if (i !== best) bs[i].classList.add("bad"); const f = fit.map(([k]) => `${R[k][0]}/${R[k][1]}`); set(s, `<b>${ok} of ${all}.</b> ${f.length > 1 ? `${f.length} signs fit: ${f.join(", ")}. The most exact one wins: <b>/${R[best][1]}</b>.` : "Only the default route fits. Off to the internet."}`); }));
    const next = () => { d = pick([() => `10.20.30.${rnd(254) + 1}`, () => `10.20.${rnd(20) + 40}.${rnd(254) + 1}`, () => `10.${rnd(150) + 50}.1.${rnd(254) + 1}`, () => `192.168.10.${rnd(254) + 1}`, () => `192.168.${rnd(100) + 20}.8`, () => `${pick([8, 142, 203, 104])}.${rnd(200)}.7.1`])(); ask.textContent = `A packet for ${d}. Which way?`; bs.forEach((b, i) => { b.disabled = false; b.className = ""; b.innerHTML = `<code>${R[i][0]}/${R[i][1]}</code> to <b>${R[i][2]}</b>`; }); set(s, ""); };
    box.append(ask, el("div", { class: "opts" }, bs), s, bar(btn("Next packet", next, "go"))); next();
  };

  W.failover = box => {
    const P = { shop: [80, 130], a: [330, 55], b: [330, 205], net: [600, 130] }, up = { a: true, b: true }; let chk = true, use = "a", sent = 0, got = 0, silent = 0, alive = true; const s = say(), st = el("p");
    const svg = sv("svg", { viewBox: "0 0 700 260", class: "sim", role: "img", "aria-label": "A shop with two lines to the internet" }), line = {}, cut = {};
    for (const k of ["a", "b"]) { line[k] = sv("path", { d: `M${P.shop}L${P[k]}L${P.net}`, class: "wire" }); cut[k] = sv("text", { x: (P.shop[0] + P[k][0]) / 2, y: (P.shop[1] + P[k][1]) / 2 + 8, class: "cross", "text-anchor": "middle" }, "✕"); svg.append(line[k], cut[k]); }
    const node = (p, t, u, c) => svg.append(sv("rect", { x: p[0] - 72, y: p[1] - 25, width: 144, height: 50, rx: 7, class: c }), sv("text", { x: p[0], y: p[1] - 2, class: "tt", "text-anchor": "middle" }, t), sv("text", { x: p[0], y: p[1] + 15, class: "tt sm", "text-anchor": "middle" }, u)); 
    node(P.shop, "Your shop", "192.168.10.0/24", "t-y"); node(P.a, "Main line", "distance 1", "t-b"); node(P.b, "Backup line", "distance 2", "t-b"); node(P.net, "Internet", "payment server", "t-v");
    const show = () => { for (const k of ["a", "b"]) { cut[k].style.display = up[k] ? "none" : ""; line[k].classList.toggle("live", use === k && up[k]); line[k].classList.toggle("dead", !up[k]); } st.textContent = `Sent ${sent}, answered ${got}, lost ${sent - got}.`; };
    const decide = () => { if (!chk) { use = "a"; return; } if (use === "a" && !up.a) { silent++; if (silent >= 3) { use = "b"; set(s, "<b>The main line is silent. The router changes to the backup.</b>"); } } else if (use === "b" && up.a) { use = "a"; silent = 0; set(s, "<b>The main line is back.</b> The lower distance wins again."); } else silent = 0; };
    const ping = async () => { if (!alive) return; decide(); show(); const k = use, d = sv("circle", { r: 8, class: "p-y" }), ok = up[k]; svg.append(d); sent++; const mid = [(P.shop[0] + P[k][0]) / 2, (P.shop[1] + P[k][1]) / 2]; if (ok) { await move(d, [P.shop, P[k], P.net], 700); got++; } else { await move(d, [P.shop, mid], 250); d.setAttribute("class", "p-r"); await wait(200); } d.remove(); show(); };
    const bt = (k, n) => { const b = btn(`Cut the ${n} line`, () => { up[k] = !up[k]; b.textContent = `${up[k] ? "Cut" : "Repair"} the ${n} line`; if (!up.a && !up.b) set(s, "<b>Both lines are down.</b> Now it is time for the phone."); else if (!up.a) set(s, chk ? "Snip. The router waits a moment to be sure." : "Snip. The router does not notice and keeps sending into the dead line."); show(); }); return b; };
    const c = btn("Check gateway: on", () => { chk = !chk; c.textContent = `Check gateway: ${chk ? "on" : "off"}`; c.classList.toggle("on", chk); c.setAttribute("aria-pressed", chk); silent = 0; }, "on");
    let timer; const auto = on => { clearInterval(timer); if (on) timer = setInterval(ping, 900); };
    box.append(q("Payments run all the time. Cut a line"), svg, bar(bt("a", "main"), bt("b", "backup"), c, calm.matches ? btn("Send a payment", ping, "go") : null), st, s);
    if (!calm.matches) new IntersectionObserver(e => auto(e[0].isIntersecting)).observe(box); show();
  };

  /* ------------------------------------------------------------ week 11 */
  W.nat = box => {
    const D = [["Cashier", "192.168.10.11"], ["Owner's phone", "192.168.10.12"], ["Guest laptop", "192.168.10.13"]], PUB = "203.0.113.5"; let T = [], port = 40001, open = false; const s = say(), tb = el("div"), log = el("div", { class: "chat" });
    const draw = () => tb.replaceChildren(el("b", {}, "Notes of the router (NAT table)"), el("div", { class: "tiles" }, T.length || open ? [...(open ? [el("span", { class: "tile grn" }, "fixed: port 443 to 192.168.10.5")] : []), ...T.map(t => el("span", { class: "tile" }, `port ${t.port} belongs to ${t.ip}:${t.sp}`))] : el("span", { class: "dim" }, "Empty")));
    const out = async ([n, a]) => { const sp = 50000 + rnd(9000), t = { ip: a, sp, port: port++ }; log.replaceChildren(el("p", { class: "guest" }, `${n}: from ${a}:${sp}, to the web server`)); await wait(500); T.push(t); T = T.slice(-5); draw(); log.append(el("p", { class: "router" }, `Router writes a note, and sends it as ${PUB}:${t.port}`)); await wait(600); log.append(el("p", { class: "guest" }, `Web server answers to ${PUB}:${t.port}. It never saw ${a}.`)); await wait(600); log.append(el("p", { class: "router" }, `Router looks at the note, and gives it to ${n}.`)); set(s, ""); };
    const knock = p => { const hit = T.find(t => t.port === p); log.replaceChildren(el("p", { class: "guest" }, `Stranger: hello ${PUB}, port ${p}?`), p === 443 && open ? el("p", { class: "router" }, "Fixed note found: goes to your server 192.168.10.5. Everything else stays closed.") : el("p", { class: "no" }, hit ? "This port is in use, but the stranger is not the one we asked." : "No note, no way in.")); };
    const o = btn("Open port 443 for my server: off", () => { open = !open; o.textContent = `Open port 443 for my server: ${open ? "on" : "off"}`; o.classList.toggle("on", open); o.setAttribute("aria-pressed", open); draw(); });
    box.append(q(`Three devices, one public address: ${PUB}`), bar(...D.map(d => btn(`${d[0]} opens a website`, () => out(d)))), bar(btn("A stranger knocks on port 443", () => knock(443)), o), log, tb, s); draw();
  };

  W.fw = box => {
    const R = [["Accept answers to our own questions", (c) => c.est ? 1 : null, 1], ["Accept internet to web server, port 443", c => c.f === "net" && c.t === "web" && c.p === 443 ? 1 : null, 1], ["Drop guest to staff", c => c.f === "guest" && c.t === "staff" ? 0 : null, 0], ["Accept guest and staff to internet", c => c.f !== "net" && c.t === "net" ? 1 : null, 1], ["Drop everything else", () => 0, 0]];
    const C = [["Answer to the cashier's bank page", { f: "net", t: "staff", est: true }, 1], ["Customer opens your web shop, port 443", { f: "net", t: "web", p: 443 }, 1], ["Stranger tries the router login", { f: "net", t: "router", p: 8291 }, 0], ["Guest opens Instagram", { f: "guest", t: "net" }, 1], ["Guest opens the cashier's folder", { f: "guest", t: "staff" }, 0], ["Stranger tries the web server, port 22", { f: "net", t: "web", p: 22 }, 0]];
    let o = [4, 2, 0, 3, 1]; const list = el("div"), res = el("div"), s = say();
    const mv = (i, k) => { const j = i + k; if (j < 0 || j > 4) return; [o[i], o[j]] = [o[j], o[i]]; draw(); res.replaceChildren(); set(s, "Order changed. Send the traffic again."); };
    const draw = () => list.replaceChildren(...o.map((x, i) => el("div", { class: "rule" }, el("b", {}, i + 1), el("span", { class: R[x][2] ? "acc" : "drp" }, R[x][0]), el("div", { class: "bar", style: "margin:0" }, el("button", { type: "button", "aria-label": `Move rule ${i + 1} up`, on: { click: () => mv(i, -1) } }, "Up"), el("button", { type: "button", "aria-label": `Move rule ${i + 1} down`, on: { click: () => mv(i, 1) } }, "Down")))));
    const run = () => { let good = 0; res.replaceChildren(...C.map(([t, c, want]) => { const i = o.findIndex(x => R[x][1](c) !== null), v = R[o[i]][1](c), ok = v === want; good += ok; return el("div", { class: "item" }, el("span", {}, t), el("span", { class: "tile " + (ok ? "blu" : "red") }, `${v ? "Accepted" : "Dropped"} by rule ${i + 1}${ok ? "" : ", wrong"}`)); })); set(s, good === C.length ? "<b>The shop works, and strangers stay out.</b> Notice: the last rule catches everything you forgot." : `<b>${good} of ${C.length} right.</b> Look at which rule caught the wrong ones. It stands too high.`); };
    box.append(q("Put the rules in an order that works"), list, bar(btn("Send traffic", run, "go")), res, s); draw();
  };

  /* ------------------------------------------------------------ week 13 */
  const WF = window.CN.wifi = { cols: 20, rows: 12, walls: [[8, 0, 8, 7, 9], [13, 5, 20, 5, 5], [13, 5, 13, 8, 5]], nb: { x: 21.5, y: 2, ch: 6 } };
  const cross = (a, b, c, d, e, f, g, h) => { const o = (p, q, r, s, t, u) => (r - p) * (u - q) - (s - q) * (t - p); return o(a, b, c, d, e, f) * o(a, b, c, d, g, h) < 0 && o(e, f, g, h, a, b) * o(e, f, g, h, c, d) < 0; };
  WF.quality = (ax, ay, ch, band, x, y) => {
    const rssi = (sx, sy) => { const d = Math.max(.7, Math.hypot(sx - x, sy - y)); let r = -(band === 5 ? 43 : 36) - 24 * Math.log10(d); for (const [a, b, c, e, l] of WF.walls) if (cross(sx, sy, x, y, a, b, c, e)) r -= band === 5 ? l * 1.7 : l; return r; };
    const me = rssi(ax, ay); let noise = -92; if (band !== 5) { const over = Math.max(0, 1 - Math.abs(ch - WF.nb.ch) / 5); if (over > 0) noise = Math.max(noise, rssi(WF.nb.x, WF.nb.y) - 4 + 10 * Math.log10(over)); }
    const snr = me - noise; return me > -67 && snr > 20 ? 2 : me > -76 && snr > 10 ? 1 : 0;
  };
  WF.score = (ax, ay, ch, band) => { let g = 0; for (let r = 0; r < WF.rows; r++) for (let c = 0; c < WF.cols; c++) g += WF.quality(ax, ay, ch, band, c + .5, r + .5) === 2; return Math.round(g / (WF.cols * WF.rows) * 100); };
  W.wifi = box => {
    let ax = 2, ay = 10, ch = 6, band = 2; const k = 34, s = say(), svg = sv("svg", { viewBox: `0 0 ${WF.cols * k + 116} ${WF.rows * k}`, class: "sim floor", role: "img", "aria-label": "Floor plan of a shop with signal quality" }), cells = [];
    for (let r = 0; r < WF.rows; r++) for (let c = 0; c < WF.cols; c++) { const x = sv("rect", { x: c * k, y: r * k, width: k - 1, height: k - 1 }); cells.push([x, c + .5, r + .5]); svg.append(x); }
    WF.walls.forEach(([a, b, c, d]) => svg.append(sv("path", { d: `M${a * k} ${b * k}L${c * k} ${d * k}`, class: "wall" })));
    [["Cashier", 1.6, 1.2], ["Guests", 10.4, 1.2], ["Kitchen", 1.6, 5], ["Storage", 14.6, 11.2]].forEach(([t, x, y]) => svg.append(sv("text", { x: x * k, y: y * k, class: "tx" }, t)));
    svg.append(sv("text", { x: WF.cols * k + 6, y: 3.4 * k, class: "tx sm" }, "Neighbour"), sv("text", { x: WF.cols * k + 6, y: 3.9 * k, class: "tx sm" }, "channel 6"), sv("circle", { cx: WF.cols * k + 28, cy: 2 * k, r: 11, class: "t-r" }));
    const ap = sv("g", { class: "ap", tabindex: 0, role: "button", "aria-label": "Access point. Use the arrow keys to move it" }, sv("circle", { r: 24, class: "halo" }), sv("circle", { r: 13, class: "t-b" }), sv("text", { y: 4, class: "tt sm", "text-anchor": "middle" }, "AP")); svg.append(ap);
    const chs = [1, 6, 11].map(n => btn(`Channel ${n}`, () => { ch = n; draw(); })), bnd = [[2, "2.4 GHz"], [5, "5 GHz"]].map(([n, t]) => btn(t, () => { band = n; draw(); }));
    const draw = () => { ap.setAttribute("transform", `translate(${ax * k} ${ay * k})`); cells.forEach(([x, c, r]) => { x.setAttribute("class", "q" + WF.quality(ax, ay, ch, band, c, r)); }); chs.forEach((b, i) => { b.classList.toggle("go", [1, 6, 11][i] === ch && band === 2); b.disabled = band === 5; }); bnd.forEach((b, i) => { b.classList.toggle("go", [2, 5][i] === band); b.setAttribute("aria-pressed", [2, 5][i] === band); }); const g = WF.score(ax, ay, ch, band); set(s, `<span class="big">${g}%</span> of the shop is green. ${g >= 85 ? "<b>Your guests will come back.</b>" : band === 5 ? "Fast, but short. A second access point would help." : ch === 6 ? "The neighbour uses your channel." : "Try another place: high, open, in the middle."}`); };
    const at = e => { const r = svg.getBoundingClientRect(), v = (WF.cols * k + 60) / r.width; ax = Math.max(.5, Math.min(WF.cols - .5, (e.clientX - r.left) * v / k)); ay = Math.max(.5, Math.min(WF.rows - .5, (e.clientY - r.top) * v / k)); draw(); };
    let drag = false; ap.addEventListener("pointerdown", e => { drag = true; ap.setPointerCapture(e.pointerId); e.preventDefault(); }); ap.addEventListener("pointermove", e => drag && at(e)); ap.addEventListener("pointerup", () => { drag = false; });
    ap.addEventListener("keydown", e => { const m = { ArrowLeft: [-.5, 0], ArrowRight: [.5, 0], ArrowUp: [0, -.5], ArrowDown: [0, .5] }[e.key]; if (!m) return; e.preventDefault(); ax = Math.max(.5, Math.min(WF.cols - .5, ax + m[0])); ay = Math.max(.5, Math.min(WF.rows - .5, ay + m[1])); draw(); });
    box.append(q("Goal: 85% green with one access point"), svg, bar(...bnd, ...chs), s, el("p", { class: "dim" }, "A simple model. Real walls surprise you, so always measure.")); draw();
  };

  W.vlan = box => {
    let split = false, wall = false; const s = say(), res = el("div"), mk = (t, f) => { const b = btn("", () => { f(); draw(); }); b.t = t; return b; };
    const a = mk("Own subnet for guests", () => { split = !split; if (!split) wall = false; }), b = mk("Firewall between guests and staff", () => { wall = !wall; });
    const draw = () => { [[a, split], [b, wall]].forEach(([x, v]) => { x.textContent = `${x.t}: ${v ? "on" : "off"}`; x.classList.toggle("on", v); x.setAttribute("aria-pressed", v); }); b.disabled = !split;
      const T = [["Guest opens a website", true, true], ["Guest hears the broadcasts of the cashier", !split, false], ["Guest opens the cashier's folder", !split || !wall, false], ["Infected guest laptop attacks the camera", !split || !wall, false]];
      res.replaceChildren(...T.map(([t, can, want]) => el("div", { class: "item" }, el("span", {}, t), el("span", { class: "tile " + (can === want ? "blu" : "red") }, can ? "Possible" : "Not possible"))));
      set(s, split && wall ? "<b>Guests have internet, and nothing else.</b>" : split ? "Two rooms, but the door between them is open. The router happily connects them." : "Everybody sits in the same room."); };
    box.append(q("What can a guest do?"), bar(a, b), res, s); draw();
  };

  /* ------------------------------------------------------------ week 14 */
  W.qos = box => {
    let load = 40, vip = false, Q = [], n = 0, hist = [], acc = 0; const s = say(), lane = el("div", { class: "lane", "aria-hidden": "true" }), svg = sv("svg", { viewBox: "0 0 600 90", class: "sim", role: "img", "aria-label": "Waiting time of the video call" }), lab = el("b"), num2 = el("span", { class: "big" }, "0 ms"), CAP = 10;
    const step = () => { n++; Q.push({ c: 1, t: n }); acc += load / 10; while (acc >= 1) { acc--; Q.push({ c: 0, t: n }); } if (Q.length > 70) { for (let i = Q.length - 1; Q.length > 70 && i >= 0; i--) if (!Q[i].c || !vip) Q.splice(i, 1); }
      if (vip) Q.sort((a, b) => b.c - a.c || a.t - b.t); const pos = Q.findIndex(x => x.c && x.t === n), ms = pos < 0 ? 300 : 10 + Math.max(0, Math.floor(pos / CAP) * 40); Q.splice(0, CAP); hist.push(ms); hist = hist.slice(-60); draw(); };
    const draw = () => { lane.replaceChildren(...Q.slice(0, 60).map(x => el("i", { class: x.c ? "y" : "" }))); const m = hist[hist.length - 1] || 0; num2.textContent = `${m} ms`; svg.replaceChildren(sv("path", { d: "M0 45H600", class: "lim" }), sv("text", { x: 4, y: 40, class: "tx sm" }, "150 ms: a call starts to feel bad"), sv("path", { class: "gr", d: "M" + (hist.length ? hist : [0]).map((v, i) => `${i * 10.1} ${86 - Math.min(290, v) / 290 * 80}`).join("L") })); lab.textContent = `${load + 10}%`; set(s, load + 10 <= 100 ? "The line is not full. Priority changes nothing." : vip ? "<b>The line is full, but the call passes.</b> The download just takes longer." : m > 150 ? "<b>The call waits behind the download.</b> Your customer hears a robot." : "The line is full. The queue is growing."); };
    const b = btn("VIP lane: off", () => { vip = !vip; b.textContent = `VIP lane: ${vip ? "on" : "off"}`; b.classList.toggle("on", vip); b.setAttribute("aria-pressed", vip); });
    let timer; box.append(q("A video call (yellow) and a download (grey) share one line"), el("label", {}, "The line is used at ", lab, range(10, 140, 40, v => { load = v; draw(); }, "Download traffic in percent", 10)), bar(b, calm.matches ? btn("Next moment", step, "go") : null), lane, el("p", {}, "Waiting time of the call: ", num2), svg, s); draw();
    if (!calm.matches) new IntersectionObserver(e => { clearInterval(timer); if (e[0].isIntersecting) timer = setInterval(step, 260); }).observe(box);
  };

  W.vpn = box => {
    let on = false; const s = say(), c = el("div", { class: "cols" }), b = btn("VPN: off", () => { on = !on; draw(); });
    const draw = () => { b.textContent = `VPN: ${on ? "on" : "off"}`; b.classList.toggle("on", on); b.setAttribute("aria-pressed", on); const card = (t, x) => el("div", { class: "zone" }, el("b", {}, t), el("p", {}, el("code", {}, x)));
      c.replaceChildren(card("Branch one sends", "stock.db: 14 sneakers, buy price Rp 410,000"), card("The providers in between see", on ? "UDP 13231 to 203.0.113.9: x8Kq0vZ7…Rt2m" : "to 203.0.113.9: stock.db: 14 sneakers, buy price Rp 410,000"), card("Branch two gets", "stock.db: 14 sneakers, buy price Rp 410,000")); set(s, on ? "<b>They see that you talk to branch two, not what you say.</b>" : "The database has no encryption of its own. Everyone on the way can read along."); };
    box.append(q("Branch one sends the stock list to branch two"), bar(b), c, s); draw();
  };

  /* ------------------------------------------------------------ week 15 */
  const F = [
    ["Cable or Wi-Fi", "The cable is loose", "\"The cashier is dead. The tablets work.\"", { light: "No light at the port.", ipc: "Media disconnected.", gw: "General failure.", net: "General failure.", dns: "No answer.", other: "Other devices are fine." }],
    ["Address (DHCP)", "The pool is empty", "\"New guests cannot get online. The old ones can.\"", { light: "Signal is good.", ipc: "169.254.20.7", gw: "No answer.", net: "No answer.", dns: "No answer.", other: "Devices from this morning work." }],
    ["Router to provider", "The provider has an outage", "\"No internet. The printer still works.\"", { light: "Light is on.", ipc: "192.168.10.24, gateway .1", gw: "Reply, 1 ms.", net: "No answer.", dns: "No answer.", other: "Same problem on every device." }],
    ["DNS", "The DNS server is down", "\"No website opens. But the video call is still running!\"", { light: "Light is on.", ipc: "192.168.10.24, gateway .1", gw: "Reply, 1 ms.", net: "Reply, 21 ms.", dns: "Request timed out.", other: "Same problem on every device." }],
    ["The website itself", "The supplier's website has an error", "\"I cannot order! The supplier's page is broken.\"", { light: "Light is on.", ipc: "192.168.10.24, gateway .1", gw: "Reply, 1 ms.", net: "Reply, 21 ms.", dns: "supplier.example is 198.51.100.7", other: "Every other site opens." }],
    ["The line is full", "A backup is filling the line", "\"Everything is so slow since lunch.\"", { light: "Light is on.", ipc: "192.168.10.24, gateway .1", gw: "Reply, 1 ms.", net: "Reply, 480 ms. Some are lost.", dns: "Works, after 3 seconds.", other: "Slow on every device." }]];
  W.ticket = box => {
    const T = [["light", "Look at cable and signal"], ["ipc", "ipconfig"], ["gw", "ping the gateway"], ["net", "ping 1.1.1.1"], ["dns", "nslookup the site"], ["other", "Ask: what about others?"]]; let f, used, solved = 0, total = 0, last = -1; const s = say(), call = el("p", { class: "q" }), log = el("div", { class: "term" }), ts = T.map(([k, t]) => btn(t, () => { used++; ts.find(b => b.k === k).disabled = true; log.append(el("p", {}, el("b", {}, "> " + t), el("br"), f[3][k])); }));
    ts.forEach((b, i) => { b.k = T[i][0]; }); const as = F.map(x => btn(x[0], () => { as.forEach(b => { b.disabled = true; }); ts.forEach(b => { b.disabled = true; }); const ok = x === f; if (ok) { solved++; total += used; } as[F.indexOf(f)].classList.add("good"); if (!ok) as[F.indexOf(x)].classList.add("bad"); set(s, `<b>${ok ? "Solved" : "Not the cause"}.</b> ${f[1]}. ${ok ? `You used ${used} test${used === 1 ? "" : "s"}. ${used === 0 ? "Lucky guess, or experience?" : used <= 2 ? "Like a professional." : "Try to need fewer next time."}` : "Read the test results again: where is the border between works and does not work?"}<br>Solved: ${solved}.${solved ? ` Average: ${(total / solved).toFixed(1)} tests.` : ""}`); }));
    const next = () => { let i; do { i = rnd(F.length); } while (i === last); last = i; f = F[i]; used = 0; call.textContent = f[2]; log.replaceChildren(); set(s, ""); [...as, ...ts].forEach(b => { b.disabled = false; b.classList.remove("good", "bad"); }); };
    box.append(call, el("b", {}, "Test"), bar(...ts), log, el("b", {}, "Where is the problem?"), bar(...as), s, bar(btn("Next ticket", next, "go"))); next();
  };
})();
