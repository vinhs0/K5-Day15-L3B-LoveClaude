"""Công cụ của bài toán — đọc bản tổng hợp câu sai theo Day (spec.md §4 "AI dựa vào đâu").

Mỗi công cụ là một hàm Python có @tool. Docstring ghi đúng 4 ý: tên · input · output · có tác động ra ngoài không.
Cả 3 công cụ CHỈ ĐỌC `data/wrong_answers_summary.json` (dựng bằng `python data/build_summary.py`,
data/DATA_CARD.md Dataset 2 + 3). File đó đã gộp theo câu, không có cột hv, không có mã học viên.
Không công cụ nào gửi tin, ghi điểm hay ghi vào hệ thống bài nộp.
"""
import json
import os

from tracing import tool, TOOLS  # noqa: F401  (TOOLS: danh sách công cụ đã đăng ký)

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
# Đổi nguồn bằng biến SUMMARY_PATH (vd bản thử data/test/wrong_answers_summary_test.json); tương đối tính từ gốc repo.
# Không đặt biến này khi chạy eval: số `expected` của bộ câu thử lấy từ data thật.
_summary = (os.environ.get("SUMMARY_PATH") or "").strip() or os.path.join("data", "wrong_answers_summary.json")
SUMMARY_PATH = _summary if os.path.isabs(_summary) else os.path.join(ROOT, _summary)
MIN_N = 10  # N < 10 lượt trả lời lần đầu của một câu → mau_nho (spec.md §4, G10)

_cache = {"mtime": None, "data": None}


def _load():
    """Đọc file tổng hợp (nạp lại nếu file đổi). Thiếu file → lỗi kỹ thuật, để bay ra."""
    if not os.path.exists(SUMMARY_PATH):
        raise FileNotFoundError("Chưa có data/wrong_answers_summary.json — chạy: python data/build_summary.py")
    mtime = os.path.getmtime(SUMMARY_PATH)
    if _cache["mtime"] != mtime:
        with open(SUMMARY_PATH, encoding="utf-8") as f:
            _cache["data"] = json.load(f)
        _cache["mtime"] = mtime
    return _cache["data"]


def _days():
    return _load().get("days", {})


def _synthetic():
    return bool(_load().get("meta", {}).get("lop_synthetic"))


def _item(raw):
    n = int(raw["n"])
    sai = int(raw["sai"])
    return {
        "ref": raw["ref"],
        "kc_code": raw.get("kc_code"),
        "nguon": raw.get("nguon"),
        "sai": sai,
        "n": n,
        "pct": round(100 * sai / n, 1) if n else 0.0,
        "mau_nho": n < MIN_N,
    }


@tool
def get_wrong_answers(day: str, lop: str = None) -> dict:
    """get_wrong_answers — câu sai lần đầu của một Day (và một lớp nếu có), đã gộp theo câu.
    Input: day mã "DayNN" (bắt buộc) · lop mã lớp (str) hoặc None = mọi lớp.
    Output: {"flag": "du_mau" | "mau_nho" | "khong_co_du_lieu" | "khong_co_lop",
             "scope": {day, lop, lop_synthetic, hoc_vien, luot, sai, so_cau, mau_nho},
             "items": [{ref, kc_code, nguon, sai, n, pct, mau_nho}, ...]}
      items chỉ gồm câu có ít nhất 1 lượt sai, xếp theo sai giảm dần (rồi N giảm dần).
      Không có mã học viên. Lớp không tồn tại → flag khong_co_lop, KHÔNG trả số cả Day.
    Tác động ra ngoài: không (chỉ đọc)."""
    days = _days()
    block = days.get(day)
    if not block:
        return {"flag": "khong_co_du_lieu", "scope": {"day": day, "lop": lop}, "items": []}
    if lop:
        block = (block.get("by_lop") or {}).get(lop)
        if not block:
            return {"flag": "khong_co_lop", "scope": {"day": day, "lop": lop}, "items": []}

    all_items = [_item(i) for i in block.get("items", [])]
    items = [i for i in all_items if i["sai"] > 0]
    items.sort(key=lambda i: (-i["sai"], -i["n"], i["ref"]))
    mau_nho = bool(all_items) and all(i["mau_nho"] for i in all_items)
    scope = {
        "day": day,
        "lop": lop,
        "lop_synthetic": bool(lop) and _synthetic(),
        "hoc_vien": block.get("hoc_vien"),
        "luot": block.get("luot"),
        "sai": block.get("sai"),
        "so_cau": block.get("so_cau"),
        "mau_nho": mau_nho,
    }
    return {"flag": "mau_nho" if mau_nho else "du_mau", "scope": scope, "items": items}


@tool
def list_days() -> list:
    """list_days — các Day có dữ liệu bài nộp có chấm.
    Input: không. Output: [{"day": "Day04", "has_data": True, "luot": 382, "mau_nho": False}, ...] theo thứ tự Day.
      mau_nho = mọi câu của Day đều có N < 10.
    Tác động ra ngoài: không (chỉ đọc)."""
    out = []
    for day, block in sorted(_days().items()):
        ns = [int(i["n"]) for i in block.get("items", [])]
        out.append({"day": day, "has_data": bool(block.get("luot")), "luot": block.get("luot"),
                    "mau_nho": bool(ns) and all(n < MIN_N for n in ns)})
    return out


@tool
def list_classes(day: str) -> dict:
    """list_classes — mã lớp có bài nộp trong một Day.
    Input: day mã "DayNN". Output: {"day", "classes": [...], "synthetic": bool}.
      synthetic = True: bảng gán lớp do nhóm tự sinh (data/DATA_CARD.md Dataset 3), không phải lớp thật.
      Day không có dữ liệu → classes rỗng.
    Tác động ra ngoài: không (chỉ đọc)."""
    block = _days().get(day) or {}
    return {"day": day, "classes": sorted((block.get("by_lop") or {}).keys()), "synthetic": _synthetic()}
