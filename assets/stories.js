/* The nine animated stories. Only content: devices, cables, steps. The player is stage.js.
   Node: [drawing, x, y, name, second line]. Move: "parcel:from>via>to". Table row: [cell, cell, mark], mark is hit, no, bad, new. */
(() => {
  "use strict";
  const S = window.CN.stories, { el, btn } = window.CN;

  /* ================================================================ week 2: the switch learns */
  {
    const nodes = { tab: ["tablet", 120, 112, "Tablet", "MAC 4A:02 · port 1"], pri: ["printer", 740, 112, "Printer", "MAC 7E:20 · port 2"], cam: ["camera", 120, 302, "Camera", "MAC C4:11 · port 3"], lap: ["laptop", 740, 302, "Laptop", "MAC 33:9B · port 4"], sw: ["switch", 430, 210, "Switch"] };
    const links = ["tab sw", "pri sw", "cam sw", "lap sw"], T = "MAC table of the switch";
    const D = { tab: ["Tablet", "4A:02", 1], pri: ["Printer", "7E:20", 2], cam: ["Camera", "C4:11", 3], lap: ["Laptop", "33:9B", 4] };
    const nm = id => `${D[id][0]} ${D[id][1]}`;
    const order = { f: [nm("pri"), nm("tab")], d: "Order 17: two lattes" }, reply = { f: [nm("tab"), nm("pri")], d: "Printed" };
    const send = (a, b, tbl) => {
      const know = tbl[b], old = tbl[a], row = (x, m) => [nm(x), `port ${D[x][2]}`, m], ids = Object.keys(tbl), show = { f: [nm(b), nm(a)], d: "A message" };
      const steps = [{ t: `${D[a][0]} sends a frame to ${D[b][0]}.`, put: { a: [a, "frame"] }, on: a, show, tb: [T, ...ids.map(x => row(x, "dim"))] },
        { t: old ? `The switch knows the sender already: port ${D[a][2]}.` : `The switch reads the sender and writes: ${D[a][0]} is on port ${D[a][2]}.`, mv: [`a:${a}>sw`], on: "sw", tb: [T, ...ids.filter(x => x !== a).map(x => row(x, "dim")), row(a, old ? "hit" : "new")] }];
      tbl[a] = 1; const rest = Object.keys(D).filter(x => x !== a), all = Object.keys(tbl);
      if (know) steps.push({ t: `It knows the receiver: <b>only port ${D[b][2]}</b> gets the frame.`, mv: [`a:sw>${b}`], on: b, tb: [T, ...all.map(x => row(x, x === b ? "hit" : "dim"))] });
      else steps.push({ t: `It does not know ${D[b][0]}, so <b>all other ports</b> get a copy. Now let ${D[b][0]} send something back.`, mv: [rest.map((x, i) => `${"abc"[i]}:sw>${x}`)], x: rest.map((x, i) => (x === b ? "" : "abc"[i])).filter(Boolean).join(" "), on: b, tb: [T, ...all.map(x => row(x, "dim"))] });
      return steps;
    };
    S.switch = { nodes, links, scenes: [
      { name: "First frame", steps: [
        { t: "The tablet has an order for the printer. The frame carries two MAC addresses: receiver and sender.", put: { a: ["tab", "frame", "Order"] }, on: "tab", show: order, tb: [T] },
        { t: "The switch reads the <b>sender</b> first and writes it down: the tablet is on port 1.", mv: ["a:tab>sw"], on: "sw", tb: [T, [nm("tab"), "port 1", "new"]] },
        { ask: { q: "The printer is not in the table. Where does the switch send the frame?", o: ["To all other ports", "Nowhere, it throws the frame away", "To the router"] }, t: "All other ports get a copy. This is <b>flooding</b>.", mv: [["a:sw>pri", "b:sw>cam", "c:sw>lap"]], on: "pri cam lap" },
        { t: "The camera and the laptop see a MAC address that is not theirs. They drop the copy. The printer prints.", x: "b c", on: "pri" }] },
      { name: "The answer", steps: [
        { t: "The printer answers. Sender and receiver change places.", put: { a: ["pri", "frame", "Printed"] }, on: "pri", show: reply, ch: "f", tb: [T, [nm("tab"), "port 1"]] },
        { t: "Again the switch learns from the sender: the printer is on port 2.", mv: ["a:pri>sw"], on: "sw", tb: [T, [nm("tab"), "port 1"], [nm("pri"), "port 2", "new"]] },
        { ask: { q: "Who gets this frame?", o: ["Only the tablet", "Everyone again", "The tablet and the camera"] }, t: "The tablet is in the table: port 1, and nobody else. The network is quiet.", mv: ["a:sw>tab"], on: "tab", tb: [T, [nm("tab"), "port 1", "hit"], [nm("pri"), "port 2"]] }] },
      { name: "Your turn", steps: [{ t: "Choose a sender and a receiver. Can you make the switch stop flooding?", on: "sw", show: null, tb: [T] }],
        free: ({ bar, sc, load, play }) => {
          let tbl = {}; const pick = (v, lab) => el("select", { "aria-label": lab }, Object.keys(D).map(x => el("option", { value: x, selected: x === v }, D[x][0]))), from = pick("tab", "From"), to = pick("pri", "To"), first = sc.steps;
          bar.append(el("span", {}, "From"), from, el("span", {}, "to"), to, btn("Send", () => { if (from.value === to.value) { sc.steps = [{ ...first[0], t: "Choose two different devices.", tb: [T, ...Object.keys(tbl).map(x => [nm(x), `port ${D[x][2]}`])] }]; return load(); } sc.steps = send(from.value, to.value, tbl); load(); play(); }, "go"),
            btn("Restart the switch", () => { tbl = {}; sc.steps = [{ ...first[0], t: "The table is empty again." }]; load(); }));
        } }] };
  }

  /* ================================================================ week 2: ARP */
  {
    const nodes = { tab: ["tablet", 110, 190, "Tablet", "10.0.0.11"], sw: ["switch", 420, 200, "Switch"], pri: ["printer", 740, 108, "Printer", "10.0.0.20"], lap: ["laptop", 740, 298, "Laptop", "10.0.0.12"] };
    const links = ["tab sw", "pri sw", "lap sw"], T = "ARP table of the tablet", M = "3C:2A:F4:09:7E:20";
    S.arp = { nodes, links, scenes: [
      { name: "Who has this address?", steps: [
        { t: "The tablet wants to print. It knows the printer's IP address, but not the MAC address. Its frame has no receiver yet.", put: { a: ["tab", "frame", "Order"] }, on: "tab", show: { f: ["?", "Tablet 4A:02"], i: ["10.0.0.20", "10.0.0.11"], d: "Order 17" }, tb: [T, ["10.0.0.20", "?", "bad"]] },
        { ask: { q: "The tablet must ask for the MAC address. Whom can it ask?", o: ["Everyone in the local network", "Only the printer", "The DNS server"] }, t: "It asks everyone: <b>Who has 10.0.0.20?</b> The address FF:FF:FF:FF:FF:FF means: all devices here. This is a broadcast.", rm: "a", k: { q: ["frame", "Who has 10.0.0.20?"], r: ["frame", ""] }, mv: ["q:tab>sw", ["q:sw>pri", "r:sw>lap"]], on: "pri lap", show: { f: ["FF:FF:FF:FF:FF:FF", "Tablet 4A:02"], d: "ARP: who has 10.0.0.20? Tell 10.0.0.11" }, ch: "f d" },
        { t: "The laptop is not 10.0.0.20 and stays silent. The printer is.", x: "r", on: "pri" },
        { t: "Only the printer answers, straight to the tablet: <b>That is me, and this is my MAC address.</b>", k: { q: ["frame", "That is me"] }, mv: ["q:pri>sw>tab"], on: "tab", show: { f: ["Tablet 4A:02", "Printer 7E:20"], d: `ARP: 10.0.0.20 is at ${M}` }, ch: "f d", tb: [T, ["10.0.0.20", M, "new"]] },
        { t: "Now the order has a complete address and goes straight to the printer. The tablet remembers the pair for a while.", k: { q: ["frame", "Order"] }, mv: ["q:tab>sw>pri"], on: "pri", show: { f: ["Printer 7E:20", "Tablet 4A:02"], i: ["10.0.0.20", "10.0.0.11"], d: "Order 17" }, ch: "f", tb: [T, ["10.0.0.20", M, "hit"]] }] },
      { name: "Someone lies", nodes: { ...nodes, lap: ["stranger", 740, 330, "Stranger", "10.0.0.66"] }, steps: [
        { t: "ARP has no password. A stranger in the same network sends a false answer: <b>10.0.0.20 is me.</b>", k: { q: ["bad", "10.0.0.20 is me"] }, mv: ["q:lap>sw>tab"], on: "tab", show: { f: ["Tablet 4A:02", "Stranger 66:66"], d: "ARP: 10.0.0.20 is at the stranger" }, tb: [T, ["10.0.0.20", M]] },
        { t: "The tablet believes it and changes its table.", gone: "q", on: "tab", tb: [T, ["10.0.0.20", "Stranger 66:66", "bad"]] },
        { t: "The next order goes to the wrong person. This is why guests get their own network, and why we encrypt.", k: { a: ["frame", "Order"] }, mv: ["a:tab>sw>lap"], on: "lap", show: { f: ["Stranger 66:66", "Tablet 4A:02"], i: ["10.0.0.20", "10.0.0.11"], d: "Order 18" }, ch: "f" }] }] };
  }

  /* ================================================================ week 3: DNS, then the page */
  {
    const T = "Memory of the resolver", web = "203.0.113.80";
    const row = m => ["kopisenja.id", web, m];
    S.web = { scenes: [
      { name: "Find the address", nodes: { ph: ["phone", 80, 215, "Your phone"], res: ["server", 330, 225, "Resolver", "1.1.1.1"], root: ["names", 740, 78, "Root server"], id: ["names", 740, 208, ".id server"], own: ["names", 740, 338, "Name server", "of kopisenja.id"] }, links: ["ph res", "res root", "res id", "res own"], steps: [
        { t: "You type <b>kopisenja.id</b>. The phone needs a number, so it asks its resolver.", k: { a: ["ip", "kopisenja.id?"] }, mv: ["a:ph>res"], on: "res", show: { i: ["1.1.1.1", "your phone"], p: ["53, DNS", "a free port"], d: "What is the address of kopisenja.id?" }, tb: [T] },
        { t: "The resolver does not know it yet. It asks the root server, which only knows the big groups: <b>Ask the .id server.</b>", k: { a: ["ip", "Ask .id"] }, out: [{ i: ["root server", "resolver"], p: ["53, DNS", "a free port"], d: "What is the address of kopisenja.id?" }, "kopisenja.id?"], mv: ["a:res>root", "a:root>res"], on: "res", show: { i: ["resolver", "root server"], p: ["a free port", "53, DNS"], d: "I do not know. Ask the .id server" }, ch: "d", tb: [T, [".id", "known", "new"]] },
        { t: "The .id server knows who is responsible: <b>Ask the name server of kopisenja.id.</b>", k: { a: ["ip", "Ask its owner"] }, out: [{ i: [".id server", "resolver"], p: ["53, DNS", "a free port"], d: "What is the address of kopisenja.id?" }, "kopisenja.id?"], mv: ["a:res>id", "a:id>res"], on: "res", show: { i: ["resolver", ".id server"], p: ["a free port", "53, DNS"], d: "Ask the name server of kopisenja.id" }, ch: "d", tb: [T, [".id", "known"], ["kopisenja.id", "name server known", "new"]] },
        { t: `This server has the answer: <b>${web}</b>.`, k: { a: ["ip", web] }, out: [{ i: ["name server", "resolver"], p: ["53, DNS", "a free port"], d: "What is the address of kopisenja.id?" }, "kopisenja.id?"], mv: ["a:res>own", "a:own>res"], on: "res", show: { i: ["resolver", "name server"], p: ["a free port", "53, DNS"], d: `kopisenja.id is ${web}. Remember it for 300 seconds` }, ch: "d", tb: [T, [".id", "known"], row("new")] },
        { t: "The phone gets the number. Now it can open the page.", mv: ["a:res>ph"], on: "ph", show: { i: ["your phone", "1.1.1.1"], p: ["a free port", "53, DNS"], d: `kopisenja.id is ${web}` } },
        { ask: { q: "One minute later, a friend asks the same resolver for kopisenja.id. How many servers does the resolver ask?", o: ["None, it remembers", "One, the .id server", "Three, as before"] }, t: "None. The answer is still in its memory, so it comes back at once.", gone: "a", on: "res", tb: [T, [".id", "known"], row("hit")], show: null }] },
      { name: "Open the page", nodes: { ph: ["phone", 80, 165, "Your phone"], ap: ["ap", 270, 165, "Cafe Wi-Fi"], net: ["cloud", 500, 165, "Internet"], srv: ["server", 760, 170, "Web server", web] }, links: ["ph ap air", "ap net", "net srv"], steps: [
        { t: "First a hello. TCP asks: <b>are you there?</b> (SYN)", k: { a: ["ip", "SYN"] }, mv: ["a:ph>ap>net>srv"], on: "srv", show: { i: [web, "your phone"], p: ["443, HTTPS", "52011"], d: "none, only the hello" }, tb: ["What the cafe owner sees", ["To", web], ["Content", "nothing yet"]] },
        { t: "The server says: <b>yes, and are you?</b> (SYN-ACK) The phone confirms with its next packet. (ACK)", k: { a: ["ip", "SYN-ACK"] }, mv: ["a:srv>net>ap>ph"], on: "ph", show: { i: ["your phone", web], p: ["52011", "443, HTTPS"], d: "none, only the hello" }, ch: "i p" },
        { t: "Now TLS. The server proves its name with a certificate, and both sides agree on a secret key.", k: { a: ["ip", "TLS"] }, out: [{ i: [web, "your phone"], p: ["443, HTTPS", "52011"], d: "Hello, I want kopisenja.id" }, "TLS"], mv: ["a:ph>ap>net>srv", "a:srv>net>ap>ph"], on: "ph srv", show: { i: ["your phone", web], p: ["52011", "443, HTTPS"], d: "Certificate for kopisenja.id" }, ch: "d", tb: ["What the cafe owner sees", ["To", web], ["Name of the site", "kopisenja.id", "new"]] },
        { ask: { q: "The phone asks for the page with your order. What can the cafe owner read?", o: ["The name of the site, not the order", "Everything", "Nothing, not even the name"] }, t: "The order travels in a locked parcel. The cafe owner sees <b>where</b> you go, not <b>what</b> you do.", k: { a: ["seal", "a8F…x2"] }, mv: ["a:ph>ap>net>srv"], on: "ap srv", show: { i: [web, "your phone"], p: ["443, HTTPS", "52011"], d: "a8F0…x2 (encrypted)" }, ch: "d", tb: ["What the cafe owner sees", ["To", web], ["Name of the site", "kopisenja.id"], ["Order", "a8F0…x2, unreadable", "hit"]] },
        { t: "The page comes back, also locked. Only your phone has the key.", mv: ["a:srv>net>ap>ph"], on: "ph", show: { i: ["your phone", web], p: ["52011", "443, HTTPS"], d: "9kQ2…7m (encrypted)" } }] }] };
  }

  /* ================================================================ week 9: DHCP */
  {
    const T = "Leases of the router", R = "192.168.10.1", G = "192.168.10.10", all = "FF:FF:FF:FF:FF:FF";
    const nodes = { g: ["phone", 110, 175, "Guest phone"], ap: ["ap", 420, 175, "Access point"], r: ["router", 740, 175, "Router", R] }, links = ["g ap air", "ap r"];
    S.dhcp = { nodes, links, scenes: [
      { name: "A guest arrives", steps: [
        { t: "The phone joins the Wi-Fi. It has no address, no gateway and no DNS server.", on: "g", show: null, tb: [T, ["192.168.10.10", "free"], ["192.168.10.11", "free"]] },
        { t: "<b>Discover.</b> The phone calls to everyone: is there an address for me?", k: { a: ["frame", "Discover"] }, mv: ["a:g>ap>r"], on: "r", show: { f: [all, "Phone 5E:33"], i: ["255.255.255.255", "0.0.0.0"], p: ["67, DHCP server", "68"], d: "Discover" } },
        { t: `<b>Offer.</b> The router has a free one: ${G}.`, k: { a: ["frame", "Offer .10"] }, mv: ["a:r>ap>g"], on: "g", show: { f: ["Phone 5E:33", "Router 0B:C4"], i: [G, R], p: ["68", "67, DHCP server"], d: `Offer: ${G}` }, ch: "f i d", tb: [T, ["192.168.10.10", "offered to 5E:33", "new"], ["192.168.10.11", "free"]] },
        { ask: { q: "The phone accepts with a Request. It sends it to everyone, not only to this router. Why?", o: ["Other routers may have made an offer too", "It forgot who made the offer", "A Request must be loud"] }, t: "<b>Request.</b> Everyone hears which offer was taken. Others can take their offer back.", k: { a: ["frame", "Request .10"] }, mv: ["a:g>ap>r"], on: "r", show: { f: [all, "Phone 5E:33"], i: ["255.255.255.255", "0.0.0.0"], p: ["67, DHCP server", "68"], d: `Request: ${G}, please` }, ch: "f i d" },
        { t: "<b>Acknowledge.</b> The phone gets four things: address, mask, gateway and DNS server. And an end time.", k: { a: ["frame", "Acknowledge"] }, mv: ["a:r>ap>g"], on: "g", show: { f: ["Phone 5E:33", "Router 0B:C4"], i: [G, R], p: ["68", "67, DHCP server"], d: `${G}/24, gateway ${R}, DNS ${R}, 1 hour` }, ch: "f i d", tb: [T, ["192.168.10.10", "5E:33, 1 hour", "new"], ["192.168.10.11", "free"]] },
        { t: "After half of the time, the phone asks to keep its address. If the guest has left, nobody asks, and the address becomes free.", gone: "a", on: "g", show: null, tb: [T, ["192.168.10.10", "5E:33, 30 minutes left", "hit"], ["192.168.10.11", "free"]] }] },
      { name: "The pool is empty", nodes: { ...nodes, g: ["laptop", 110, 175, "Guest laptop"] }, steps: [
        { t: "A busy evening. All addresses are given away, and one more guest arrives.", on: "g", show: null, tb: [T, ["192.168.10.10", "in use"], ["192.168.10.11", "in use"]] },
        { t: "Discover arrives, but the router has nothing to offer. It stays silent.", k: { a: ["frame", "Discover"] }, mv: ["a:g>ap>r"], x: "a", on: "r", show: { f: [all, "Laptop 33:9B"], i: ["255.255.255.255", "0.0.0.0"], p: ["67, DHCP server", "68"], d: "Discover" } },
        { t: "The laptop gives itself <b>169.254.20.7</b>. When you see 169.254, think: no answer from DHCP. Make the pool larger or the lease shorter.", on: "g", show: null, tb: ["Address of the laptop", ["Address", "169.254.20.7", "bad"], ["Gateway", "none", "bad"], ["Internet", "none", "bad"]] }] },
      { name: "A second router answers", nodes: { g: ["phone", 110, 200, "Guest phone"], ap: ["switch", 420, 210, "Switch"], r: ["router", 740, 105, "Shop router", R], bad: ["router", 740, 298, "Router from home", "192.168.1.1"] }, links: ["g ap", "ap r", "ap bad"], steps: [
        { t: "Someone connects a router from home, to have more ports. It has its own DHCP server. The guest calls: Discover.", k: { a: ["frame", "Discover"], b: ["frame", ""] }, mv: ["a:g>ap", ["a:ap>r", "b:ap>bad"]], on: "r bad", show: { f: [all, "Phone 5E:33"], i: ["255.255.255.255", "0.0.0.0"], p: ["67, DHCP server", "68"], d: "Discover" }, tb: ["Offers for the phone"] },
        { t: "Both routers answer. The wrong one is faster.", k: { b: ["bad", "Offer"] }, mv: ["b:bad>ap>g"], on: "g", show: { f: ["Phone 5E:33", "Router from home"], i: ["192.168.1.50", "192.168.1.1"], p: ["68", "67, DHCP server"], d: "192.168.1.50, gateway 192.168.1.1" }, ch: "f i d", tb: ["Offers for the phone", ["Router from home", "gateway 192.168.1.1", "bad"], ["Shop router", "too late"]] },
        { t: "The phone uses the wrong gateway and has no internet. If <b>some</b> guests are offline, look at their gateway first.", gone: "a b", on: "g", show: null }] }] };
  }

  /* ================================================================ week 10: routing */
  {
    const nodes = { lap: ["laptop", 75, 175, "Laptop", "192.168.10.24"], sw: ["switch", 245, 175, "Switch"], r1: ["router", 430, 175, "Shop router", "192.168.10.1"], r2: ["router", 615, 175, "Office router", "10.0.0.2"], srv: ["server", 785, 180, "File server", "192.168.20.5"] };
    const links = ["lap sw", "sw r1", "r1 r2", "r2 srv"], zones = [[8, 14, 340, 262, "192.168.10.0/24"], [696, 14, 156, 262, "192.168.20.0/24"]];
    const I = ["192.168.20.5", "192.168.10.24"], B = ["192.168.10.24", "192.168.20.5"], A = "Laptop 33:9B", r1a = "Shop router 0B:C4", r1b = "Shop router 0B:C5", r2a = "Office router 41:07", r2b = "Office router 41:08", V = "Server 5E:33", d = "Ping: are you there?", e = "Ping: yes, I am";
    const T1 = "Routes of the shop router", T2 = "Routes of the office router", n10 = "192.168.10.0/24", n0 = "10.0.0.0/30", n20 = "192.168.20.0/24";
    const start = [
      { t: "The server is not in the network of the laptop. So the laptop gives the packet to its <b>gateway</b>, the shop router.", put: { a: ["lap", "frame", "Ping"] }, on: "lap", show: { f: [r1a, A], i: [...I, "TTL 64"], d }, tb: ["The laptop checks", [n10, "my network", "no"], ["everything else", "gateway 192.168.10.1", "hit"]] },
      { t: "The switch only reads the MAC address and forwards the frame. It changes nothing.", mv: ["a:lap>sw"], on: "sw", tb: ["MAC table of the switch", [A, "port 1"], [r1a, "port 5", "hit"]] }];
    S.route = { nodes, links, zones, scenes: [
      { name: "Normal day", steps: [...start,
        { t: "The frame was for the router, so it opens it and throws the frame away. The IP address is not its own. It looks in its route table.", k: { a: ["ip", "Ping"] }, mv: ["a:sw>r1"], on: "r1", show: { f: 0, i: [...I, "TTL 64"], d }, ch: "f", tb: [T1, [n10, "connected"], [n0, "connected"], [n20, "via 10.0.0.2", "hit"]] },
        { ask: { q: "The router sends the packet to the office router. What does it change?", o: ["The MAC addresses and the TTL", "The IP addresses", "Nothing"] }, t: "A <b>new frame</b> with new MAC addresses, and the TTL goes down by one. The IP addresses stay the same.", k: { a: ["frame", "Ping"] }, mv: ["a:r1>r2"], on: "r2", show: { f: [r2a, r1b], i: [...I, "TTL 63"], d }, ch: "f i" },
        { t: "The office router does the same: open, look up, new frame. The server is in its own network.", mv: ["a:r2>srv"], on: "srv", show: { f: [V, r2b], i: [...I, "TTL 62"], d }, ch: "f i", tb: [T2, [n0, "connected"], [n20, "connected", "hit"], [n10, "via 10.0.0.1"]] },
        { t: "The server answers. The answer needs its own way back: every router looks in its own table again.", k: { a: ["frame", "Answer"] }, mv: ["a:srv>r2>r1>sw>lap"], on: "lap", show: { f: [A, r1a], i: [...B, "TTL 62"], d: e }, ch: "f i d", tb: [T2, [n0, "connected"], [n20, "connected"], [n10, "via 10.0.0.1", "hit"]] }] },
      { name: "No route to the office", steps: [...start,
        { t: "The shop router looks in its table. No line fits 192.168.20.5, and there is no default route.", k: { a: ["ip", "Ping"] }, mv: ["a:sw>r1"], on: "r1", show: { f: 0, i: [...I, "TTL 64"], d }, ch: "f", tb: [T1, [n10, "connected", "no"], [n0, "connected", "no"], [n20, "no route", "bad"]] },
        { t: "It drops the packet. The cables are fine and the server is fine. One missing line stops everything.", x: "a", on: "r1" },
        { t: "The router tells the laptop: <b>network unreachable</b>. The sender of this message is your clue: look at 192.168.10.1.", k: { b: ["frame", "Unreachable"] }, mv: ["b:r1>sw>lap"], on: "lap", show: { f: [A, r1a], i: ["192.168.10.24", "192.168.10.1", "TTL 64"], d: "Network unreachable" }, ch: "f i d", tb: ["The laptop shows", ["Reply from", "192.168.10.1"], ["Message", "network unreachable", "bad"]] }] },
      { name: "No way back", steps: [
        { t: "Now the shop router has its route again. The ping reaches the server without a problem.", put: { a: ["lap", "frame", "Ping"] }, mv: ["a:lap>sw>r1>r2>srv"], on: "srv", show: { f: [V, r2b], i: [...I, "TTL 62"], d }, tb: [T1, [n10, "connected"], [n0, "connected"], [n20, "via 10.0.0.2", "hit"]] },
        { ask: { q: "The laptop still shows: request timed out. The packet arrived. What is wrong?", o: ["The office router has no route back", "The server is off", "The laptop has a wrong gateway"] }, t: "The answer stops at the office router. It does not know 192.168.10.0/24.", k: { a: ["frame", "Answer"] }, mv: ["a:srv>r2"], x: "a", on: "r2", show: { f: 0, i: [...B, "TTL 64"], d: e }, ch: "f i d", tb: [T2, [n0, "connected", "no"], [n20, "connected", "no"], [n10, "no route", "bad"]] },
        { t: "A conversation needs a route in <b>both</b> directions. If a ping gets no answer, check the router at the other side too.", on: "r1 r2" }] }] };
  }

  /* ================================================================ week 10: failover */
  {
    const nodes = { c: ["laptop", 75, 195, "Cashier"], r: ["router", 265, 195, "Shop router"], a: ["router", 510, 105, "Provider A", "main line"], b: ["router", 510, 290, "Provider B", "backup line"], s: ["server", 775, 200, "Payment server"] };
    const links = ["c r", "r a", "r b", "a s", "b s"], T = "Default routes of the shop router", ra = (m, s = "in use") => ["via A, distance 1", s, m], rb = (m, s = "waits") => ["via B, distance 2", s, m], show = { i: ["payment server", "cashier"], d: "Payment, Rp 48,000" };
    S.failover = { nodes, links, scenes: [
      { name: "The cable is cut", steps: [
        { t: "Two default routes. The lower <b>distance</b> wins, so all payments use provider A.", k: { a: ["ip", "Payment"] }, mv: ["a:c>r>a>s"], on: "s", show, tb: [T, ra("hit"), rb("dim")] },
        { t: "A digger cuts the cable at the shop. The light on the port goes out. The router removes the route at once.", gone: "a", cut: "r-a", on: "r", show: null, tb: [T, ra("bad", "gone"), rb("new", "in use")] },
        { t: "The next payment uses provider B. The customer notices almost nothing.", k: { b: ["ip", "Payment"] }, mv: ["b:c>r>b>s"], on: "s", show, tb: [T, ra("bad", "gone"), rb("hit", "in use")] },
        { ask: { q: "The cable is repaired. Which line does the next payment use?", o: ["Provider A, the lower distance wins again", "Provider B, because it works", "Both at the same time"] }, t: "The route via A comes back, and the lower distance wins again.", rm: "b", cut: "", k: { a: ["ip", "Payment"] }, mv: ["a:c>r>a>s"], on: "s", tb: [T, ra("hit"), rb("dim")] }] },
      { name: "The provider is silent", steps: [
        { t: "This time the cable is fine, but the router of provider A hangs. The light on the port is still on.", off: "a", on: "r", show: null, tb: [T, ra("hit"), rb("dim")] },
        { ask: { q: "The shop router has no check gateway. What happens to the next payment?", o: ["It goes to provider A and is lost", "It takes provider B", "It waits in the router"] }, t: "Lost. For the router, the cable has a link, so the route looks good.", k: { a: ["ip", "Payment"] }, mv: ["a:c>r>a"], x: "a", on: "r", show },
        { t: "The next payment is lost too, and the next. A good backup line is waiting, and nobody tells the router to use it.", put: { b: ["c", "ip", "Payment"] }, mv: ["b:c>r>a"], x: "b", on: "r" }] },
      { name: "With check gateway", steps: [
        { t: "<b>Check gateway: ping.</b> Every 10 seconds the router asks provider A: are you there? A answers.", k: { a: ["ip", "Yes"] }, out: [{ i: ["provider A", "shop router"], d: "Ping: are you there?" }, "Are you there?"], mv: ["a:r>a", "a:a>r"], on: "r", show: { i: ["shop router", "provider A"], d: "Ping: yes, I am" }, tb: [T, ra("hit"), rb("dim")] },
        { t: "Provider A hangs. Two pings in a row get no answer.", off: "a", k: { a: ["ip", "Are you there?"] }, mv: ["a:r>a"], x: "a", on: "r", show: { i: ["provider A", "shop router"], d: "Ping: are you there?" } },
        { t: "Now the router knows. It stops using route A, and route B takes over. This took about 20 to 30 seconds.", on: "r", show: null, tb: [T, ra("bad", "no answer"), rb("new", "in use")] },
        { t: "Payments work again. In the lab you measure how long your failover takes.", k: { b: ["ip", "Payment"] }, mv: ["b:c>r>b>s"], on: "s", show, tb: [T, ra("bad", "no answer"), rb("hit", "in use")] },
        { t: "The router keeps asking provider A. When A answers again, the main line comes back by itself.", rm: "b", off: "", k: { a: ["ip", "Yes"] }, out: [{ i: ["provider A", "shop router"], d: "Ping: are you there?" }, "Are you there?"], mv: ["a:r>a", "a:a>r"], on: "r", show: { i: ["shop router", "provider A"], d: "Ping: yes, I am" }, tb: [T, ra("new"), rb("dim")] }] }] };
  }

  /* ================================================================ week 11: NAT */
  {
    const PUB = "203.0.113.5", W = "198.51.100.7", T = "Notes of the router (NAT table)";
    const nodes = { c: ["laptop", 90, 112, "Cashier", "192.168.10.11"], p: ["phone", 90, 320, "Owner's phone", "192.168.10.12"], r: ["router", 370, 215, "Router", `outside: ${PUB}`], n: ["cloud", 575, 215, "Internet"], w: ["server", 780, 220, "Web server", W] };
    const links = ["c r", "p r", "r n", "n w"], zones = [[8, 10, 215, 418, "Private addresses"]], n1 = m => ["192.168.10.11 : 50123", `${PUB} : 50123`, m], n2 = m => ["192.168.10.12 : 50123", `${PUB} : 61002`, m], page = "Open the menu page", back = "Here is the page";
    S.nat = { nodes, links, zones, scenes: [
      { name: "Out and back", steps: [
        { t: "The cashier opens a website. The sender is a private address. On the internet, nobody can answer to it.", k: { a: ["ip", "Request"] }, mv: ["a:c>r"], on: "r", show: { i: [W, "192.168.10.11"], p: ["443", "50123"], d: page }, tb: [T] },
        { ask: { q: "The web server must be able to answer. Which sender does the router write on the packet?", o: ["Its own public address", "192.168.10.11, as before", "The address of the web server"] }, t: "The router writes its own public address, and keeps a <b>note</b>. This is masquerade.", mv: ["a:r>n>w"], on: "w", show: { i: [W, PUB], p: ["443", "50123"], d: page }, ch: "i", tb: [T, n1("new")] },
        { t: "Now the phone opens the same website. By chance it uses the same port number, 50123.", rm: "a", k: { b: ["ip", "Request"] }, mv: ["b:p>r"], on: "r", show: { i: [W, "192.168.10.12"], p: ["443", "50123"], d: page } },
        { t: "Same public address, but the router chooses <b>another port</b>. So the two notes stay different.", mv: ["b:r>n>w"], on: "w", show: { i: [W, PUB], p: ["443", "61002"], d: page }, ch: "i p", tb: [T, n1(), n2("new")] },
        { t: "The answer comes back to the public address, port 61002.", k: { b: ["ip", "Answer"] }, mv: ["b:w>n>r"], on: "r", show: { i: [PUB, W], p: ["61002", "443"], d: back }, ch: "i p d" },
        { ask: { q: "Who gets this answer?", o: ["The owner's phone", "The cashier", "Both"] }, t: "The note for port 61002 says: 192.168.10.12, port 50123. The router writes it back and delivers.", mv: ["b:r>p"], on: "p", show: { i: ["192.168.10.12", W], p: ["50123", "443"], d: back }, ch: "i p", tb: [T, n1(), n2("hit")] }] },
      { name: "A stranger knocks", nodes: { ...nodes, w: ["stranger", 780, 225, "Stranger", "192.0.2.66"] }, steps: [
        { t: `A stranger sends a packet to ${PUB}, port 443.`, k: { a: ["bad", "Hello?"] }, mv: ["a:w>n>r"], on: "r", show: { i: [PUB, "192.0.2.66"], p: ["443", "40404"], d: "Hello?" }, tb: [T, n1(), n2()] },
        { t: "No note fits. The router does not know a device inside for it, so the packet stops here.", x: "a", on: "r", tb: [T, n1("no"), n2("no")] },
        { t: "But the <b>router itself</b> can still be reached from outside. NAT is not a firewall. You need both.", on: "r", show: null }] },
      { name: "Port forwarding", nodes: { ...nodes, p: ["server", 90, 322, "Your web server", "192.168.10.5"], w: ["phone", 780, 210, "Customer", "198.51.100.23"] }, steps: [
        { t: "Your web server is inside. You write a <b>fixed note</b>: port 443 always belongs to 192.168.10.5.", on: "r p", show: null, tb: [T, [`${PUB} : 443`, "192.168.10.5 : 443", "new"]] },
        { t: "A customer opens your web shop. The packet goes to your public address.", k: { a: ["ip", "Request"] }, mv: ["a:w>n>r"], on: "r", show: { i: [PUB, "198.51.100.23"], p: ["443", "55010"], d: "Show me the shop" }, tb: [T, [`${PUB} : 443`, "192.168.10.5 : 443", "hit"]] },
        { ask: { q: "What does the router change now?", o: ["The receiver", "The sender", "Both"] }, t: "It changes the <b>receiver</b> to the server inside. The sender stays, so the server knows its customer.", mv: ["a:r>p"], on: "p", show: { i: ["192.168.10.5", "198.51.100.23"], p: ["443", "55010"], d: "Show me the shop" }, ch: "i" },
        { t: "On the way back, the router writes its public address again. The customer never sees 192.168.10.5.", k: { a: ["ip", "Answer"] }, mv: ["a:p>r>n>w"], on: "w", show: { i: ["198.51.100.23", PUB], p: ["55010", "443"], d: "Welcome" }, ch: "i p d" }] }] };
  }

  /* ================================================================ week 11: firewall */
  {
    const T = "Rules, read from the top", RU = ["Accept answers to our own questions", "Accept internet to web server, port 443", "Drop guest to staff", "Accept guest and staff to internet", "Drop everything else"];
    const rules = (hit, verdict = "hit", order = [0, 1, 2, 3, 4]) => [T, ...order.map((r, i) => [`${i + 1}. ${RU[r]}`, i < hit ? "no" : i === hit ? verdict : "dim"])];
    const nodes = { g: ["phone", 90, 100, "Guest", "192.168.20.15"], c: ["laptop", 90, 305, "Cashier", "192.168.10.11"], r: ["router", 400, 210, "Router with firewall"], n: ["server", 760, 110, "Website", "on the internet"], w: ["server", 760, 320, "Your web server", "192.168.30.5"] };
    const links = ["g r", "c r", "r n", "r w"], stranger = { ...nodes, n: ["stranger", 760, 118, "Stranger", "on the internet"] };
    S.firewall = { nodes, links, scenes: [
      { name: "A guest goes online", steps: [
        { t: "A guest opens a website. At the router, the firewall compares the packet with rule 1. It is a new question, not an answer. Next rule.", k: { a: ["ip", "Request"] }, mv: ["a:g>r"], on: "r", show: { i: ["website", "guest"], p: ["443", "51000"], d: "New connection" }, tb: rules(0, "no") },
        { t: "Rules 2 and 3 do not fit either: the packet does not go to the web server and not to the staff.", on: "r", tb: rules(2, "no") },
        { t: "Rule 4 fits: <b>accept</b>. The packet may pass, and the firewall remembers this connection.", mv: ["a:r>n"], on: "n", tb: rules(3) },
        { ask: { q: "The website answers. Which rule lets the answer in?", o: ["Rule 1, it answers our own question", "Rule 4, guest and internet", "Rule 5"] }, t: "Rule 1. Without it, questions go out and no answer comes back.", k: { a: ["ip", "Answer"] }, mv: ["a:n>r>g"], on: "g", show: { i: ["guest", "website"], p: ["51000", "443"], d: "Part of a known connection" }, ch: "i p d", tb: rules(0) }] },
      { name: "A stranger tries", nodes: stranger, steps: [
        { t: "A stranger tries remote control on your web server: port 22.", k: { a: ["bad", "Port 22"] }, mv: ["a:n>r"], on: "r", show: { i: ["your web server", "stranger"], p: ["22, SSH", "40404"], d: "Let me log in" }, tb: rules(-1) },
        { t: "Not an answer. Rule 2 is only for port 443. Rules 3 and 4 are for our own people.", on: "r", tb: rules(3, "no") },
        { t: "Rule 5 catches everything that nobody allowed: <b>drop</b>. This last rule protects you from what you forgot.", x: "a", on: "r", tb: rules(4, "bad") },
        { t: "But port 443 is open for everybody. Rule 2 opens this one door.", put: { b: ["n", "ip", "Port 443"] }, mv: ["b:n>r>w"], on: "w", show: { i: ["your web server", "anybody"], p: ["443, HTTPS", "55010"], d: "Show me the shop" }, ch: "i p d", tb: rules(1) }] },
      { name: "A guest is curious", steps: [
        { t: "The same guest tries the folder on the cashier's computer.", k: { a: ["bad", "Open folder"] }, mv: ["a:g>r"], on: "r", show: { i: ["192.168.10.11", "192.168.20.15"], p: ["445, files", "51001"], d: "Show me your files" }, tb: rules(-1) },
        { ask: { q: "Which rule decides?", o: ["Rule 3, drop guest to staff", "Rule 4, accept guest to internet", "Rule 1, it is an answer"] }, t: "Rule 3: <b>drop</b>. This works because guests have their own network. In one shared network, the packet would never pass the router.", x: "a", on: "r", tb: rules(2, "bad") }] },
      { name: "Wrong order", steps: [
        { t: "Somebody moves the last rule to the top. The cashier opens the bank page.", k: { a: ["ip", "Bank"] }, mv: ["a:c>r"], on: "r", show: { i: ["bank", "cashier"], p: ["443", "50222"], d: "New connection" }, tb: rules(-1, "hit", [4, 0, 1, 2, 3]) },
        { t: "The first rule that fits decides, and this one fits everything. All traffic stops, although the four good rules are still there.", x: "a", on: "r", tb: rules(0, "bad", [4, 0, 1, 2, 3]) }] }] };
  }

  /* ================================================================ week 14: VPN */
  {
    const nodes = { a: ["laptop", 75, 195, "Branch one", "192.168.10.11"], r1: ["router", 250, 195, "Router one", "198.51.100.2"], n: ["cloud", 430, 195, "Provider"], r2: ["router", 610, 195, "Router two", "203.0.113.9"], b: ["server", 785, 200, "Branch two", "192.168.20.5"], x: ["stranger", 430, 370, "Curious person"] };
    const links = ["a r1", "r1 n", "n r2", "r2 b"], T = "What the provider can read", file = "14 sneakers, buy price Rp 410,000";
    S.vpn = { nodes, links, scenes: [
      { name: "Without VPN", steps: [
        { t: "Branch one sends its stock list to branch two. The program has no encryption of its own.", k: { a: ["ip", "Stock list"] }, mv: ["a:a>r1"], on: "r1", show: { i: ["203.0.113.9", "198.51.100.2"], d: file }, tb: [T] },
        { t: "The internet belongs to others. Everybody on the way can read the packet.", mv: ["a:r1>n"], on: "n x", tb: [T, ["From, to", "branch one, branch two", "bad"], ["Content", file, "bad"]] },
        { t: "It arrives, and nobody notices that somebody was reading.", mv: ["a:n>r2>b"], on: "b" }] },
      { name: "With WireGuard", links: [...links, "r1 r2 tunnel"], steps: [
        { t: "Both routers know the public key of the other one. Between them there is now a <b>tunnel</b>. The laptop simply writes to 192.168.20.5.", k: { a: ["ip", "Stock list"] }, mv: ["a:a>r1"], on: "r1", show: { i: ["192.168.20.5", "192.168.10.11"], d: file }, tb: ["Routes of router one", ["192.168.10.0/24", "connected"], ["192.168.20.0/24", "WireGuard", "hit"]] },
        { t: "Router one locks the <b>whole packet</b> and puts it into a new one, addressed to router two.", k: { a: ["seal", "Locked"] }, on: "r1", show: { o: ["203.0.113.9", "198.51.100.2"], p: ["13231", "13231"], d: "x8Kq0vZ7…Rt2m (encrypted)" }, ch: "o p d" },
        { ask: { q: "The packet passes the provider. What can the provider still see?", o: ["Who talks to whom, and how much", "The stock list", "Nothing at all"] }, t: "Only the outside: two routers talk to each other. The content and the inner addresses are hidden.", mv: ["a:r1>n"], on: "n x", tb: [T, ["From, to", "router one, router two"], ["Content", "x8Kq0vZ7…Rt2m", "hit"]] },
        { t: "Router two unlocks it. The original packet comes out, unchanged.", k: { a: ["ip", "Stock list"] }, mv: ["a:n>r2"], on: "r2", show: { i: ["192.168.20.5", "192.168.10.11"], d: file }, ch: "i d", tb: ["Router two checks", ["Key of router one", "correct", "hit"], ["Sender 192.168.10.11", "allowed", "hit"]] },
        { t: "For the two branches, it feels like one building.", mv: ["a:r2>b"], on: "b" }] }] };
  }
})();
