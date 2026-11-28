"""Sinh dữ liệu THỬ (synthetic) cho các câu học viên làm đúng / sai — chỉ để test giao diện và luồng. Chỉ thư viện chuẩn.

Chạy:  python data/make_test_answers.py
Ra:    data/test/answers_test.csv                 (cùng cột với answers.csv của BTC)
       data/test/wrong_answers_summary_test.json  (dựng bằng data/build_summary.py từ file trên)
Dùng:  PowerShell  $env:SUMMARY_PATH = "data/test/wrong_answers_summary_test.json"; python server.py
       Git Bash    SUMMARY_PATH=data/test/wrong_answers_summary_test.json python server.py

KHÔNG phải dữ liệu thật, KHÔNG dùng làm bằng chứng hay chạy eval (eval cần data/wrong_answers_summary.json thật).
Mã học viên là T0001, T0002… (không trùng dạng L0xxx của data BTC). Nội dung câu hỏi không có — chỉ có mã câu như data thật.

Mỗi Day là một kịch bản test, số sai / N ĐẶT TRƯỚC (không ngẫu nhiên) để biết trước kết quả phải thấy.
Chỉ việc chọn HỌC VIÊN NÀO sai là ngẫu nhiên (seed cố định). Bảng kết quả mong đợi: data/test/README.md.
"""
import csv
import os
import random
import subprocess
import sys
from datetime import datetime, timedelta, timezone

for _stream in (sys.stdout, sys.stderr):
    try:
        _stream.reconfigure(encoding="utf-8", errors="replace")
    except Exception:
        pass

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
OUT_DIR = os.path.join(ROOT, "data", "test")
CSV_OUT = os.path.join(OUT_DIR, "answers_test.csv")
JSON_OUT = os.path.join(OUT_DIR, "wrong_answers_summary_test.json")
SEED = 2026
COLUMNS = ["id", "hv", "nguon", "lesson_id", "module_code", "kc_code", "ref", "lan_thu", "was_correct", "du_doan",
           "co_feedback", "la_reply_that", "trang_thai_cham", "intervention_id", "learning_mode", "rubric_bam_bai",
           "rubric_y_moi", "rubric_dung_ngu_canh", "do_dai_noi_dung", "created_at"]

# (day, lesson slug, số học viên, [(ref, kc_code, nguon, module, n lượt lần đầu, sai lần đầu), ...], ghi chú kịch bản)
DAYS = [
    ("Day01", "prompt-co-ban", 40, [
        ("d01-on-prompt-vai-tro", "prompt_role_setting", "pre_post_post", 1, 40, 18),
        ("d01-on-few-shot-vi-du", "few_shot_examples", "pre_post_post", 2, 40, 12),
        ("d01-on-nhiet-do", "temperature_sampling", "pre_post_post", 3, 40, 9),
        ("d01-on-dinh-dang-dau-ra", "output_format_control", "pre_post_post", 2, 38, 9),
        ("d01-on-gioi-han-context", "context_window_limits", "pre_post_post", 3, 39, 3),
        ("d01-on-llm-la-gi", "llm_basics", "pre_post_post", 1, 40, 0),
        ("lab:d01-lab-viet-prompt:sua-loi", "prompt_debugging", "thuc_hanh", 4, 8, 6),
        ("lab:d01-lab-viet-prompt:chay-thu", "prompt_debugging", "thuc_hanh", 4, 8, 0),
    ], "bình thường: có thứ tự rõ, hai câu cùng 9 sai (N lớn hơn đứng trước), một câu 0 sai, một câu lab N < 10"),
    ("Day02", "rag-co-ban", 12, [
        ("d02-on-rag-chia-doan", "chunking_strategy", "pre_post_post", 1, 10, 7),
        ("d02-on-rag-embedding", "embedding_similarity", "pre_post_post", 2, 9, 6),
        ("d02-on-rag-top-k", "retrieval_top_k", "pre_post_post", 2, 10, 2),
        ("d02-on-rag-trich-nguon", "citation_grounding", "pre_post_post", 3, 11, 0),
    ], "sát ngưỡng mẫu nhỏ: N = 10 KHÔNG gắn mau_nho, N = 9 có gắn"),
    ("Day03", "agent-co-ban", 4, [
        ("d03-on-agent-vong-lap", "agent_loop_control", "pre_post_post", 1, 4, 3),
        ("d03-on-agent-dung-khi", "agent_stop_condition", "pre_post_post", 1, 3, 2),
        ("d03-on-agent-chon-cong-cu", "tool_selection", "pre_post_post", 2, 4, 1),
        ("day03-agent-co-ban:m02:s010", "tool_selection", "video_quiz", 2, 2, 1),
    ], "mẫu nhỏ toàn bộ: mọi câu N < 10 → cảnh báo vàng cho cả Day"),
    ("Day04", "eval-co-ban", 15, [
        ("d04-on-eval-bo-cau-thu", "eval_test_set", "pre_post_post", 1, 15, 0),
        ("d04-on-eval-metric", "eval_metrics", "pre_post_post", 1, 15, 0),
        ("d04-on-eval-nguoi-cham", "human_grading", "pre_post_post", 2, 14, 0),
    ], "cả lớp làm đúng hết: không có câu sai, không gọi model"),
    ("Day05", "chi-phi-va-trace", 20, [
        ("d05-on-trace-token", "token_accounting", "pre_post_post", 1, 20, 8),
        ("d05-on-chi-phi-thang", "monthly_cost_estimate", "pre_post_post", 2, 20, 5),
        ("lab:d05-lab-doc-trace:tim-buoc-loi", "trace_debugging", "thuc_hanh", 3, 12, 4),
    ], "có làm lại (lan_thu = 2) và dòng không chấm: các dòng đó phải bị BỎ QUA khi đếm"),
]
# Day05: thêm lượt làm lại cho người sai lần đầu (đa số làm lại đúng) — không được tính vào sai / N
RETRY_REFS = {"d05-on-trace-token", "d05-on-chi-phi-thang"}
UNGRADED_PER_DAY = {"Day05": 10}  # dòng chat không chấm (was_correct rỗng) — không được tính


def main():
    rng = random.Random(SEED)
    rows, seq, hv_next = [], 0, 1
    base_time = datetime(2026, 11, 5, 13, 0, tzinfo=timezone.utc)

    def add(**kw):
        nonlocal seq
        seq += 1
        row = {c: "" for c in COLUMNS}
        row.update(id="T%06d" % seq, du_doan="False", co_feedback="True", la_reply_that="False",
                   trang_thai_cham="khong_can", rubric_bam_bai="0", rubric_y_moi="0", rubric_dung_ngu_canh="0",
                   do_dai_noi_dung="0")
        row.update({k: str(v) for k, v in kw.items()})
        rows.append(row)

    for d_index, (day, slug, n_hv, questions, _note) in enumerate(DAYS):
        dd = day[3:]
        lesson = "program-day%s:%s" % (dd, slug)
        learners = ["T%04d" % (hv_next + i) for i in range(n_hv)]
        hv_next += n_hv
        day_time = base_time + timedelta(days=d_index)
        for ref, kc, nguon, module, n, sai in questions:
            assert n <= n_hv and sai <= n, (day, ref)
            who = rng.sample(learners, n)
            wrong = set(rng.sample(who, sai))
            for hv in who:
                t = day_time + timedelta(minutes=rng.randint(0, 600), seconds=rng.randint(0, 59))
                common = dict(hv=hv, nguon=nguon, lesson_id=lesson, module_code="%s:module-%d" % (lesson, module),
                              kc_code=kc, ref=ref)
                add(lan_thu=1, was_correct=hv not in wrong, du_doan=rng.random() < 0.1, created_at=t.isoformat(), **common)
                if ref in RETRY_REFS and hv in wrong:
                    t2 = t + timedelta(minutes=rng.randint(2, 30))
                    add(lan_thu=2, was_correct=rng.random() < 0.75, created_at=t2.isoformat(), **common)
        for i in range(UNGRADED_PER_DAY.get(day, 0)):
            t = day_time + timedelta(minutes=rng.randint(0, 600))
            add(hv=rng.choice(learners), nguon="chat", lesson_id=lesson, module_code="%s:module-1" % lesson,
                kc_code="%s:module-1" % lesson, ref="C%05d" % (i + 1), lan_thu=1, was_correct="",
                trang_thai_cham="da_cham", created_at=t.isoformat())

    rows.sort(key=lambda r: r["created_at"])
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(CSV_OUT, "w", encoding="utf-8-sig", newline="") as f:
        w = csv.DictWriter(f, fieldnames=COLUMNS)
        w.writeheader()
        w.writerows(rows)
    print("Đã ghi %s (%d dòng, %d học viên giả lập)" % (os.path.relpath(CSV_OUT, ROOT), len(rows), hv_next - 1))

    # Dựng bản tổng hợp bằng ĐÚNG script dùng cho data thật, để test cả bước gộp
    return subprocess.call([sys.executable, os.path.join(ROOT, "data", "build_summary.py"), CSV_OUT, JSON_OUT])


if __name__ == "__main__":
    sys.exit(main())
