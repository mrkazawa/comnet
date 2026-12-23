# -*- coding: utf-8 -*-
"""Generate the Markdown pages in docs/ from the sources in rps/ and book/. Run from the repo root:  python tools/gen_site.py"""
import html, os, posixpath, re, sys

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
for d in ("tools", "book", "rps"): sys.path.insert(0, os.path.join(ROOT, d))
from data import *                                              # noqa: E402,F403
from modules import MODULES                                     # noqa: E402
from weeks import WEEKS, HOURS                                  # noqa: E402
from check import run, share, contributions, acts, hours, CRIT  # noqa: E402
import accred                                                   # noqa: E402
import benchmark as bm                                          # noqa: E402
from viz import lbl, sankey, timeline                           # noqa: E402
import render                                                   # noqa: E402
from render import table, slug                                  # noqa: E402
from scenes import HERO, FIG                                    # noqa: E402

assert all(r[1] for r in run()), "Checks failed: python rps/check.py"
DOCS = os.path.join(ROOT, "docs")
CPLV, INDV = contributions()
AIL = {n: (name, d) for n, name, d in AI_LEVELS}
BLOOM_TIP = {2: "Explain an idea in your own words.", 3: "Use a method in a new situation.", 4: "Break a situation into parts and show how they are related.", 5: "Judge a result against criteria, with reasons."}
BANDS = [(b, r.replace("–", "\u2060–\u2060")) for b, r in (("D", "45–54.99"), ("C", "55–69.99"), ("B", "70–84.99"), ("A", "85–100"))]
from labs import LABS, SETUP, GROUPS  # noqa: E402


# ------------------------------------------------------------------ labels
def cpl_of(i): return IND[i][0]
def T_cpl(n): return dict(tip=CPL[n][1], head=f"CPL-{n} · {CPL[n][0]}")
def T_ind(i): return dict(tip=f"Measures CPL-{cpl_of(i)}, {CPL[cpl_of(i)][0]}. Counts for {INDV[i]:g}% of the final grade.", head=f"CPL-{i} · {IND[i][1]}")
def T_sub(m): return dict(tip=f"{m['sub']} Assessed in {m['name']}, {m['weight']}% of the final grade.", head=f"Sub-CPMK {m['no']}")
def L_cpl(n, name=False): return lbl(f"cpl c{n}", f"CPL-{n}", **T_cpl(n)) + (f" {CPL[n][0]}" if name else "")
def L_ind(i, name=False): return lbl(f"ind c{cpl_of(i)}", f"CPL-{i}", **T_ind(i)) + (f" {IND[i][1]}" if name else "")
def L_cpmk(): return lbl("cpmk", "CPMK", CPMK, "CPMK · Course outcome")
def L_sub(m): return lbl("sub", f"Sub-CPMK {m['no']}", **T_sub(m))
def L_ai(n, name=False): return lbl(f"ai a{n}", f"AI level {n}", AIL[n][1], f"AI level {n} · {AIL[n][0]}") + (f" {AIL[n][0]}" if name else "")
def L_bloom(n): return lbl(f"bloom b{n}", f"C{n} {BLOOM[n]}", BLOOM_TIP[n], f"C{n} · {BLOOM[n]}")
def L_task(m, base=None):
    s = lbl("task alp" if m["name"] == "ALP" else "task", m["name"], f"Week {m['weeks'][1]}, {m['weight']}% of the final grade.", f"{m['name']} · {m['task']}")
    return s if base is None else f"[{s}]({base}{m['slug']}.md)"
def L_crit(k, w=False):
    m, c = CRIT[k]
    return f"{L_ind(c['ind'])} {c['name']}" + (f" ({c['w']}%)" if w else "")


def legend():
    items = [
        (L_cpl(3) + L_cpl(5) + L_cpl(9), "Graduate learning outcomes (CPL) of the study programme. One colour per CPL."),
        (L_ind("3.1") + L_ind("5.2") + L_ind("9.1"), "Indicators: how a CPL is measured. Same colour as the CPL. CPL-5.2 is indicator 2 of CPL-5."),
        (L_cpmk() + L_sub(MODULES[0]), "Course outcome and its four parts, one per module."),
        (L_task(MODULES[0]) + L_task(MODULES[3]), "Assignments. AFL is assessment for learning. ALP is the final assessment."),
        (L_bloom(2) + L_bloom(5), "Level of thinking (Bloom)."),
        (L_ai(1) + L_ai(3), "How much AI is allowed, from 1 (none) to 5 (full)."),
    ]
    return '<div class="legend">' + "".join(f"<div><span>{a}</span><span>{b}</span></div>" for a, b in items) + "</div>"


def ul(xs): return "\n".join(f"- {x}" for x in xs)
def ol(xs): return "\n".join(f"{i}. {x}" for i, x in enumerate(xs, 1))
def dots(xs): return "<br>".join("• " + x for x in xs)


# A lesson is the parent of its class session in the sidebar. Zensical links a parent only when its page is an index.md,
# so lessons are written as learn/week-NN/index.md. The address stays the same.
PARENT = {f"learn/{slug(w)}.md": f"learn/{slug(w)}/index.md" for w in WEEKS if not w.get("assess")}


def page(path, text):
    new = PARENT.get(path, path)

    def md(m):
        target = posixpath.normpath(posixpath.join(posixpath.dirname(path), m[1]))
        return "](" + posixpath.relpath(PARENT.get(target, target), posixpath.dirname(new) or ".") + (m[2] or "") + ")"
    text = re.sub(r"\]\((?![a-z]+:)([^()#\s]+\.md)(#[^()\s]*)?\)", md, text)
    p = os.path.join(DOCS, new)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, "w", encoding="utf-8", newline="\n") as f:
        f.write(text.strip() + "\n")


# ------------------------------------------------------------------ diagrams
def overview_sankey():
    cols = [["cpmk"], [], ["i" + i for i in IND_ORDER], [f"c{n}" for n in CPL_ORDER]]
    nodes, links = {"cpmk": dict(label="CPMK", sub="100% of the grade", cls="cpmk", tip=CPMK)}, []
    for m in MODULES:
        nid = f"m{m['no']}"
        cols[1].append(nid)
        nodes[nid] = dict(label=f"Sub-CPMK {m['no']} · {m['name']}", sub=f"{m['weight']}% · C{m['level']} {BLOOM[m['level']]}", cls="cpmk", **T_sub(m))
        links.append(dict(s="cpmk", t=nid, v=m["weight"], cls="cpmk", tip=f"{m['name']}: {m['weight']}% of the grade"))
        for c in m["criteria"]:
            links.append(dict(s=nid, t="i" + c["ind"], v=share(m, c), cls=f"c{cpl_of(c['ind'])}",
                              tip=f"{m['name']}, {c['name']} ({c['w']}%) to CPL-{c['ind']} {IND[c['ind']][1]}: {share(m, c):g}% of the grade"))
    for i in IND_ORDER:
        n = cpl_of(i)
        nodes["i" + i] = dict(label=f"CPL-{i}", sub=f"{IND[i][2]} · {INDV[i]:g}%", cls=f"c{n}", **T_ind(i))
        links.append(dict(s="i" + i, t=f"c{n}", v=INDV[i], cls=f"c{n}", tip=f"CPL-{i} to CPL-{n}: {INDV[i]:g}%"))
    for n in CPL_ORDER:
        nodes[f"c{n}"] = dict(label=f"CPL-{n} · {CPLV[n]:g}%", sub=CPL[n][0] if n != 9 else "Learning Skills, Lifelong Learning", cls=f"c{n}", **T_cpl(n))
    return sankey(cols, nodes, links, width=940, height=470, left=115, right=225, node_w=14, gap=16,
                  caption="How the final grade flows from the course outcome to the CPL. Width is the share of the final grade.")


def task_sankey(m):
    nodes, links, cols = {}, [], [[], [c["id"] for c in m["criteria"]]]
    for j, a in enumerate(x for w in WEEKS if w["mod"] == m["no"] for x in acts(w["wk"])):
        cols[0].append(f"a{j}")
        nodes[f"a{j}"] = dict(label=a["name"], sub=f"Week {a['wk']} · {a['kind']}", cls="neut", tip=a["goal"])
        for k, why in a["links"].items():
            links.append(dict(s=f"a{j}", t=k, v=1, cls=f"c{cpl_of(CRIT[k][1]['ind'])}", tip=f"{a['name']} → {CRIT[k][1]['name']}: {why}"))
    for c in m["criteria"]:
        nodes[c["id"]] = dict(label=c["name"], sub=f"CPL-{c['ind']} {IND[c['ind']][2]} · {c['w']}%", cls=f"c{cpl_of(c['ind'])}", tip=c["aspect"])
    return sankey(cols, nodes, links, width=1000, unit=24, gap=16, left=230, right=300, caption="Which class activity prepares you for which criterion.")


def week_timeline():
    rows = []
    for k, (m, c) in CRIT.items():
        cells = {}
        for w in WEEKS:
            if w.get("assess") and w["mod"] == m["no"]:
                cells[w["wk"]] = ("A", 0, f"{c['name']}: assessed in {m['name']}, week {w['wk']}")
            else:
                hit = [a["name"] for a in acts(w["wk"]) if k in a["links"]]
                if hit: cells[w["wk"]] = ("L", len(hit), f"{c['name']}, week {w['wk']}: {', '.join(hit)}")
        rows.append(dict(id=k, label=f"CPL-{c['ind']}", sub=c["name"], cls=f"c{cpl_of(c['ind'])}", group=m["name"], cells=cells, **T_ind(c["ind"])))
    return timeline(rows, [dict(wk=w["wk"], mod=w["mod"]) for w in WEEKS], caption="Every criterion is practised before it is assessed.")


# ------------------------------------------------------------------ lessons and class sessions
def shelf(base=""):
    out = []
    for w in WEEKS:
        m = MODULES[w["mod"] - 1]
        sub = m["name"] + " and review quiz" if w.get("assess") else m["title"]
        attr = "" if w.get("assess") else f' data-week="{w["wk"]}"'
        out.append(f'<a href="{base}{slug(w)}/"{attr}><div class="sheet">{HERO[w["wk"]]().svg()}</div><b>{html.escape(w["topic"])}</b><small>Week {w["wk"]} · {sub}</small></a>')
    return f'<div class="shelf">{"".join(out)}</div>'


for w in WEEKS:
    m = MODULES[w["mod"] - 1]
    lab_ = L_sub(m) + " " + L_task(m, "../tasks/")
    if w.get("assess"):
        page(f"learn/{slug(w)}.md", render.review(w, m, lab_, [x for x in WEEKS if x["mod"] == w["mod"] and not x.get("assess")], HERO[w["wk"]]().svg()))
    else:
        page(f"learn/{slug(w)}.md", render.lesson(render.LES[w["wk"]], w, m, lab_))
        page(f"class/{slug(w)}.md", render.session(w["wk"], w, m, lab_, L_crit))
page("learn/index.md", f"""
# Weeks

One lesson per week. Read it at home, play with the simulations, pass the quiz. Class time is for games, real routers and business.

{shelf()}

Colours always mean the same. **Blue** is network equipment. **Yellow** is data and money. **Green** is protection and staff. **Red** is trouble. A tick shows a lesson you finished on this device.
""")
page("class/index.md", f"""
# How class works

You studied at home, so we do not lecture. Every session has a warm-up, three activities and an exit ticket: 150 minutes. Teams change every week, so you will know everybody by week 8.

{table(["Week", "Topic", "Activities"], [[f"[{w['wk']}]({slug(w)}.md)", w["topic"], dots(f"{a['name']} ({a['kind'].lower()}, {a['min']} min)" for a in acts(w["wk"]))] if not w.get("assess") else [str(w["wk"]), f"**{w['topic']}**", dots(w["session"])] for w in WEEKS])}
""")

# ------------------------------------------------------------------ home
page("index.md", f"""
# Computer Network

**{COURSE['kode']} · {COURSE['nama_id']} · 3 sks · Semester 3 · Information Systems, Universitas Ciputra · {COURSE['periode'].split(' ')[0].replace('-', '\u2011')}**

<p class="lead">Every business runs on a network. Bring yours: your own, your family's, or one from the <a href="cases/">cards</a>. In 16 weeks you connect it, plan it, open it, and keep it running.</p>

{render.widget(dict(t="progress", weeks=[w["wk"] for w in WEEKS if not w.get("assess")], names=[m["stage"] for m in MODULES]), FIG["grow"]().svg())}

## How a week works

{table(["When", "What you do", "Time"], [["At home, before class", "Read the lesson, try the simulations, pass the quiz, and enter your code in e-Learn", "3 hours"], ["In class", "Games, real routers, business decisions. New team every week", "2.5 hours"], ["After class", "Use it on your own business. That is your assignment", "3 hours"]])}

## Four modules, four assignments

{table(["Weeks", "Module", "Assignment", "Outcome", "AI", "Weight"], [[f"{m['weeks'][0]}–{m['weeks'][1]}", f"**{m['title']}**<br>{m['stage']}", f"{L_task(m, 'tasks/')}<br>{m['task']}", f"{L_sub(m)}<br>{L_bloom(m['level'])}", L_ai(m["ai"]), f"{m['weight']}%"] for m in MODULES])}

## Course outcome

{L_cpmk()} {CPMK}

{overview_sankey()}

## Labels on this site

{legend()}
""")

# ------------------------------------------------------------------ RPS
page("rps.md", f"""
# Lesson plan (RPS)

## Course identity

{table(["Item", "Content"], [["Course", f"{COURSE['kode']} {COURSE['nama']} ({COURSE['nama_id']})"], ["Programme", COURSE["prodi"]], ["Credits and semester", "3 sks, semester 3"],
   ["Period", COURSE["periode"]], ["Coordinator", COURSE["dosen"]], ["Document number", COURSE["dokumen"]], ["Study field", "IT Infrastructure"],
   ["Learning method", "Flipped classroom with games, simulation, labs and one team project"], ["Delivery", "On campus: 180 minutes before class, 150 in class, 180 after class"],
   ["Prerequisite", "None"], ["Last change", COURSE["revisi"]]])}

## Description

{DESCRIPTION}

## Graduate outcomes (CPL) in this course

{table(["CPL", "Statement", "Share of grade"], [[L_cpl(n) + "<br>" + CPL[n][0], CPL[n][1], f"{CPLV[n]:g}%"] for n in CPL_ORDER])}

## Course outcome (CPMK)

{L_cpmk()} The text is fixed by Curriculum 2025.

> {CPMK_ID}

{CPMK}

## Sub-CPMK

{table(["Sub-CPMK", "Statement", "Weeks", "Assessed in"], [[f"{L_sub(m)}<br>{L_bloom(m['level'])}", m["sub"], f"{m['weeks'][0]}–{m['weeks'][1]}", f"{L_task(m, 'tasks/')} {m['weight']}%"] for m in MODULES])}

## Modules

{table(["Module", "Content", "Knowledge", "Learning strategy", "Assignment output"], [[f"**{m['no']}. {m['title']}**", dots(m["content"]), m["knowledge"], m["strategy"], dots(m["outputs"])] for m in MODULES])}

## Assessment

{table(["Assignment", "Indicators and weight in the assignment", "Mode", "Weight"], [[f"{L_task(m, 'tasks/')} {m['task']}", "<br>".join(L_crit(c["id"], True) for c in m["criteria"]), m["mode"].capitalize(), f"{m['weight']}%"] for m in MODULES])}

{table(["Band", "Score", "Meaning"], [[lbl("band D", "D"), "45–54.99", "Below the outcome"], [lbl("band C", "C"), "55–69.99", "Close to the outcome"], [lbl("band B", "B"), "70–84.99", "**Mastery: outcome reached**"], [lbl("band A", "A"), "85–100", "Beyond the outcome"], ["–", "Below 45", "No acceptable evidence of the outcome"]])}

## Course rules

{ol(RULES)}

## References

{table(["Type", "Reference"], [[k, r] for k, r in REFS])}

## Learning environment

{table(["Tool", "Use", "When"], [list(t) for t in TOOLS])}
""")

# ------------------------------------------------------------------ weeks
det = []
for w in WEEKS:
    m = MODULES[w["mod"] - 1]
    a = acts(w["wk"])
    L = f"learn/{slug(w)}.md"
    pre = [f"[{p}]({L})" if p.startswith(("Lesson and quiz", "Review quiz")) else p for p in w["pre"]]
    sess = w.get("session") or [f"**{x['name']}.** {x['goal']}" for x in a]
    al = "\n\n" + table(["Activity", "Prepares for"], [[f"[{x['name']}](class/{slug(w)}.md)", "<br>".join(L_crit(k) for k in x["links"])] for x in a]) if a else ""
    det.append(f"""### Week {w['wk']} · {w['topic']} {{ #week-{w['wk']} }}

{L_sub(m)} {L_task(m, 'tasks/')}

**Goal:** {w['goal']}{f" **Source:** {w['ref']}." if w.get("ref") else ""}

{table(["Before class", "In class", "After class"], [[dots(pre), dots(sess), w["after"]]])}{al}
""")
page("weeks.md", f"""
# 16-week plan

Every week: 180 minutes at home, 150 minutes in class, 180 minutes on your assignment.

{table(["Week", "Topic", "Outcome", "Note"], [[f"[{w['wk']}](#week-{w['wk']})", w["topic"], L_sub(MODULES[w["mod"] - 1]),
   f"**{MODULES[w['mod'] - 1]['name']} assessed**" if w.get("assess") else ("Check-in" if any(x["kind"] == "Check-in" for x in acts(w["wk"])) else "")] for w in WEEKS])}

## When each criterion is practised and assessed

{week_timeline()}

## Week by week

{chr(10).join(det)}
""")

# ------------------------------------------------------------------ labs
with open(os.path.join(ROOT, "zensical.toml"), encoding="utf-8") as f: TOML = f.read()
for p, *_ in LABS + SETUP:
    assert f'"labs/{p}.md"' in TOML, f"labs/{p}.md is missing in the menu of zensical.toml"
    with open(os.path.join(ROOT, "book", "labs", p + ".md"), encoding="utf-8") as f: text = f.read()
    x = next((x for x in LABS if x[0] == p), None)
    if x and x[2]:
        w = WEEKS[x[2] - 1]; m = MODULES[w["mod"] - 1]
        top = f"Week {x[2]} · [Lesson](../learn/{slug(w)}.md) · [In class](../class/{slug(w)}.md) · Used in {L_task(m, '../tasks/')}"
    else: top = "Extra lab. Not in the exams." if x else ""
    page(f"labs/{p}.md", f"# {x[1] if x else dict((a, b) for a, b, _ in SETUP)[p]}\n\n{top}\n\n{text}")


page("labs/index.md", f"""
# Labs

Real MikroTik routers, in Docker, on your own laptop. Every lab has its own step-by-step guide with pictures.

## Set up once, in week 7

1. Your laptop needs 8 GB memory. Install [Docker Desktop](https://docs.docker.com/get-started/get-docker/).
2. Follow [Set up once](setup.md).
3. Does the first router page open? You are ready. If not: [Fix problems](fix-problems.md), or ask in class **before** week 9.

## Labs of this course

{table(["Week", "Lab", "You practise"], [[f"[{k}](../learn/{slug(k)}.md)", f"[{n}]({p}.md)", d] for p, n, k, _, d, _ in LABS if k])}

## Extra labs

{table(["Lab", "You practise"], [[f"[{n}]({p}.md)", d] for p, n, k, _, d, _ in LABS if not k])}

Optional, not in the exams.

## Lab rules

1. Capture and test only on **your own** devices and inside the lab.
2. Never plug a lab router into the campus network. It may give wrong addresses to a whole building.
3. Lab passwords are for the lab. Never use your real ones.
4. Make a backup before you change a board, and put it back when you finish.
5. Broke it? Good. Say what you did last. Nobody is graded on a mistake in class.

## A certificate, if you want one

The labs follow the outline of **MTCNA**, the first certificate of MikroTik. The certificate needs an official training and exam. It is optional and not part of your grade. The [benchmark page](../benchmark.md#mtcna) shows which week prepares which topic.
""")

# ------------------------------------------------------------------ tasks
page("tasks/index.md", f"""
# Assignments

Four assignments, one per outcome, 25% each. No other graded homework.

{table(["Assignment", "Outcome", "What you hand in", "Assessed", "AI level"], [[f"{L_task(m, '')}<br>**{m['task']}**", f"{L_sub(m)}<br>{L_bloom(m['level'])}", dots(m["outputs"]), f"Week {m['weeks'][1]}<br>{m['mode'].capitalize()}", L_ai(m["ai"])] for m in MODULES])}

## What is graded

{table(["Indicator", "AFL-1", "AFL-2", "AFL-3", "ALP", "Final grade"], [[L_ind(i, True)] + [next((f"{c['w']}%" for c in m["criteria"] if c["ind"] == i), "–") for m in MODULES] + [f"**{INDV[i]:g}%**"] for i in IND_ORDER])}

Percentages under an assignment are weights within that assignment.
""")
for m in MODULES:
    rub = table(["Criterion"] + [f"{lbl('band ' + b, b)} {r}" for b, r in BANDS], [[f"{L_ind(c['ind'])}<br>**{c['name']}**<br>{c['w']}%"] + [c[b] for b, _ in BANDS] for c in m["criteria"]])
    group = "\n\nThe network and the report get one team score. **Learning from problems** and the personal question are scored per person, so two members can have different grades." if m["name"] == "ALP" else ""
    page(f"tasks/{m['slug']}.md", f"""
# {m['name']} · {m['task']}

{L_sub(m)} {L_bloom(m['level'])} {" ".join(L_ind(c['ind']) for c in m['criteria'])} {L_ai(m['ai'])}

**Weeks {m['weeks'][0]}–{m['weeks'][1]} · {m['mode']} · 25% of the final grade · assessed in week {m['weeks'][1]}**

<p class="lead">{render.inline(m['situation'])}</p>

**Your work answers:**

{ul(m['questions'])}

## Steps

{ol(m['steps'])}

## What you hand in

{ul(m['outputs'])}

{table(["Part", "Size" if m["no"] in (1, 4) else "Time" if m["no"] == 2 else "Content"], [list(r) for r in m['report']])}

## Rubric

Mastery is band {lbl('band B', 'B')}, a score of 70 or more.{group}

{rub}

## AI use

{L_ai(m['ai'])} **{AIL[m['ai']][0]}.** {m['ai_why']}

{table(["Question", "Rule for " + m['name']], [["You may", dots(m['ai_yes'])], ["Not allowed", dots(m['ai_no'])], ["Evidence you give", m['ai_evidence']], ["How it is checked", m['ai_verify']], ["If the rule is broken", m["ai_break"]]])}

## Check before you submit

{chr(10).join('- [ ] ' + x for x in m['check'])}

## Why these criteria

{L_sub(m)} {m['sub']}

{table(["Criterion", "Why it measures the CPL", "Where the evidence is"], [[L_crit(c["id"]), c["why"], c["where"]] for c in m["criteria"]])}

## Practised in class

{task_sankey(m)}
""")

# ------------------------------------------------------------------ AI
used = {}
for m in MODULES: used.setdefault(m["ai"], []).append(L_task(m, "tasks/"))
page("ai.md", f"""
# AI use

Every assignment has one AI level. The levels follow the university guideline ({AI_GUIDE}), which is based on Perkins et al. (2024). Each level includes the uses of the levels below it.

{table(["Level", "Name", "Meaning", "Used in"], [[L_ai(n), name, d, " ".join(used.get(n, ["–"]))] for n, name, d in AI_LEVELS])}

## Per assignment

{table(["Assignment", "Level", "Why this level", "How it is checked"], [[L_task(m, "tasks/"), L_ai(m["ai"]), m["ai_why"], m["ai_verify"]] for m in MODULES])}

## Rules for all assignments

{ol([r.replace("ai.md#", "#") for r in AI_RULES])}

## AI use record

Copy this table to the end of your report.

{table(["Tool and date", "What I asked", "What I used it for", "What I changed or rejected", "How I checked it"], [["*Example: chatbot, 12 November*", "*Possible causes of 5% packet loss*", "*Three ideas to test*", "*Rejected one: we have no fibre*", "*Swapped the cable and measured again*"]])}

## How the lecturer uses AI

Scores are decided by the lecturer with the rubric. If AI helps to prepare feedback, students are told, and the lecturer checks the result.
""")

# ------------------------------------------------------------------ cases
page("cases.md", f"""
# Business cards

Best choice: a business you know. Your own, your family's, or the one you want to start. No business in mind? Take a card.

{table(["Business", "Type", "Connected", "Busiest moment", "Headache"], [list(c) for c in CASES])}

Use invented names, addresses and passwords, also for a real business. Do not publish how a real company's network is built.
""")

# ------------------------------------------------------------------ OBE alignment
chain = [["<br>".join(CPMK_PARTS[p] for p in m["parts"]), f"{L_sub(m)}<br>{L_bloom(m['level'])}", dots(m["content"]), L_task(m, "tasks/"), "<br>".join(L_crit(c["id"]) for c in m["criteria"])] for m in MODULES]
matrix = []
for n in CPL_ORDER:
    matrix.append([L_cpl(n, True)] + [f"{sum(share(m, c) for c in m['criteria'] if cpl_of(c['ind']) == n):g}%" if any(cpl_of(c["ind"]) == n for c in m["criteria"]) else "–" for m in MODULES] + [f"**{CPLV[n]:g}%**"])
matrix.append(["**Total**"] + [f"{m['weight']}%" for m in MODULES] + ["**100%**"])
chk = run()
page("obe.md", f"""
# OBE alignment

Designed backwards: first the graduate outcomes, then the course outcome, then the proof we need, and only then the topics and activities.

{overview_sankey()}

## From CPMK to evidence

{table(["Part of the CPMK", "Sub-CPMK", "Topics", "Assignment", "Criteria and CPL indicators"], chain)}

## CPL by assignment

Share of the final grade. Every CPL is measured in at least two assignments.

{table(["CPL", "AFL-1", "AFL-2", "AFL-3", "ALP", "Total"], matrix)}

## Outcome, activity and assessment match

{table(["Sub-CPMK", "The outcome says", "In class students", "The assignment asks"], [
 [L_sub(MODULES[0]), "describe and explain", "play the layers, catch a real ARP message, explain a draft", "explain one tap from the phone to the server"],
 [L_sub(MODULES[1]), "analyze and implement a scheme", "cut networks, place tenants, find mistakes in plans", "an address plan for an unseen business"],
 [L_sub(MODULES[2]), "configure, simulate and evaluate", "build networks on MikroTik routers and test them", "an unseen network from written requirements"],
 [L_sub(MODULES[3]), "monitor, troubleshoot and evaluate", "measure, improve, repair broken networks", "a running network, a surprise fault, before and after"]])}

## Practised before assessed

{week_timeline()}

## Automatic checks

The site is published only if these {len(chk)} checks pass.

{table(["Check", "Result"], [[n, "Pass"] for n, ok, d in chk])}
""")

# ------------------------------------------------------------------ attainment
def parts(n): return [(m, c) for m, c in CRIT.values() if cpl_of(c["ind"]) == n]


EX = {"a1quiz": 74, "a1idea": 78, "a1learn": 82, "a2anal": 68, "a2mast": 76, "a2crit": 70, "a3sol": 80, "a3test": 58, "a3eval": 71, "a4sol": 84, "a4comp": 72, "a4crit": 74, "a4learn": 80}
ex_task = {m["no"]: sum(EX[c["id"]] * c["w"] / 100 for c in m["criteria"]) for m in MODULES}
ex_cpl = {n: sum(EX[c["id"]] * share(m, c) for m, c in parts(n)) / CPLV[n] for n in CPL_ORDER}
ex_final = sum(ex_task[m["no"]] * m["weight"] / 100 for m in MODULES)
page("attainment.md", f"""
# Attainment and improvement

OBE is complete only when attainment is measured and the result is used. This page defines how.

## What is measured

{table(["Level", "Calculated from", "Reached when"], [
 ["Sub-CPMK", "Score of its assignment", "Student score is 70 or more"],
 ["CPMK", "Average of the four assignments, by weight", "Student score is 70 or more, and each Sub-CPMK is 70 or more"],
 ["CPL in this course", "Scores of all criteria that measure the CPL, by their share of the grade", "Student score is 70 or more"],
 ["Class target", "Share of students who reach the outcome", "At least 75% of students (proposed target)"]])}

## Formula per CPL

{table(["CPL", "Criteria and weight", "Divide by"], [[L_cpl(n), "<br>".join(f"{m['name']} {c['name']} × {share(m, c):g}" for m, c in parts(n)), f"{CPLV[n]:g}"] for n in CPL_ORDER])}

## Worked example

One fictional student.

{table(["Assignment", "Scores per criterion", "Assignment score"], [[L_task(m), ", ".join(f"{c['name']} {EX[c['id']]}" for c in m["criteria"]), f"{ex_task[m['no']]:.1f}"] for m in MODULES])}

{table(["Result", "Score", "Reached"], [[L_cpl(n, True), f"{ex_cpl[n]:.1f}", "Yes" if ex_cpl[n] >= 70 else "No"] for n in CPL_ORDER] + [["Final grade", f"{ex_final:.1f}", "Yes" if ex_final >= 70 else "No"]])}

The student passes. The scores still show one thing to work on: testing everything ({EX['a3test']} in AFL-3). A single final grade would hide this.

## Improvement cycle

{table(["Step", "PPEPP", "What happens in this course", "When"], [
 ["Plan", "Penetapan", "Outcomes, rubrics, AI levels and target are set", "Before week 1"],
 ["Do", "Pelaksanaan", "Teaching, check-ins and assessment as planned", "Weeks 1 to 16"],
 ["Check", "Evaluasi", "Attainment per Sub-CPMK and CPL is compared with the target; survey and workload are read", "After each assignment and after week 16"],
 ["Act", "Pengendalian", "Causes are found. Students below 70 get feedback and one remedial", "Within two weeks of feedback"],
 ["Improve", "Peningkatan", "Changes for the next class are decided and their effect is checked", "Before the next semester"]])}

## Improvement record

Filled in after the semester. No results exist yet, because no class has finished with this plan.

{table(["Outcome", "Target", "Result", "Cause", "Change", "Responsible and date", "Effect next time"], [[L_sub(m), "75%", "", "", "", "", ""] for m in MODULES])}
""")

# ------------------------------------------------------------------ module description (ASIIN fields)
h = hours(); contact = HOURS["session"] * 16 / 60
page("module.md", f"""
# Module description

One page with the fields that ASIIN expects in a module handbook.

{table(["Field", "Content"], [
 ["Module title", f"{COURSE['nama']} ({COURSE['nama_id']}), {COURSE['kode']}"],
 ["Semester", "3, offered in the odd semester"],
 ["Responsible person and lecturer", COURSE["dosen"]],
 ["Language", "Course material in English. Discussion and student work in Indonesian or English"],
 ["Relation to the curriculum", COURSE["prodi"] + ", Curriculum 2025, study field IT Infrastructure"],
 ["Teaching method", "Flipped classroom, games, simulations, labs, team project"],
 ["Workload", f"{h:g} hours: {contact:g} in class, {h - contact:g} self-study including assessment preparation"],
 ["Credits", f"3 sks (minimum 135 hours). Indicative {h / 30:.1f} to {h / 25:.1f} ECTS at 25 to 30 hours per credit"],
 ["Admission requirements", "None"],
 ["Intended learning outcomes", "**Knowledge:** students know the principles of computer networks, the OSI and TCP/IP models, addressing and the main protocols.<br>**Skills:** students can plan addresses, configure routers, test a network against requirements and find faults.<br>**Competences:** students can judge a network solution for a business on performance, security, reliability and cost, and can learn from problems on their own."],
 ["Content and weight", "<br>".join(f"{m['title']}: {m['weight']}%" for m in MODULES)],
 ["Forms of examination", "<br>".join(f"{m['name']} {m['task']}: week {m['weeks'][1]}, {m['weight']}%, {m['mode']}" for m in MODULES)],
 ["Module mark", "Weighted average of the four assignments. Mastery at 70. One remedial per assignment below 70, maximum score 70"],
 ["Media", "This website, MikroTik routers in Docker, RB951 boards, Wireshark, e-Learn"],
 ["Reading list", "See [references](rps.md#references)"],
 ["Last amendment", COURSE["revisi"]]])}

## Workload per phase

{table(["Phase", "Minutes per week", "Hours in 16 weeks"], [["Before class: lesson and quiz", HOURS["pre"], f"{HOURS['pre'] * 16 / 60:g}"], ["In class", HOURS["session"], f"{contact:g}"], ["After class: assignment and labs", HOURS["after"], f"{HOURS['after'] * 16 / 60:g}"], ["**Total**", f"**{sum(HOURS.values())}**", f"**{h:g}**"]])}
""")

# ------------------------------------------------------------------ benchmark
page("benchmark.md", f"""
# Benchmark

What other courses and books teach, and what we do with it.

## Other universities

{table(["Course", "What it covers", "What we take from it"], [[f"[{a}]({u})", b, c] for a, u, b, c in bm.COURSES])}

{ul(bm.CHOICES)}

## Topic by topic

{table(["Topic", "Kurose & Ross, 9th ed.", "Peterson & Davie", "Here"], [list(r) for r in bm.TOPICS])}

## Up to date

{ul(bm.NEW)}

## MTCNA { "{ #mtcna }" }

The first MikroTik certificate has nine topics. All of them are prepared, none is required.

{table(["Topic", "Weeks"], [[n, ", ".join(map(str, w))] for n, w in MTCNA.values()])}

Source: [MTCNA outline, copy at Go Wireless NZ](https://www.gowifi.co.nz/specs/MTCNA_Outline.pdf).

## Changed from the last class

{table(["Before", "Now", "Why"], [list(r) for r in bm.CHANGES])}
""")

# ------------------------------------------------------------------ accreditation
def st(s): return lbl("st " + accred.STATUS[s][1], accred.STATUS[s][0])
def refs(ks): return ", ".join(accred.P[k] for k in ks) or "–"
n_all = [r[-1] for r in accred.ASIIN + accred.IABEE + accred.LAM]
page("accreditation.md", f"""
# Accreditation evidence

This page covers one course. Accreditation itself is decided for the whole study programme.

## Questions an assessor may ask

{table(["Question", "Short answer", "Where"], [[a, b, refs(c)] for a, b, c in accred.QUESTIONS])}

{table(["Status", "Meaning", "Criteria"], [[st("ready"), "The design is complete and visible on this site", n_all.count("ready")], [st("semester"), "The method is defined. Proof is created while the class runs", n_all.count("semester")], [st("programme"), "Shown by the programme. This course gives a part", n_all.count("programme")]])}

!!! note "What can be said today"
    The course **is designed according to OBE**: outcomes, activities and assessment are connected and can be checked. That it is **implemented** can be shown after the semester, with scores, samples and an improvement record.

## LAM INFOKOM and national standards

{table(["Source", "What it asks", "In this course", "Where", "Status"], [[a, b, c, refs(d), st(s)] for a, b, c, d, s in accred.LAM])}

## IABEE, computing programmes (2025)

{table(["Criterion", "In this course", "Where", "Status"], [[a, b, refs(d), st(s)] for a, b, d, s in accred.IABEE])}

Communication (1.2.c) and teamwork (1.2.e) are practised every week but not measured here, so this course does not claim them. The link to IABEE outcomes is a course-level proposal; the programme decides the official mapping.

## ASIIN, General Criteria (2026)

{table(["Criterion", "What it asks", "In this course", "Where", "Status"], [[a, b, c, refs(d), st(s)] for a, b, c, d, s in accred.ASIIN])}

## Evidence to collect

{chr(10).join(f"**{t}**{chr(10)}{chr(10)}" + chr(10).join("- [ ] " + x for x in xs) + chr(10) for t, xs in accred.EVIDENCE)}

## Sources

{ul(accred.SOURCES)}

Criteria are summarised in our own words. Use the original documents for a formal self-evaluation.
""")
import devices  # noqa: E402
with open(os.path.join(DOCS, "assets", "devices.js"), "w", encoding="utf-8", newline="\n") as f: f.write(devices.script())
print("ok", len([1 for _, _, f in os.walk(DOCS) for x in f if x.endswith(".md")]), "pages")
