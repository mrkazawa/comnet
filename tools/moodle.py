# -*- coding: utf-8 -*-
"""Write the lesson quizzes as Moodle GIFT files, one per week.  python tools/moodle.py OUT_FOLDER
In e-Learn: Question bank, Import, GIFT format."""
import os, re, sys
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "book"))
from lessons_a import LESSONS_A
from lessons_b import LESSONS_B


def esc(s): return re.sub(r"([~=#{}:])", r"\\\1", s.replace("`", ""))


def gift(c):
    out = [f"$CATEGORY: $course$/top/Computer Network/Week {c['wk']:02d}", ""]
    for i, (q, o, why) in enumerate(c["quiz"], 1):
        out += [f"::W{c['wk']:02d}-{i:02d}::{esc(q)} {{", "  =" + esc(o[0])] + ["  ~" + esc(x) for x in o[1:]] + ["  ####" + esc(why), "}", ""]
    return "\n".join(out)


if __name__ == "__main__":
    os.makedirs(sys.argv[1], exist_ok=True)
    for c in LESSONS_A + LESSONS_B:
        with open(os.path.join(sys.argv[1], f"week-{c['wk']:02d}.gift.txt"), "w", encoding="utf-8", newline="\n") as f: f.write(gift(c))
