"""Dem luot sai lan dau theo Day cho bai "Giang vien tong hop cau sai". Chi dung thu vien chuan.
Chay: python evidence/scripts/teacher_wrong_answers.py [duong_dan_answers.csv] [DayNN]
Quy uoc: lan_thu = 1, was_correct = True/False (bo dong rong = khong cham). Day lay tu lesson_id (program-dayNN:...)."""
import csv, re, sys
from collections import defaultdict
path = sys.argv[1] if len(sys.argv) > 1 else "data/data/preclass/answers.csv"
focus = sys.argv[2] if len(sys.argv) > 2 else "Day04"
MIN_N = 10  # nguong "mau_nho" tu dat (spec §4)
rows = list(csv.DictReader(open(path, encoding="utf-8-sig")))
def day(r):
    m = re.search(r"day(\d+)", r["lesson_id"] or "")
    return "Day%02d" % int(m.group(1)) if m else None
graded = lambda r: r["was_correct"] in ("True", "False")
first = [r for r in rows if r["lan_thu"] == "1" and graded(r) and day(r)]
later_ok = {(r["hv"], r["ref"]) for r in rows if r["was_correct"] == "True" and r["lan_thu"] != "1"}
by_day = defaultdict(list)
for r in first: by_day[day(r)].append(r)
print("Tong dong answers:", len(rows), "| luot lan dau co cham:", len(first),
      "| hoc vien:", len({r["hv"] for r in first}))
print("\nDay | luot_lan_dau | hv | sai | pct_sai | so_ref | ref>=30pct_sai (N>=%d) | ref N<%d" % (MIN_N, MIN_N))
for d in sorted(by_day):
    rs = by_day[d]; c = defaultdict(lambda: [0, 0])
    for r in rs:
        c[r["ref"]][1] += 1; c[r["ref"]][0] += r["was_correct"] == "False"
    sai = sum(v[0] for v in c.values())
    ok = [k for k, v in c.items() if v[1] >= MIN_N]
    hi = [k for k in ok if c[k][0] / c[k][1] >= .3]
    small = [k for k, v in c.items() if v[1] < MIN_N]
    print("%s | %d | %d | %d | %.1f%% | %d | %d/%d | %d" % (d, len(rs), len({r["hv"] for r in rs}),
          sai, 100 * sai / len(rs), len(c), len(hi), len(ok), len(small)))
wr = [r for r in first if r["was_correct"] == "False"]
nolater = [r for r in wr if (r["hv"], r["ref"]) not in later_ok]
print("\nToan bo Day: sai lan dau %d; khong co lan dung sau cung (hv, ref): %d" % (len(wr), len(nolater)))
rs = by_day[focus]; c = defaultdict(lambda: [0, 0])
for r in rs:
    c[r["ref"]][1] += 1; c[r["ref"]][0] += r["was_correct"] == "False"
w = [r for r in rs if r["was_correct"] == "False"]
print("%s: sai lan dau %d/%d; khong co lan dung sau cung: %d" % (focus, len(w), len(rs),
      sum((r["hv"], r["ref"]) not in later_ok for r in w)))
print("%s top ref theo so sai:" % focus)
for k, v in sorted(c.items(), key=lambda kv: -kv[1][0])[:6]:
    print("  %s sai %d/%d (%.1f%%)" % (k, v[0], v[1], 100 * v[0] / v[1]))
