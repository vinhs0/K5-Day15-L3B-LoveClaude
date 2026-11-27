#!/usr/bin/env python3
"""H2 - cau hoi giua video va bai on cuoi ngay. Chi dung thu vien chuan.
Dung: python h2_quiz.py [thu_muc_data]   (mac dinh ../../../data/preclass so voi file nay)
Dinh nghia C1..C16 xem evidence/mining/h2-quiz.md muc 1."""
import csv, json, os, sys, collections, statistics
from datetime import datetime

HERE = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(HERE, "..", "..", "..", "data", "preclass"))


def load(name):
    with open(os.path.join(D, name), encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def pct(x, n):
    return "%d/%d (%.1f%%)" % (x, n, 100.0 * x / n) if n else "%d/0 (n/a)" % x


def P(s=""):
    print(s)


def ts(s):
    return datetime.fromisoformat(s)


def med(v):
    return statistics.median(v) if v else float("nan")


ev = load("events.csv")
ans = load("answers.csv")
rew = load("rewards.csv")
lrn = load("learners.csv")
for r in ev:
    r["j"] = json.loads(r["data"]) if r["data"] else {}
ev.sort(key=lambda r: r["occurred_at"])
by = collections.defaultdict(list)
for r in ev:
    by[r["type"]].append(r)

active = {r["hv"] for r in ev}
NA = len(active)
P("== 0. Quy mo ==")
P("learners.csv: %d tai khoan; active (co >=1 dong events): %d" % (len(lrn), NA))
P("events %d dong, answers %d dong, khoang %s -> %s" % (len(ev), len(ans), ev[0]["occurred_at"][:10], ev[-1]["occurred_at"][:10]))
DAYS = 21
SCALE = 30.0 / DAYS
P("cua so %d ngay; quy thang = nhan %.3f" % (DAYS, SCALE))

# ---------------- C1-C3
P("\n== C1-C3: cau hoi giua video ==")
op, ds = by["quiz_item_opened"], by["quiz_item_dismissed"]
sk = [r for r in ds if r["j"].get("skipped_stop") is True]
P("C1a skipped_stop=true / quiz_item_opened: " + pct(len(sk), len(op)))
P("C1b skipped_stop=true / quiz_item_dismissed: " + pct(len(sk), len(ds)))
P("so nguoi mo >=1 cau: %s ; so nguoi co >=1 skipped_stop=true: %s" % (pct(len({r['hv'] for r in op}), NA), pct(len({r['hv'] for r in sk}), NA)))
P("so (hv,cau) khac nhau duoc mo: %d ; so lan mo lap lai cung (hv,cau): %d" % (len({(r['hv'], r['j']['question_id']) for r in op}), len(op) - len({(r['hv'], r['j']['question_id']) for r in op})))
P("quiz_key (ma ghi trong data, thuc te 1 ma cho ca ngay, khong phai ma video): %d ; so cau: %d" % (len({r['j']['quiz_key'] for r in op}), len({r['j']['question_id'] for r in op})))
# ghep mo-dong
pend = {}
pairs = []  # (dwell, skipped, hv, qid)
unmatched = 0
for r in ev:
    if r["type"] == "quiz_item_opened":
        k = (r["hv"], r["j"]["question_id"])
        if k in pend:
            unmatched += 1
        pend[k] = ts(r["occurred_at"])
    elif r["type"] == "quiz_item_dismissed":
        k = (r["hv"], r["j"]["question_id"])
        if k in pend:
            pairs.append(((ts(r["occurred_at"]) - pend.pop(k)).total_seconds(), r["j"].get("skipped_stop"), k[0], k[1]))
unmatched += len(pend)
P("C2 mo ma khong co dong dong di theo sau: " + pct(unmatched, len(op)))
P("so cap mo-dong ghep duoc: %d" % len(pairs))
dw = sorted(p[0] for p in pairs)
P("thoi gian mo->dong (giay): p10=%.1f p25=%.1f median=%.1f p75=%.1f p90=%.1f" % tuple(dw[int(len(dw) * q)] for q in (.1, .25, .5, .75, .9)))
for th in (3, 5, 10):
    n = sum(1 for p in pairs if p[0] < th)
    P("C3 dong nhanh < %ds: %s ; so nguoi: %s" % (th, pct(n, len(pairs)), pct(len({p[2] for p in pairs if p[0] < th}), NA)))
P("skipped_stop=true: thoi gian mo->dong median %.1fs (n=%d)" % (med([p[0] for p in pairs if p[1]]), sum(1 for p in pairs if p[1])))
P("skipped_stop=true theo ngay: " + str(dict(collections.Counter(r['lesson_id'].split(':')[0][-5:] for r in sk))))
P("Vi du skipped: " + "; ".join("%s %s %s" % (r['hv'], r['j']['question_id'], r['occurred_at'][:16]) for r in sk[:5]))

# ---------------- C4-C6
P("\n== C4-C6: tua / xem lot qua cau hoi ==")
sd = by["video_seeked"]
cs = collections.Counter(r["j"].get("crossed_stop") for r in sd)
P("C4 crossed_stop=true / video_seeked: " + pct(cs.get(True, 0), len(sd)) + " ; gia tri cua co: " + str(dict(cs)))
# quiz_key luon la dXX-rY-v01 cho ca ngay, nen KHONG dung de tim video. Video that cua cau hoi = video cung (bai, module).
vmod = {}
for r in ev:
    if r["video"] and r["type"] in ("video_seeked", "video_segments_flushed", "video_opened") and r["kc_code"]:
        vmod[(r["lesson_id"], r["kc_code"].split(":")[-1])] = r["video"]
stops = collections.defaultdict(dict)  # video -> {qid: giay}
no_video = 0
for r in op:
    v = vmod.get((r["lesson_id"], r["kc_code"].split(":")[-1]))
    if v:
        stops[v][r["j"]["question_id"]] = r["j"]["at_video_seconds"]
    else:
        no_video += 1
P("video that co cau hoi (ghep theo bai+module): %d ; so cau ghep duoc: %d ; lan mo khong ghep duoc video: %d" % (len(stops), sum(len(v) for v in stops.values()), no_video))
fw = [r for r in sd if r["video"] in stops and r["j"]["to"] > r["j"]["from"]]
cross = 0
cross_h = set()
for r in fw:
    for q, s in stops[r["video"]].items():
        if r["j"]["from"] < s <= r["j"]["to"]:
            cross += 1
            cross_h.add(r["hv"])
            break
P("C5 tua tien tren video co cau hoi, vuot moc >=1 cau: " + pct(cross, len(fw)) + " ; so nguoi " + pct(len(cross_h), NA))
P("   (tong video_seeked %d, trong do tren video co cau hoi %d, tien %d)" % (len(sd), sum(1 for r in sd if r['video'] in stops), len(fw)))
opened = {(r["hv"], r["j"]["question_id"]) for r in op}
seg = collections.defaultdict(list)  # (hv,video) -> list of (a,b)
for r in by["video_segments_flushed"]:
    if r["video"] in stops:
        for a, b in r["j"].get("segments", []):
            seg[(r["hv"], r["video"])].append((a, b))
reached = passed = 0
passed_h = set()
for (h, vk), sg in seg.items():
    for q, s in stops[vk].items():
        if any(b >= s - 0.5 for a, b in sg):
            reached += 1
            if any(a < s <= b - 2 for a, b in sg) or any(a >= s for a, b in sg):
                if (h, q) not in opened:
                    passed += 1
                    passed_h.add(h)
# C6b gop: (hv,cau) toi moc ma khong thay cau nao hoac chi co dong skipped_stop
skipped_pairs = {(r["hv"], r["j"]["question_id"]) for r in sk}
nonskip_pairs = {(r["hv"], r["j"]["question_id"]) for r in ds if r["j"].get("skipped_stop") is False}
reached_set = set()
passed_set = set()
for (h, vk), sg in seg.items():
    for q, s_ in stops[vk].items():
        if any(b >= s_ - 0.5 for a, b in sg):
            reached_set.add((h, q))
            if (any(a < s_ <= b - 2 for a, b in sg) or any(a >= s_ for a, b in sg)) and (h, q) not in opened:
                passed_set.add((h, q))
bypass_any = {k for k in reached_set if k in passed_set or (k in skipped_pairs and k not in nonskip_pairs)}
P("C6b (hv,cau) toi moc va bi bo (khong hien cau HOAC chi co dong skipped_stop, khong co lan dong skipped=false): " + pct(len(bypass_any), len(reached_set)) + " ; so nguoi " + pct(len({k[0] for k in bypass_any}), NA))
P("C6 (hv,cau) xem toi moc, co doan xem phu qua moc >2s ma khong co quiz_item_opened: " + pct(passed, reached) + " ; so nguoi " + pct(len(passed_h), NA))

# ---------------- C7-C9
P("\n== C7-C9: dung lan dau ==")
pp1 = [a for a in ans if a["nguon"] == "pre_post_post" and a["lan_thu"] == "1"]
okp = sum(1 for a in pp1 if a["was_correct"] == "True")
P("C7 pre_post_post lan dau dung: " + pct(okp, len(pp1)) + " ; so nguoi lam: %d" % len({a['hv'] for a in pp1}))
P("   cac gia tri was_correct: " + str(dict(collections.Counter(a['was_correct'] for a in pp1))) + " ; co_feedback=True: " + pct(sum(1 for a in pp1 if a['co_feedback'] == 'True'), len(pp1)))
vq = [a for a in ans if a["nguon"] == "video_quiz"]
P("C8 video_quiz: %d dong, lan_thu=1 dung: %s ; ngay: %s ; so nguoi %d" % (len(vq), pct(sum(1 for a in vq if a['lan_thu'] == '1' and a['was_correct'] == 'True'), sum(1 for a in vq if a['lan_thu'] == '1')), sorted({a['created_at'][:10] for a in vq}), len({a['hv'] for a in vq})))
d13o = [r for r in op if "day13" in r["j"]["question_id"]]
P("   quiz_item_opened Day13: %d lan mo ; ngay: %s" % (len(d13o), dict(collections.Counter(r['occurred_at'][:10] for r in d13o))))
o25 = [r for r in op if r["occurred_at"] >= "2026-11-25"]
vqk = {(a["hv"], a["ref"]) for a in vq}
P("   lan mo tu 25/11: %d ; trong do co dong video_quiz tuong ung: %d" % (len(o25), sum(1 for r in o25 if (r['hv'], r['j']['question_id']) in vqk)))
P("   video_quiz trong events.csv answer_submitted: %d" % sum(1 for r in by['answer_submitted'] if r['j'].get('nguon') == 'video_quiz'))
P("   -> cac lan mo truoc 25/11 khong co dong video_quiz nao trong answers.csv (cau tra loi giua video khong duoc ghi o giai doan do)")


def grp(key, minn):
    g = collections.defaultdict(lambda: [0, 0])
    for a in pp1:
        g[key(a)][0] += 1
        g[key(a)][1] += a["was_correct"] == "True"
    return g


P("\nC9a theo bai (lesson) - dung lan dau:")
for k, (n, c) in sorted(grp(lambda a: a["lesson_id"], 0).items()):
    P("  %-55s %s" % (k, pct(c, n)))
P("C9b KC thap nhat (n>=15), 10 KC:")
g = grp(lambda a: a["kc_code"], 15)
low = sorted([(c / n, k, n, c) for k, (n, c) in g.items() if n >= 15])
for r, k, n, c in low[:10]:
    P("  %-50s %s" % (k, pct(c, n)))
P("  (so KC co n>=15: %d tren tong %d KC)" % (len(low), len(g)))
P("C9c cau (ref) thap nhat (n>=15), 10 cau:")
g = grp(lambda a: a["ref"], 15)
low = sorted([(c / n, k, n, c) for k, (n, c) in g.items() if n >= 15])
for r, k, n, c in low[:10]:
    P("  %-45s %s" % (k, pct(c, n)))
P("  (so cau n>=15: %d tren tong %d cau; cau dung >=90%%: %d)" % (len(low), len(g), sum(1 for x in low if x[0] >= .9)))
perl = collections.Counter(a["hv"] for a in pp1 if a["was_correct"] == "False")
P("so nguoi co >=1 lan sai lan dau o bai on: " + pct(len(perl), NA) + " ; so nguoi lam bai on: %d" % len({a['hv'] for a in pp1}))
P("so nguoi sai >=3 lan (tren cua so): %d ; trung binh sai/nguoi (tren nguoi co sai) = %.2f" % (sum(1 for v in perl.values() if v >= 3), sum(perl.values()) / max(1, len(perl))))
am = [(r["j"]["answered_after_ms"], r["j"]["correct"]) for r in by["answer_submitted"] if r["j"].get("nguon") == "pre_post_post" and r["j"].get("lan_thu") == 1 and "answered_after_ms" in r["j"]]
P("thoi gian tra loi bai on (giay): median %.1f ; dung khi <5s: %s ; dung khi >=5s: %s" % (med([a / 1000 for a, _ in am]), pct(sum(1 for a, c in am if a < 5000 and c), sum(1 for a, c in am if a < 5000)), pct(sum(1 for a, c in am if a >= 5000 and c), sum(1 for a, c in am if a >= 5000))))

# ---------------- C10
P("\n== C10: co hien cau giua video vs dung o bai on (tuong quan) ==")
lessons_with_q = {r["lesson_id"] for r in op}
opens_by = collections.defaultdict(list)  # (hv,lesson)-> list of (time, dwell?)
for r in op:
    opens_by[(r["hv"], r["lesson_id"])].append(r["occurred_at"])
quick = collections.defaultdict(int)
for dwell, s, h, q in pairs:
    pass
# map (hv,qid)->lesson
q2l = {r["j"]["question_id"]: r["lesson_id"] for r in op}
qk = collections.defaultdict(lambda: [0, 0])  # (hv,lesson)->[quick,skip]
for dwell, s, h, q in pairs:
    if dwell < 5:
        qk[(h, q2l[q])][0] += 1
    if s:
        qk[(h, q2l[q])][1] += 1
sk_l = collections.defaultdict(int)
for r in sk:
    sk_l[(r["hv"], r["lesson_id"])] += 1
G = {"A co hien cau truoc khi lam bai on": [0, 0], "B khong hien cau truoc khi lam bai on": [0, 0], "C trong A: co dong nhanh<5s o bai do": [0, 0], "D trong A: khong dong nhanh<5s": [0, 0], "E trong A: co skipped_stop o bai do": [0, 0], "F trong A: khong skipped": [0, 0]}
lq_pp = [a for a in pp1 if a["lesson_id"] in lessons_with_q]
for a in lq_pp:
    k = (a["hv"], a["lesson_id"])
    seen = any(t < a["created_at"] for t in opens_by.get(k, []))
    ok = a["was_correct"] == "True"
    key = "A co hien cau truoc khi lam bai on" if seen else "B khong hien cau truoc khi lam bai on"
    G[key][0] += 1
    G[key][1] += ok
    if seen:
        kk = "C trong A: co dong nhanh<5s o bai do" if qk[k][0] > 0 else "D trong A: khong dong nhanh<5s"
        G[kk][0] += 1
        G[kk][1] += ok
        kk = "E trong A: co skipped_stop o bai do" if sk_l[k] > 0 else "F trong A: khong skipped"
        G[kk][0] += 1
        G[kk][1] += ok
P("pre_post lan dau tren cac bai co cau giua video: %d lan tra loi" % len(lq_pp))
for k, (n, c) in G.items():
    P("  %-45s %s" % (k, pct(c, n)))
hvA = {a["hv"] for a in lq_pp if any(t < a["created_at"] for t in opens_by.get((a["hv"], a["lesson_id"]), []))}
hvB = {a["hv"] for a in lq_pp if not any(t < a["created_at"] for t in opens_by.get((a["hv"], a["lesson_id"]), []))}
P("  so nguoi o A: %d ; o B: %d ; ca hai: %d" % (len(hvA), len(hvB), len(hvA & hvB)))
# A vs B chi tren nguoi co ca hai (so sanh trong cung nguoi)
w = {True: [0, 0], False: [0, 0]}
for a in lq_pp:
    if a["hv"] in hvA & hvB:
        seen = any(t < a["created_at"] for t in opens_by.get((a["hv"], a["lesson_id"]), []))
        w[seen][0] += 1
        w[seen][1] += a["was_correct"] == "True"
P("  chi tren nguoi o ca hai nhom: co hien cau %s ; khong hien cau %s" % (pct(w[True][1], w[True][0]), pct(w[False][1], w[False][0])))
P("  so (hv,bai) trong E (co skip): %d" % len({k for k, v in sk_l.items()}))

# ---------------- C11
P("\n== C11: sau khi sai o bai on ==")
wrong = [a for a in pp1 if a["was_correct"] == "False"]
P("sai lan dau: %d" % len(wrong))
retry = {(a["hv"], a["ref"]) for a in ans if a["nguon"] == "pre_post_post" and a["lan_thu"] != "1"}
P("  co lan_thu>=2 cung cau: " + pct(sum(1 for a in wrong if (a['hv'], a['ref']) in retry), len(wrong)))
later = collections.defaultdict(list)
for a in ans:
    if a["was_correct"] == "True":
        later[(a["hv"], a["kc_code"])].append(a["created_at"])
n_fix = sum(1 for a in wrong if any(t > a["created_at"] for t in later.get((a["hv"], a["kc_code"]), [])))
P("  sau do co cau DUNG khac (bat ky nguon) cung hv+kc_code: " + pct(n_fix, len(wrong)))
n_fix2 = sum(1 for a in wrong if any(b["hv"] == a["hv"] and b["kc_code"] == a["kc_code"] and b["nguon"] == "pre_post_post" and b["was_correct"] == "True" and b["created_at"] > a["created_at"] for b in pp1))
P("  sau do co cau pre_post DUNG khac cung hv+kc_code: " + pct(n_fix2, len(wrong)))
rc = collections.Counter(r["hanh_vi"] for r in rew)
P("  rewards.csv: " + str(dict(rc)) + " ; sua_sai: %d dong, %d nguoi, tong diem %d" % (rc.get('sua_sai', 0), len({r['hv'] for r in rew if r['hanh_vi'] == 'sua_sai'}), sum(int(r['diem']) for r in rew if r['hanh_vi'] == 'sua_sai')))
P("  sua_sai / sai lan dau o bai on: " + pct(rc.get("sua_sai", 0), len(wrong)))
ids = {a["id"]: a for a in ans}
P("  sua_sai evidence: " + ", ".join("%s(%s)" % (r['evidence_id'], ids[r['evidence_id']]['nguon'] if r['evidence_id'] in ids else '?') for r in rew if r['hanh_vi'] == 'sua_sai'))
kc_wrong = {(a["hv"], a["kc_code"]) for a in wrong}
P("  (hv,kc) co sai lan dau: %d ; trong do khong bao gio co cau dung nao sau do: %d" % (len(kc_wrong), sum(1 for k in kc_wrong if not any(t > min(a['created_at'] for a in wrong if (a['hv'], a['kc_code']) == k) for t in later.get(k, [])))))
cl = [r for r in by["chat_sent"] if r["j"].get("da_lam_question_id")]
P("  chat_sent co da_lam_question_id: %d" % len(cl))
# hoi AI cung bai sau khi sai
chat_h = collections.defaultdict(list)
for r in by["chat_sent"]:
    chat_h[r["hv"]].append(r["occurred_at"])
n_chat = 0
for a in wrong:
    t0 = ts(a["created_at"])
    if any(0 <= (ts(t) - t0).total_seconds() <= 600 for t in chat_h.get(a["hv"], [])):
        n_chat += 1
P("  nhan AI trong 10 phut sau lan sai lan dau: " + pct(n_chat, len(wrong)))

# ---------------- C12
P("\n== C12: cau du doan (thuc_hanh) ==")
th1 = [a for a in ans if a["nguon"] == "thuc_hanh" and a["lan_thu"] == "1"]
for lab, f in (("du_doan=True", lambda a: a["du_doan"] == "True"), ("du_doan=False", lambda a: a["du_doan"] != "True")):
    s = [a for a in th1 if f(a)]
    P("  thuc_hanh lan dau dung, %s: %s ; nguoi %d" % (lab, pct(sum(1 for a in s if a['was_correct'] == 'True'), len(s)), len({a['hv'] for a in s})))
P("  rewards du_doan: %d dong, %d nguoi (so cau du_doan lan dau: %d)" % (rc.get('du_doan', 0), len({r['hv'] for r in rew if r['hanh_vi'] == 'du_doan'}), sum(1 for a in th1 if a['du_doan'] == 'True')))
P("  thuc_hanh lan dau sai: %d, co lan_thu=2 sau do cung (hv,ref): %d" % (sum(1 for a in th1 if a['was_correct'] == 'False'), sum(1 for a in th1 if a['was_correct'] == 'False' and any(b['hv'] == a['hv'] and b['ref'] == a['ref'] and b['lan_thu'] != '1' for b in ans if b['nguon'] == 'thuc_hanh'))))
P("  cau du_doan o ngoai lab (nguon khac): %d" % sum(1 for a in ans if a['du_doan'] == 'True' and a['nguon'] not in ('thuc_hanh',) and a['nguon'] != 'chat'))

# ---------------- C13
P("\n== C13: tu giai thich ==")
gt = [a for a in ans if a["nguon"] == "giai_thich"]
labs_with = {a["ref"].split(":")[1] for a in gt}
lo = [r for r in by["lab_opened"] if r["j"]["lab_key"] in labs_with]
P("giai_thich: %d dong, %d nguoi ; lab co buoc giai thich: %s" % (len(gt), len({a['hv'] for a in gt}), sorted(labs_with)))
P("  uptake gan dung = giai_thich / lab_opened cua cac lab nay: " + pct(len(gt), len(lo)) + " ; (hv,lab) mo: %d" % len({(r['hv'], r['j']['lab_key']) for r in lo}))
L = [int(a["do_dai_noi_dung"]) for a in gt]
P("  do dai ky tu: min %d median %.0f max %d ; <30 ky tu: %s ; >=100: %s" % (min(L), med(L), max(L), pct(sum(1 for x in L if x < 30), len(L)), pct(sum(1 for x in L if x >= 100), len(L))))
gr = [a for a in gt if a["trang_thai_cham"] == "da_cham"]
P("  da_cham %d ; bo_qua %d ; y_moi: %s ; bam_bai: %s" % (len(gr), sum(1 for a in gt if a['trang_thai_cham'] == 'bo_qua'), dict(collections.Counter(a['rubric_y_moi'] for a in gr)), dict(collections.Counter(a['rubric_bam_bai'] for a in gr))))
P("  y_moi=2 (nay y rieng): " + pct(sum(1 for a in gr if a['rubric_y_moi'] == '2'), len(gr)) + " ; rewards giai_thich: %d" % rc.get('giai_thich', 0))
P("  giai_thich ref: " + ", ".join(sorted({a['ref'] for a in gt})))
P("  text_submitted theo o: " + str(dict(collections.Counter(r['j'].get('field') for r in by['text_submitted']))))

# ---------------- C14
P("\n== C14: mini-lab ==")
lo, lc = by["lab_opened"], by["lab_completed"]
P("lab_opened %d dong (%d (hv,lab)), %d nguoi ; lab_completed %d dong (%d (hv,lab))" % (len(lo), len({(r['hv'], r['j']['lab_key']) for r in lo}), len({r['hv'] for r in lo}), len(lc), len({(r['hv'], r['j']['lab_key']) for r in lc})))
opn = {(r["hv"], r["j"]["lab_key"]) for r in lo}
cmp_ = {(r["hv"], r["j"]["lab_key"]) for r in lc}
P("  (hv,lab) mo nhung khong co lab_completed: " + pct(len(opn - cmp_), len(opn)))
P("  lab_completed skipped=true: " + pct(sum(1 for r in lc if r['j'].get('skipped')), len(lc)) + " ; nguoi co >=1 skip: " + pct(len({r['hv'] for r in lc if r['j'].get('skipped')}), len({r['hv'] for r in lo})))
P("  lab_completed steps_done<steps: " + pct(sum(1 for r in lc if r['j'].get('steps_done', 0) < r['j'].get('steps', 0)), len(lc)))
lp = collections.defaultdict(lambda: [0, 0, 0])
for r in lo:
    lp[r["j"]["lab_key"]][0] += 1
for r in lc:
    lp[r["j"]["lab_key"]][1] += 1
    lp[r["j"]["lab_key"]][2] += bool(r["j"].get("skipped"))
P("  lab co skip cao nhat (opened>=15), skipped/completed:")
for k, v in sorted(lp.items(), key=lambda kv: -(kv[1][2] / max(1, kv[1][1]))):
    if v[0] >= 15:
        P("    %-35s mo %d, xong %d, skip %d (%.0f%% cua xong)" % (k, v[0], v[1], v[2], 100.0 * v[2] / max(1, v[1])))
        if sum(1 for _ in range(1)) and k == "":
            break
P("  thuc_hanh lan dau dung (moi cau, ca du_doan va khong): " + pct(sum(1 for a in th1 if a['was_correct'] == 'True'), len(th1)))

# ---------------- C15
P("\n== C15: So hieu bai ==")
so = by["so_hieu_bai_opened"]
P("so_hieu_bai_opened: %d luot, %s ; luot co y_da_viet>0: %s" % (len(so), pct(len({r['hv'] for r in so}), NA) + " nguoi", pct(sum(1 for r in so if r['j'].get('y_da_viet', 0) > 0), len(so))))
first = min(r["occurred_at"] for r in so)
act_after = {r["hv"] for r in ev if r["occurred_at"] >= first[:10]}
P("  ngay dau tien thay su kien so: %s ; active tu ngay do: %d ; nguoi mo so / active tu ngay do: %s" % (first[:10], len(act_after), pct(len({r['hv'] for r in so}), len(act_after))))
rv = by["so_hieu_bai_reviewed"]
P("  reviewed: %d luot, %d nguoi ; muc: %s ; che_do: %s" % (len(rv), len({r['hv'] for r in rv}), dict(collections.Counter(r['j'].get('muc') for r in rv)), dict(collections.Counter(r['j'].get('che_do') for r in rv))))
P("  nghe_lai %d ; on_tap_shown %d ; on_tap_clicked %d" % (len(by['so_hieu_bai_nghe_lai']), len(by['so_hieu_bai_on_tap_shown']), len(by['so_hieu_bai_on_tap_clicked'])))
so_l = {(r["hv"], r["j"]["module_code"].rsplit(":", 1)[0]) for r in so}
pp_l = {(a["hv"], a["lesson_id"]) for a in pp1}
P("  (hv,bai) co mo so va co lam bai on: %d" % len(so_l & pp_l))


# ---------------- C17/C18 (kham pha them sau khi doc du lieu, dinh nghia ngay duoi)
P("\n== C17/C18: kham pha them (them sau khi thay du lieu, ghi ro trong md) ==")
# C17: (hv,video co cau hoi) co video_opened; bao nhieu chua bao gio toi cau dau tien cua video
first_stop = {v: min(d.values()) for v, d in stops.items()}
vo_pairs = {(r["hv"], r["video"]) for r in by["video_opened"] if r["video"] in stops}
reach_first = 0
for h, v in vo_pairs:
    if any(b >= first_stop[v] - 0.5 for a, b in seg.get((h, v), [])):
        reach_first += 1
P("C17 (hv,video co cau hoi) da mo video: %d ; da xem toi cau dau tien cua video do: %s" % (len(vo_pairs), pct(reach_first, len(vo_pairs))))
P("     nguoi mo >=1 video co cau: %d ; nguoi thay >=1 cau: %s" % (len({h for h, v in vo_pairs}), pct(len({r['hv'] for r in op}), len({h for h, v in vo_pairs}))))
# C18: (hv,bai) co mo video -> co lam bai on khong
vl = {(r["hv"], r["lesson_id"]) for r in by["video_opened"] if r["lesson_id"]}
if not vl:
    vl = {(r["hv"], [k for k in vmod if vmod[k] == r["video"]][0][0]) for r in by["video_opened"] if r["video"] in vmod.values()}
vl = {(h, l) for h, l in vl if l in lessons_with_q}
did = {(a["hv"], a["lesson_id"]) for a in pp1}
P("C18 (hv,bai) co mo video: %d ; trong do co lam bai on cuoi ngay (>=1 cau pre_post lan dau): %s" % (len(vl), pct(len(vl & did), len(vl))))
P("     nguoi mo video: %d ; nguoi co lam >=1 bai on: %s" % (len({h for h, l in vl}), pct(len({h for h, l in vl} & {h for h, l in did}), len({h for h, l in vl}))))
ci = load("completed_items.csv")
cl_ = {(r["hv"], r["lesson_id"]) for r in ci if ":module-" in r["item_code"] and r["lesson_id"] in lessons_with_q}
P("C18b (hv,bai) co danh dau xong >=1 module (completed_items): %d ; trong do co lam bai on: %s ; nguoi: %d" % (len(cl_), pct(len(cl_ & did), len(cl_)), len({h for h, l in cl_})))
mods_all = collections.defaultdict(set)
for r in ci:
    if ":module-" in r["item_code"]:
        mods_all[(r["hv"], r["lesson_id"])].add(r["item_code"])
big = {k for k, v in mods_all.items() if len(v) >= 4 and k[1] in lessons_with_q}
P("C18c (hv,bai) da danh dau xong >=4 module: %d ; co lam bai on: %s" % (len(big), pct(len(big & did), len(big))))

# ---------------- C16
P("\n== C16: impact ==")
nh = len({a["hv"] for a in pp1})
P("nguoi sai >=1 lan dau o bai on: " + pct(len(perl), NA) + " (tren nguoi lam bai on: " + pct(len(perl), nh) + ")")
P("tong lan sai lan dau: %d ; /nguoi active/21 ngay: %.2f ; quy thang: %.2f" % (len(wrong), len(wrong) / NA, len(wrong) / NA * SCALE))
P("  tren nguoi co sai: %.2f lan / 21 ngay, quy thang %.2f" % (sum(perl.values()) / len(perl), sum(perl.values()) / len(perl) * SCALE))
P("lan tra loi bai on / nguoi lam bai: %.2f" % (len(pp1) / nh))
P("diem thuong: tong rewards %d diem tren %d dong; sua_sai chi %d dong" % (sum(int(r['diem']) for r in rew), len(rew), rc.get('sua_sai', 0)))
P("so lan sai lan dau khong duoc 'sua sai' ghi nhan: %d / %d (diem co the nhan = 2 moi lan, tu uoc tinh)" % (len(wrong) - rc.get('sua_sai', 0), len(wrong)))
