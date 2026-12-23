/* Explanation box for labels (CPL, CPMK, Sub-CPMK, AI level ...) and for the parts of the course diagrams.
   Mouse: hover. Keyboard: focus a linked label. Touch: tap a label. */
(function () {
  "use strict";
  const box = document.createElement("div"), SEL = "[data-tip]";
  box.className = "tip"; box.id = "tip"; box.setAttribute("role", "tooltip"); box.hidden = true;
  let on = null, timer = 0;

  function show(el) {
    clearTimeout(timer);
    if (on === el) return;
    hide();
    const head = el.dataset.head, b = document.createElement("b"), p = document.createElement("span");
    b.textContent = head || ""; p.textContent = el.dataset.tip;
    box.replaceChildren(...(head ? [b, p] : [p]));
    box.hidden = false; on = el;
    (el.closest("a") || el).setAttribute("aria-describedby", "tip");
    const r = el.getBoundingClientRect(), w = box.offsetWidth, h = box.offsetHeight, gap = 8;
    const bar = document.querySelector(".md-header"), top = bar ? bar.getBoundingClientRect().bottom : 0;
    const up = r.top - h - gap > top;
    box.style.left = Math.max(gap, Math.min(r.left + r.width / 2 - w / 2, document.documentElement.clientWidth - w - gap)) + "px";
    box.style.top = (up ? r.top - h - gap : r.bottom + gap) + "px";
  }
  function hide() {
    clearTimeout(timer);
    if (!on) return;
    (on.closest("a") || on).removeAttribute("aria-describedby");
    on = null; box.hidden = true;
  }
  const at = (e) => (e.target.closest ? e.target.closest(SEL) : null);

  document.addEventListener("pointerover", (e) => {
    if (e.pointerType === "touch") return;
    if (box.contains(e.target)) return clearTimeout(timer);
    const el = at(e);
    clearTimeout(timer);
    if (el) timer = setTimeout(show, on ? 0 : 120, el); else if (on) timer = setTimeout(hide, 120);
  });
  document.addEventListener("click", (e) => { const el = at(e); if (el && !el.closest("a")) (on === el && e.pointerType === "touch" ? hide() : show(el)); else if (!box.contains(e.target)) hide(); });
  document.addEventListener("focusin", (e) => { const el = e.target.matches("a") && e.target.matches(":focus-visible") && e.target.querySelector(SEL); if (el) show(el); });
  document.addEventListener("focusout", hide);
  document.addEventListener("keydown", (e) => { if (e.key === "Escape") hide(); });
  addEventListener("scroll", hide, { passive: true, capture: true });
  document.body.append(box);
})();
