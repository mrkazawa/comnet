# -*- coding: utf-8 -*-
"""Turn a lesson, a class session and a review week into Markdown with inline drawings and simulations."""
import html, json, re
from lessons_a import LESSONS_A
from lessons_b import LESSONS_B
from activities import ACTS
from scenes import FIG, HERO
from labs import of_week

LESSONS = LESSONS_A + LESSONS_B
LES = {c["wk"]: c for c in LESSONS}
ASK, NEED = 6, 5            # lesson quiz: questions asked, right answers needed


def slug(c): return f"week-{(c if isinstance(c, int) else c['wk']):02d}"
def low(s): return s[0].lower() + s[1:]


def inline(s):
    s = re.sub(r"`(.+?)`", r"<code>\1</code>", s)
    s = re.sub(r"\[([^\]]+)\]\(([^)]+)\)", r'<a href="\2">\1</a>', s)
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", s)
    return re.sub(r"\*(.+?)\*", r"<i>\1</i>", s)


# ------------------------------------------------------------------ tables: columns sized to their content
def vis(s):
    s = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", str(s))
    s = re.sub(r"<br\s*/?>", "\n", s)
    return html.unescape(re.sub(r"<[^>]+>", "", s).replace("**", "").replace("`", ""))


def table(head, rows):
    spec = []
    for j in range(len(head)):
        cells = [vis(r[j]) for r in rows]
        mx = max(len(x) for c in cells for x in c.split("\n"))
        spec.append(None if mx <= 22 else max(sum(map(len, cells)) / len(cells), 18))
    tot = sum(a ** .7 for a in spec if a) or 1
    style = "".join(f"--c{i}:{a ** .7 / tot * 100:.1f}%;" if a else f"--c{i}:1%;--ws{i}:nowrap;" for i, a in enumerate(spec, 1))
    esc = lambda x: str(x).replace("|", "\\|").replace("\n", " ")
    out = ["| " + " | ".join(head) + " |", "|" + "---|" * len(head)] + ["| " + " | ".join(esc(x) for x in r) + " |" for r in rows]
    fit = " fit" if not any(spec) else ""
    return f'<div class="tw{" wide" if len(head) >= 4 else ""}{fit}" style="{style}" markdown="1">\n\n' + "\n".join(out) + "\n\n</div>"


def body(s):
    """Tables written by hand in a lesson get the same content-sized columns."""
    def one(m):
        rows = [[c.strip() for c in r.strip().strip("|").split("|")] for r in m[0].strip().split("\n")]
        return table(rows[0], rows[2:]) + "\n"
    return re.sub(r"(?m)(?:^\|.*\|$\n?){3,}", one, s)


# ------------------------------------------------------------------ drawings and widgets
def keys(items):
    return '<ol class="keys">' + "".join(f'<li data-n="{i}"><span class="n">{i}</span><span><b>{inline(a)}</b> {inline(b)}</span></li>' for i, (a, b) in enumerate(items, 1)) + "</ol>"


def scene(svg, items=None):
    w, h = map(int, re.search(r'viewBox="\S+ \S+ (\d+) (\d+)"', svg).groups())
    return f'<figure class="scene{(" wide" if w / h > 1.75 else " side") if items else ""}"><div class="sheet">{svg}</div>{keys(items) if items else ""}</figure>'


def widget(w, svg=""):
    data = html.escape(json.dumps(w, ensure_ascii=False), quote=True)
    return f'<div class="w w-{w["t"]}" data-w="{data}">{f"""<div class="sheet">{svg}</div>""" if svg else ""}<noscript>This part needs JavaScript.</noscript></div>'


def words(ws):
    li = "".join(f'<li><b>{html.escape(a)}</b><span class="m">{html.escape(b)}</span></li>' for a, b in ws)
    return f'<div class="words"><div class="bar"></div><ul>{li}</ul></div>'


def quiz(week, n, bank): return widget(dict(t="quiz", week=week, n=n, need=NEED if week else 0, bank=bank))


# ------------------------------------------------------------------ pages
def acts(wk): return [a for a in ACTS if a["wk"] == wk]


def lesson(c, week, module, labels):
    out = [f"# Week {c['wk']} · {week['topic']}", labels, f'<p class="lead">{c["lead"]}</p>',
           f'<p class="place">{c["place"]}</p>', scene(HERO[c["wk"]]().svg(), c["look"]),
           f'**Why care?** {c["why"]}', f"**After this you can** {low(week['goal'])}"]
    for s in c["secs"]:
        out.append(f"## {s['title']}")
        if s["body"]: out.append(body(s["body"]))
        if s.get("fig"): out.append(scene(FIG[s["fig"]]().svg(), s["keys"]))
        for w in s["w"] if isinstance(s.get("w"), list) else [s["w"]] if s.get("w") else []: out.append(widget(w, FIG[w["fig"]]().svg() if w.get("fig") else ""))
        if s.get("after"): out.append(s["after"])
    out += ["## Words", words(c["words"]), "## Quiz", quiz(c["wk"], ASK, c["quiz"]),
            "## In class", "\n".join(f"- **{a['name']}**: {low(a['goal'])}" for a in acts(c["wk"])) + f"\n\n[See the class session](../class/{slug(c)}.md)",
            *(["## Labs", "\n".join(f"{i}. [{n}](../labs/{p}.md): {low(d)}" for i, (p, n, _, _, d, _) in enumerate(of_week(c["wk"]), 1))] if of_week(c["wk"]) else []),
            f"## Take it to {module['name']}", c["use"] + f" [Open {module['name']}](../tasks/{module['slug']}.md)",
            "## Want more?", "\n".join(f"- [{t}]({u})" for t, u in c["deep"])]
    return "\n\n".join(out)


def clock(wk):
    parts = [("", 10, "Warm-up")] + [(a["kind"], a["min"], a["name"]) for a in acts(wk)] + [("", 10, "Exit ticket")]
    return '<div class="clock" role="img" aria-label="Time plan of the session">' + "".join(f'<span class="{k}" style="flex:{max(m, 15)} 1 0"><b>{m} min</b><br>{html.escape(n)}</span>' for k, m, n in parts) + "</div>"


def session(wk, week, module, labels, crit):
    out = [f"# In class · Week {wk}", labels, f'<p class="lead">{week["goal"]}</p>', clock(wk),
           "**Warm-up.** Show your completion code. Then three quick questions from the quiz, answered in pairs."]
    for a in acts(wk):
        out.append(f"## {a['name']}")
        out.append(f'<div class="act" markdown="1">\n\n<p class="meta"><span class="lbl kind k-{a["kind"]}">{a["kind"]}</span> {a["min"]} minutes. {inline(a["goal"])}</p>\n\n**You need:** {a["need"]}\n\n'
                   + "\n".join(f"{i}. {s}" for i, s in enumerate(a["steps"], 1))
                   + f'\n\n**{"Goal" if a["kind"] == "Check-in" else "You win with"}:** {low(a["win"]) if a["kind"] != "Check-in" else a["win"]}\n\n**Talk about it:** {a["talk"]}\n\n**Keep:** {low(a["ev"])}\n\n**Why it helps:**\n\n'
                   + "\n".join(f"- {crit(k)}: {w}" for k, w in a["links"].items()) + "\n\n</div>")
    out += ["## Exit ticket", f"One sentence each: what will you use in your business? What is still unclear?\n\n**After class:** {low(week['after'])}. [Open {module['name']}](../tasks/{module['slug']}.md)"]
    return "\n\n".join(out)


def bank(weeks): return [q for c in LESSONS if c["wk"] in weeks for q in c["quiz"]]


def review(week, module, labels, before, svg):
    """Assessment week: what happens, what to be able to do, and a mixed quiz. No new material."""
    last = week["wk"] == 16
    return "\n\n".join([
        f"# Week {week['wk']} · {week['topic']}", labels, f'<p class="lead">{week["lead"]}</p>', scene(svg),
        "## In this session", "\n".join(f"- {x}" for x in week["session"]) + f"\n\n[Open the assignment and its rubric](../tasks/{module['slug']}.md)",
        "## Can you do this?", "If one is difficult, open that lesson again.\n\n" + "\n".join(f"- [Week {w['wk']}]({slug(w)}.md): {low(w['goal'])}" for w in before),
        "## Review quiz", "Mixed questions from " + ("all twelve lessons." if last else f"weeks {before[0]['wk']} to {before[-1]['wk']}."),
        quiz(0, 15, bank([c["wk"] for c in LESSONS] if last else [w["wk"] for w in before]))])
