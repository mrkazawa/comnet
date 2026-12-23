# -*- coding: utf-8 -*-
"""Automatic OBE and content checks. Run: python rps/check.py (also run before every publish)."""
import json, os, re, sys
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(ROOT, "rps"), os.path.join(ROOT, "book")]
from data import *              # noqa: E402,F403
from modules import MODULES     # noqa: E402
from weeks import WEEKS, HOURS  # noqa: E402
from activities import ACTS     # noqa: E402

CRIT = {c["id"]: (m, c) for m in MODULES for c in m["criteria"]}
LEVEL = {"explain": 2, "analyze": 4, "evaluate": 5}


def share(m, c):
    """Percent of the final grade carried by one criterion."""
    return m["weight"] * c["w"] / 100


def contributions():
    cpl, ind = {}, {}
    for m, c in CRIT.values():
        ind[c["ind"]] = ind.get(c["ind"], 0) + share(m, c)
        n = IND[c["ind"]][0]
        cpl[n] = cpl.get(n, 0) + share(m, c)
    return cpl, ind


def acts(wk): return [a for a in ACTS if a["wk"] == wk]
def hours(): return sum(HOURS.values()) * len(WEEKS) / 60


# Topics promised in the module content, by the week that teaches them
TOPICS = {
    1: ["client", "server", "packet", "OSI", "TCP/IP", "encapsulation"], 2: ["copper", "fibre", "frame", "MAC address", "switch", "ARP"],
    3: ["TCP", "UDP", "port", "DNS", "HTTPS", "QUIC"], 5: ["prefix", "mask", "private", "public", "IPv6"], 6: ["block size", "broadcast", "subnet"],
    7: ["VLSM", "overlap", "growth"], 9: ["backup", "DHCP", "DNS", "lease"], 10: ["routing table", "static", "default route", "failover"],
    11: ["masquerade", "port forwarding", "stateful", "firewall"], 13: ["2.4 GHz", "channel", "guest", "VLAN", "WPA3"], 14: ["latency", "loss", "queue", "WireGuard", "throughput"],
    15: ["baseline", "Netwatch", "Torch", "note"],
}


def run():
    R = []
    def t(name, ok, detail=""): R.append((name, bool(ok), detail))
    cpl, ind = contributions()
    # outcomes
    t("The course uses exactly the CPL assigned in Curriculum 2025 (CPL-3, CPL-5, CPL-9)", set(CPL) == {3, 5, 9} == set(cpl))
    t("The CPMK is word for word the text of Curriculum 2025", CPMK_ID == "Mahasiswa mampu menjelaskan konsep dasar jaringan komputer, menganalisis arsitektur jaringan berdasarkan model OSI dan TCP/IP, serta mengimplementasikan konfigurasi jaringan sederhana dengan mempertimbangkan aspek pengalamatan dan protokol komunikasi.")
    t("Every CPL is measured in at least two assignments", all(len({m["name"] for m, c in CRIT.values() if IND[c["ind"]][0] == n}) >= 2 for n in CPL))
    t("Every listed indicator is measured by at least one criterion", set(ind) == set(IND))
    t("The four Sub-CPMK together cover every part of the CPMK", {p for m in MODULES for p in m["parts"]} == set(CPMK_PARTS))
    t("Each Sub-CPMK has an observable verb that fits its Bloom level", all(m["verb"] in m["sub"] and LEVEL[m["verb"]] == m["level"] for m in MODULES))
    t("Each Sub-CPMK fits the 300-character limit in CEdX", all(len(m["sub"]) <= 300 for m in MODULES), str([len(m["sub"]) for m in MODULES]))
    # assessment
    t("There are exactly four assignments, one per Sub-CPMK: AFL-1, AFL-2, AFL-3 and ALP", [m["name"] for m in MODULES] == ["AFL-1", "AFL-2", "AFL-3", "ALP"])
    t("Assignment weights add up to 100%, and ALP is not above 25%", sum(m["weight"] for m in MODULES) == 100 and MODULES[-1]["weight"] <= 25)
    t("Assignment weight equals its share of the 16 weeks", all(m["weight"] == (m["weeks"][1] - m["weeks"][0] + 1) / 16 * 100 for m in MODULES))
    t("Rubric weights in each assignment add up to 100%", all(sum(c["w"] for c in m["criteria"]) == 100 for m in MODULES))
    t("Every criterion describes all four bands (D, C, B, A)", all(all(len(c[b]) > 15 for b in "DCBA") for _, c in CRIT.values()))
    t("Every criterion says why it measures its own CPL, and where the evidence is", all(f"CPL-{IND[c['ind']][0]}" in c["why"] and c["where"] for _, c in CRIT.values()))
    # alignment
    trained = {k: sorted({a["wk"] for a in ACTS if k in a["links"]}) for k in CRIT}
    few = {k: v for k, v in trained.items() if len(v) < 2 or max(v) >= CRIT[k][0]["weeks"][1]}
    t("Every criterion is practised in at least two weeks before it is assessed", not few, str(few))
    t("Every class activity practises at least one criterion of its own assignment", all(a["links"] and all(CRIT[k][0]["no"] == WEEKS[a["wk"] - 1]["mod"] for k in a["links"]) for a in ACTS))
    t("Each module has one feedback check-in before the assessment week", all([a["wk"] for a in ACTS if a["kind"] == "Check-in" and m["weeks"][0] <= a["wk"] <= m["weeks"][1]] == [m["weeks"][1] - 1] for m in MODULES))
    t("Assessment weeks add no new material", all(not acts(w["wk"]) for w in WEEKS if w.get("assess")))
    t("Every assignment has an AI level, allowed and forbidden uses, evidence, a way to verify and a consequence", all(m["ai"] in {n for n, *_ in AI_LEVELS} and m["ai_yes"] and m["ai_no"] and m["ai_evidence"] and m["ai_verify"] and m["ai_break"] for m in MODULES))
    # time
    t("Workload is at least 45 hours per credit (sks)", hours() >= 45 * COURSE["sks"], f"{hours():g} h")
    learn = [w["wk"] for w in WEEKS if not w.get("assess")]
    t("Every class session has three activities and fills exactly 150 minutes", all(len(acts(w)) == 3 and sum(a["min"] for a in acts(w)) + 20 == HOURS["session"] for w in learn))
    # lessons
    from render import LESSONS
    les = {c["wk"]: c for c in LESSONS}
    t("Every learning week has one lesson with a drawing, a simulation, a word list and sources", list(les) == learn and all(any(s.get("w") for s in c["secs"]) and c["look"] and c["words"] and len(c["deep"]) >= 2 for c in LESSONS))
    long_ = [(c["wk"], s["title"]) for c in LESSONS for s in c["secs"] if len(re.sub(r"(?m)^\|.*$", "", s["body"]).split()) > 90]
    t("No lesson section is longer than 90 words", not long_, str(long_))
    gone = [(wk, x) for wk, xs in TOPICS.items() for x in xs if x.lower() not in json.dumps(les[wk], ensure_ascii=False).lower()]
    t("Every topic in the lesson plan appears in the lesson of its week", not gone, str(gone))
    Q = [(c["wk"], q) for c in LESSONS for q in c["quiz"]]
    t("Every lesson quiz has ten questions with four different options and a reason", all(len(c["quiz"]) == 10 for c in LESSONS) and all(len(set(o)) == 4 and why for _, (_, o, why) in Q))
    t("No quiz question appears twice", len({q[0] for _, q in Q}) == len(Q))
    n = sum(len(o[0]) > max(map(len, o[1:])) for _, (_, o, _) in Q)
    t("The longest option does not give the answer away (at most 35%)", n <= .35 * len(Q), f"{n} of {len(Q)}")
    t("All nine topics of the MikroTik MTCNA outline are prepared", set(MTCNA) == set(range(1, 10)) and all(set(w) <= set(learn) for _, w in MTCNA.values()))
    return R


if __name__ == "__main__":
    res = run()
    for n, ok, d in res: print("PASS" if ok else "FAIL", "|", n, "|", d)
    print(contributions())
    raise SystemExit(0 if all(r[1] for r in res) else 1)
