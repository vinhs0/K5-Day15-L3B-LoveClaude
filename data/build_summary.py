"""Dựng data/wrong_answers_summary.json từ answers.csv (data/DATA_CARD.md Dataset 2 + 3). Chỉ thư viện chuẩn.

Chạy: python data/build_summary.py [đường_dẫn_answers.csv]
      (mặc định data/data/preclass/answers.csv — file BTC, không commit)

Quy tắc (giống evidence/scripts/teacher_wrong_answers.py):
  - chỉ giữ dòng có chấm đúng/sai (was_correct = True/False) và lan_thu = 1;
  - Day lấy từ lesson_id (program-dayNN:…);
  - gộp theo (Day, ref) → sai / n.
Phân lớp (Dataset 3, SYNTHETIC): data BTC không có cột lớp. Mỗi mã học viên được gán vào H201 hoặc H202
bằng cách xếp mã theo thứ tự, xáo với seed 42 rồi chia lần lượt. Bảng gán chỉ nằm trong bộ nhớ lúc chạy,
KHÔNG ghi ra file. File kết quả không có cột hv và không có chuỗi mã học viên.
"""
import csv
import json
import os
import random
import re
import sys
from collections import Counter, defaultdict
from datetime import date

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SRC = sys.argv[1] if len(sys.argv) > 1 else os.path.join(ROOT, "data", "data", "preclass", "answers.csv")
OUT = sys.argv[2] if len(sys.argv) > 2 else os.path.join(ROOT, "data", "wrong_answers_summary.json")
IS_TEST = len(sys.argv) > 2  # ghi ra file khác mặc định = bản thử (vd data/make_test_answers.py)
CLASSES = ["H201", "H202"]   # mã lớp ví dụ, synthetic (chưa xác nhận là mã thật)
SEED = 42
STUDENT_CODE = re.compile(r"\bL0\d{3}\b")


def day_of(row):
    m = re.search(r"day(\d+)", row.get("lesson_id") or "")
    return "Day%02d" % int(m.group(1)) if m else None


def assign_classes(learners):
    """hv → lớp (synthetic). Xếp mã, xáo với seed cố định, chia lần lượt để hai lớp gần bằng nhau."""
    ordered = sorted(learners)
    random.Random(SEED).shuffle(ordered)
    return {hv: CLASSES[i % len(CLASSES)] for i, hv in enumerate(ordered)}


def aggregate(rows):
    """Gộp các dòng (đã lọc) theo ref. Trả số tổng + danh sách câu, KHÔNG có hv."""
    per_ref = defaultdict(lambda: {"sai": 0, "n": 0, "kc": Counter(), "nguon": Counter()})
    for r in rows:
        x = per_ref[r["ref"]]
        x["n"] += 1
        x["sai"] += r["was_correct"] == "False"
        kc = (r.get("kc_code") or "").strip()
        if kc and not kc.startswith("program-"):   # kc_code = module_code thì coi như không có
            x["kc"][kc] += 1
        x["nguon"][r.get("nguon") or ""] += 1
    items = []
    for ref, x in per_ref.items():
        items.append({
            "ref": ref,
            "kc_code": x["kc"].most_common(1)[0][0] if x["kc"] else None,
            "nguon": x["nguon"].most_common(1)[0][0] or None,
            "sai": x["sai"],
            "n": x["n"],
        })
    items.sort(key=lambda i: (-i["sai"], -i["n"], i["ref"]))
    return {
        "hoc_vien": len({r["hv"] for r in rows}),
        "luot": len(rows),
        "sai": sum(i["sai"] for i in items),
        "so_cau": len(items),
        "items": items,
    }


def main():
    if not os.path.exists(SRC):
        sys.exit("Không thấy %s — đặt file answers.csv của BTC vào data/data/preclass/ (không commit)." % SRC)
    with open(SRC, encoding="utf-8-sig") as f:
        rows = list(csv.DictReader(f))
    first = [r for r in rows if r["lan_thu"] == "1" and r["was_correct"] in ("True", "False") and day_of(r)]
    lop_of = assign_classes({r["hv"] for r in rows if r.get("hv")})

    by_day = defaultdict(list)
    for r in first:
        by_day[day_of(r)].append(r)

    days = {}
    for d in sorted(by_day):
        block = aggregate(by_day[d])
        per_lop = defaultdict(list)
        for r in by_day[d]:
            per_lop[lop_of[r["hv"]]].append(r)
        block["by_lop"] = {lop: aggregate(per_lop[lop]) for lop in sorted(per_lop)}
        days[d] = block

    out = {
        "meta": {
            "nguon": "%s%s, lan_thu = 1, was_correct = True/False, gộp theo (Day, ref)" % (
                os.path.basename(SRC), " (DỮ LIỆU THỬ, synthetic)" if IS_TEST else " (data BTC)"),
            "du_lieu_thu": IS_TEST,
            "script": "data/build_summary.py",
            "ngay_dung": date.today().isoformat(),
            "lop_synthetic": True,
            "lop_ghi_chu": "by_lop là phân lớp GIẢ LẬP (seed %d, %s), data BTC không có cột lớp — chỉ để chạy thử "
                           "nhánh có lớp, không dùng làm bằng chứng" % (SEED, " / ".join(CLASSES)),
            "classes": CLASSES,
        },
        "days": days,
    }
    text = json.dumps(out, ensure_ascii=False, indent=1)
    if STUDENT_CODE.search(text) or '"hv"' in text:
        sys.exit("DỪNG: kết quả có chuỗi giống mã học viên hoặc khoá hv — không ghi file.")
    with open(OUT, "w", encoding="utf-8", newline="\n") as f:
        f.write(text + "\n")

    print("Đã ghi %s" % os.path.relpath(OUT, ROOT))
    print("Lượt lần đầu có chấm: %d · %d Day · %d cặp (Day, ref) · sai %d"
          % (len(first), len(days), sum(b["so_cau"] for b in days.values()), sum(b["sai"] for b in days.values())))
    for d, b in days.items():
        lops = ", ".join("%s %d hv/%d lượt" % (k, v["hoc_vien"], v["luot"]) for k, v in b["by_lop"].items())
        print("  %s: %d hv · %d lượt · sai %d · %d câu · lớp(synthetic): %s"
              % (d, b["hoc_vien"], b["luot"], b["sai"], b["so_cau"], lops))


if __name__ == "__main__":
    main()
