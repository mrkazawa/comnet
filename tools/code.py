# -*- coding: utf-8 -*-
"""Completion codes, for the lecturer. Same formula as docs/assets/core.js.
  python tools/code.py 0706012110001 3                 one code: NIM, week
  python tools/code.py check answers.csv 3 > out.csv   CSV with the columns nim,code: adds ok or wrong
A code shows that the quiz was passed with this NIM. It is a nudge, not proof: the formula is public."""
import csv, re, sys


def code(nim, week):
    h = 2166136261
    for c in f"comnet-2027|{nim}|{week}": h = ((h ^ ord(c)) * 16777619) & 0xFFFFFFFF
    h ^= h >> 15
    h = (h * 2246822507) & 0xFFFFFFFF
    h ^= h >> 13
    A, s = "ACDEFHJKLMNPQRTUVWXY34679", ""
    for i in range(6):
        s += A[h % 25]
        h = h // 25 + (7919 if i == 2 else 0)
    return s


if __name__ == "__main__":
    if len(sys.argv) == 4 and sys.argv[1] == "check":
        with open(sys.argv[2], encoding="utf-8-sig", newline="") as f: rows = list(csv.DictReader(f))
        out = csv.writer(sys.stdout, lineterminator="\n")
        out.writerow(["nim", "code", "result"])
        for r in rows:
            nim, got = re.sub(r"\D", "", r["nim"]), r["code"].strip().upper()
            out.writerow([nim, got, "ok" if got == code(nim, int(sys.argv[3])) else "wrong"])
    elif len(sys.argv) == 3: print(code(re.sub(r"\D", "", sys.argv[1]), int(sys.argv[2])))
    else: raise SystemExit(__doc__)
