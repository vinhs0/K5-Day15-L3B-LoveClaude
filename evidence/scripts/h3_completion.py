#!/usr/bin/env python3
"""H3 - hoc vien khong kip xem het pre-class / hoc don toi / bo do.
Chi dung stdlib. Usage: python h3_completion.py [data_dir]
Mac dinh data_dir = ../../../data/preclass tinh tu vi tri file script.

DINH NGHIA (chot truoc khi chay; xem evidence/mining/h3-completion.md muc 1):
 A  = hoc vien co hoat dong = hv co >=1 dong actor=learner trong events.csv (mong doi 436)
 Day(event) = DayNN tu lesson_id 'program-dayNN:...' ; neu lesson_id trong thi tu ma video 'dNN-...'
 Hoat dong (hv,Day) = hv co >=1 dong actor=learner gan voi Day do (hoac co module completed cua Day do)
 M(Day) = so module cua Day = module-N lon nhat thay trong completed_items; lab/kiem-tra-cuoi-ngay KHONG tinh
 Xong het (hv,Day) = completed_items co du module-1..M(Day)
 Gio VN = UTC+7.
 Luot hoc (tieu chi 2, chot truoc) = 1 dong video_opened.
"""
import csv, json, os, sys, collections, statistics
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.join(HERE, '..', '..', '..', 'data', 'preclass')
D = os.path.normpath(D)
TZ = timedelta(hours=7)


def rd(name):
    with open(os.path.join(D, name), encoding='utf-8-sig', newline='') as f:
        yield from csv.DictReader(f)


def vn(s):
    return datetime.fromisoformat(s) + TZ


def pct(x, n):
    return f"{x}/{n} ({100.0 * x / n:.1f}%)" if n else f"{x}/0 (n/a)"


def day_of(r):
    l = r['lesson_id']
    if l.startswith('program-day'):
        return int(l[11:13])
    v = r['video']
    if v and v[0] == 'd' and v[1:3].isdigit():
        return int(v[1:3])
    return None


def P(*a):
    print(*a)


def union(segs):
    segs = sorted((min(a, b), max(a, b)) for a, b in segs)
    tot = 0.0
    cs = ce = None
    for a, b in segs:
        if ce is None or a > ce:
            if ce is not None:
                tot += ce - cs
            cs, ce = a, b
        else:
            ce = max(ce, b)
    if ce is not None:
        tot += ce - cs
    return tot


# ---------- load ----------
learners = [r['hv'] for r in rd('learners.csv')]
P("== 0. QUY MO ==")
P("learners.csv:", len(learners))

completed = collections.defaultdict(set)      # (hv,day) -> {module numbers}
modmax = collections.defaultdict(int)
comp_times = []                               # (hv, day, dt)
n_ci = 0
for r in rd('completed_items.csv'):
    n_ci += 1
    d = int(r['lesson_id'][11:13])
    last = r['item_code'].rsplit(':', 1)[-1]
    if last.startswith('module-'):
        k = int(last[7:])
        completed[(r['hv'], d)].add(k)
        modmax[d] = max(modmax[d], k)
        comp_times.append((r['hv'], d, vn(r['completed_at'])))
P("completed_items.csv rows:", n_ci, "| dong module:", len(comp_times))
M = dict(modmax)
days = sorted(M)
P("M(Day) so module:", {f"D{d:02d}": M[d] for d in days})

active_hv = set()
act = {}
first_act = {}
last_act = {}
act_dates = collections.defaultdict(set)
day_events = collections.defaultdict(collections.Counter)
vo = []
ended_ev = []
sess = []
fl = collections.defaultdict(lambda: {'seg': [], 'hidden': 0})
vid_dur = {}
hid_events = vis_false = n_flush = rate_pos = rate_not1 = stall_flush = stall_ms_total = 0
quiz_skip = quiz_dismiss = seek_n = seek_cross = lab_skipped = lab_comp = 0
n_rows = n_agent = 0
watch_by_hour = collections.Counter()
ev_by_hour = collections.Counter()
for r in rd('events.csv'):
    n_rows += 1
    if r['actor'] != 'learner':
        n_agent += 1
        continue
    hv = r['hv']
    active_hv.add(hv)
    t = r['type']
    dt = vn(r['occurred_at'])
    d = day_of(r)
    if t != 'app_visibility_changed':
        ev_by_hour[dt.hour] += 1
    if d is not None:
        key = (hv, d)
        act[key] = True
        if key not in first_act or dt < first_act[key]:
            first_act[key] = dt
        if key not in last_act or dt > last_act[key]:
            last_act[key] = dt
        act_dates[key].add(dt.date())
        day_events[d][dt.date()] += 1
    data = json.loads(r['data']) if r['data'] else {}
    if t == 'video_opened':
        vo.append((hv, d, r['video'], dt))
    elif t == 'video_ended':
        ended_ev.append((hv, d, r['video']))
        vid_dur[r['video']] = max(vid_dur.get(r['video'], 0), data.get('duration', 0))
    elif t == 'video_segments_flushed':
        n_flush += 1
        p = fl[(hv, r['video'])]
        vid_dur[r['video']] = max(vid_dur.get(r['video'], 0), data.get('duration', 0))
        p['hidden'] += data.get('hidden_count', 0)
        p['seg'].extend(data.get('segments', []))
        if data.get('rate_changes', 0) > 0:
            rate_pos += 1
        if data.get('last_rate', 1) != 1:
            rate_not1 += 1
        if data.get('stall_count', 0) > 0:
            stall_flush += 1
        stall_ms_total += data.get('stall_ms', 0)
        watch_by_hour[dt.hour] += sum(max(0, b - a) for a, b in data.get('segments', []))
    elif t == 'session_started':
        sess.append((hv, dt, data.get('device_class', '?')))
    elif t == 'app_visibility_changed':
        hid_events += 1
        if data.get('visible') is False:
            vis_false += 1
    elif t == 'quiz_item_dismissed':
        quiz_dismiss += 1
        if data.get('skipped_stop'):
            quiz_skip += 1
    elif t == 'video_seeked':
        seek_n += 1
        if data.get('crossed_stop'):
            seek_cross += 1
    elif t == 'lab_completed':
        lab_comp += 1
        if data.get('skipped'):
            lab_skipped += 1

for (hv, d) in list(completed):
    act[(hv, d)] = True
    active_hv.add(hv)
A = sorted(active_hv)
NA = len(A)
P("events.csv rows:", n_rows, "| dong AI (agent) bo qua:", n_agent)
P("A = hoc vien co hoat dong:", NA, "tren", len(learners), "tai khoan")


def full(hv, d):
    return all(k in completed.get((hv, d), ()) for k in range(1, M[d] + 1))


# ---------- 1. Funnel ----------
P("\n== 1. FUNNEL THEO DAY (mau so moi dong = hv hoat dong o Day do) ==")
tot_ld = tot_inc = tot_full = tot_any = 0
inc_learners = set()
pl_inc = collections.Counter()
pl_act = collections.Counter()
for d in days:
    hv_d = [hv for hv in A if act.get((hv, d))]
    n = len(hv_d)
    anyc = sum(1 for hv in hv_d if completed.get((hv, d)))
    fu = sum(1 for hv in hv_d if full(hv, d))
    P(f"D{d:02d} (M={M[d]}) | hoat dong {pct(n, NA)} | >=1 module xong {pct(anyc, n)} | xong HET {pct(fu, n)} | chua xong het {pct(n - fu, n)} | bo do (co>=1 nhung chua het) {pct(anyc - fu, anyc)}")
    tot_ld += n
    tot_inc += n - fu
    tot_full += fu
    tot_any += anyc
    for hv in hv_d:
        pl_act[hv] += 1
        if not full(hv, d):
            pl_inc[hv] += 1
            inc_learners.add(hv)
P("TONG learner-day (hv x Day co hoat dong):", tot_ld)
P("  chua xong het module cua ngay do:", pct(tot_inc, tot_ld), "<-- TIEU CHI 1 (learner-day, chot truoc)")
P("  xong het:", pct(tot_full, tot_ld))
P("  co >=1 module xong:", pct(tot_any, tot_ld), "| trong do bo do (chua xong het):", pct(tot_any - tot_full, tot_any))
P("  hv co >=1 Day hoat dong ma chua xong het (cach tinh theo hoc vien, phu):", pct(len(inc_learners), NA))
P("  hv khong gan voi Day nao:", pct(sum(1 for hv in A if pl_act[hv] == 0), NA))
ever_full = sum(1 for hv in A if any(full(hv, d) for d in days))
P("  hv xong het >=1 Day:", pct(ever_full, NA))
P("  hv co hoat dong Day nhung chua tung xong het Day nao:", pct(sum(1 for hv in A if pl_act[hv] > 0 and not any(full(hv, d) for d in days)), NA))
vals = [pl_inc[hv] for hv in A if pl_act[hv] > 0]
valsd = [pl_act[hv] for hv in A if pl_act[hv] > 0]
P("  so Day chua-xong-het / hv (hv co Day hoat dong, n=%d): TB %.2f, trung vi %s, tong %d" % (len(vals), statistics.mean(vals), statistics.median(vals), sum(vals)))
P("  so Day hoat dong / hv: TB %.2f, trung vi %s" % (statistics.mean(valsd), statistics.median(valsd)))
P("  Module xong (pooled, so learner-day):", {f"m{k}": sum(1 for s in completed.values() if k in s) for k in range(1, 7)})
vo_pairs = collections.defaultdict(set)
for hv, d, v, dt in vo:
    vo_pairs[(hv, d)].add(v)
eng = [k for k, s in vo_pairs.items() if len(s) >= 2]
eng_inc = [k for k in eng if not full(*k)]
P("  Bien the chat: learner-day mo >=2 video khac nhau:", len(eng), "-> chua xong het:", pct(len(eng_inc), len(eng)))
ncomp_unw = sum(M[d] - sum(1 for k in range(1, M[d] + 1) if k in completed.get((hv, d), ())) for d in days for hv in A if act.get((hv, d)))

# ---------- 2. Gio hoc ----------
P("\n== 2. GIO HOC (gio VN) ==")
nvo = len(vo)
late = sum(1 for x in vo if x[3].hour >= 21)
night = sum(1 for x in vo if x[3].hour < 5)
P("video_opened:", nvo, "| sau 21:00 VN (21:00-23:59):", pct(late, nvo), "<-- TIEU CHI 2 (chot truoc)")
P("  00:00-04:59:", pct(night, nvo), "| 21:00-04:59:", pct(late + night, nvo))
hc = collections.Counter(x[3].hour for x in vo)
P("  video_opened theo gio VN:", {h: hc[h] for h in range(24)})
P("  % theo gio:", {h: round(100 * hc[h] / nvo, 1) for h in range(24)})
vo_l = {x[0] for x in vo}
cnt_l = collections.Counter(x[0] for x in vo)
late_cnt = collections.Counter(x[0] for x in vo if x[3].hour >= 21)
P("  hv co >=1 luot mo video:", pct(len(vo_l), NA), "| co >=1 luot sau 21:00:", pct(len(late_cnt), len(vo_l)), "| co >50% luot sau 21:00:", pct(sum(1 for hv in vo_l if late_cnt[hv] * 2 > cnt_l[hv]), len(vo_l)))
ns = len(sess)
P("session_started:", ns, "| sau 21:00:", pct(sum(1 for s in sess if s[1].hour >= 21), ns), "| 00-04:59:", pct(sum(1 for s in sess if s[1].hour < 5), ns))
tl = sum(ev_by_hour.values())
P("moi event hoc vien (tru app_visibility_changed):", tl, "| sau 21:00:", pct(sum(v for h, v in ev_by_hour.items() if h >= 21), tl))
ws = round(sum(watch_by_hour.values()))
P("giay xem (tong segments theo gio flush):", ws, "| sau 21:00:", pct(round(sum(v for h, v in watch_by_hour.items() if h >= 21)), ws))
ct = len(comp_times)
P("module completed:", ct, "| sau 21:00 VN:", pct(sum(1 for c in comp_times if c[2].hour >= 21), ct))
wdn = ['Thu2', 'Thu3', 'Thu4', 'Thu5', 'Thu6', 'Thu7', 'CN']
wdc = collections.Counter(x[3].weekday() for x in vo)
P("video_opened theo thu VN:", {wdn[i]: wdc[i] for i in range(7)})
wk = sum(wdc[i] for i in range(5))
we = wdc[5] + wdc[6]
P("  ngay thuong:", pct(wk, nvo), "| cuoi tuan:", pct(we, nvo))
sd = collections.Counter(s[1].weekday() for s in sess)
P("  session_started cuoi tuan:", pct(sd[5] + sd[6], ns))
cal = [datetime(2026, 11, 5).date() + timedelta(days=i) for i in range(21)]
nwe = sum(1 for c in cal if c.weekday() >= 5)
nwk = 21 - nwe
P("  05-25/11 co", nwk, "ngay thuong +", nwe, "ngay cuoi tuan; video_opened TB/ngay: thuong %.0f | cuoi tuan %.0f" % (wk / nwk, we / nwe))
dcn = collections.Counter(x[3].date() for x in vo)
P("  video_opened theo ngay lich VN:", {k.strftime('%d/%m(%a)'): dcn[k] for k in cal})
wl = collections.Counter()
wa = collections.Counter()
for x in vo:
    g = 'we' if x[3].weekday() >= 5 else 'wk'
    wa[g] += 1
    if x[3].hour >= 21:
        wl[g] += 1
P("  sau 21:00 trong ngay thuong:", pct(wl['wk'], wa['wk']), "| trong cuoi tuan:", pct(wl['we'], wa['we']))

# dong thoi: gio (ngay,gio VN) co >=30 hv khac nhau cung mo video -> nghi la buoi hoc truc tiep dung trang pre-class (GIA DINH)
binhv = collections.defaultdict(set)
for hv, d, v, dt in vo:
    binhv[(dt.date(), dt.hour)].add(hv)
spike = {k for k, s in binhv.items() if len(s) >= 30}
sp_n = sum(1 for hv, d, v, dt in vo if (dt.date(), dt.hour) in spike)
P("GIO DONG THOI (>=30 hv cung mo video trong 1 gio VN):", len(spike), "khung gio:", {f"{k[0]:%d/%m} {k[1]}h": len(binhv[k]) for k in sorted(spike)})
P("  video_opened roi vao cac khung do:", pct(sp_n, nvo), "| con lai ngoai khung do sau 21:00:", pct(sum(1 for hv, d, v, dt in vo if (dt.date(), dt.hour) not in spike and dt.hour >= 21), nvo - sp_n))
P("  hv co >=1 video_opened trong khung dong thoi:", pct(len({hv for hv, d, v, dt in vo if (dt.date(), dt.hour) in spike}), len(vo_l)))

# ---------- 3. Gan lop (gia dinh) ----------
P("\n== 3. THOI DIEM HOC SO VOI NGAY LOP (GIA DINH: 'ngay lop' DayNN ~ ngay VN co nhieu event hoc vien nhat cua Day do; data KHONG co lich lop that) ==")
peak = {}
for d in days:
    c = day_events[d]
    peak[d] = max(c, key=lambda k: (c[k], -k.toordinal()))
for d in days:
    tot = sum(day_events[d].values())
    P(f"D{d:02d} | ngay dau co hoat dong {min(day_events[d])} | ngay dong nhat {peak[d]} ({peak[d].strftime('%a')}) co {pct(day_events[d][peak[d]], tot)} event cua Day")
rel = collections.Counter()
ge2 = 0
for d in days:
    for hv in A:
        if (hv, d) in first_act:
            delta = (first_act[(hv, d)].date() - peak[d]).days
            rel['truoc' if delta < 0 else ('dung' if delta == 0 else 'sau')] += 1
            if delta >= 2:
                ge2 += 1
tr = sum(rel.values())
P("Ngay bat dau hoc Day cua tung (hv,Day) so voi ngay dong nhat (mau so = learner-day co event gan Day:", tr, "):")
for k, nm in (('truoc', 'truoc ngay dong nhat'), ('dung', 'dung ngay dong nhat'), ('sau', 'sau ngay dong nhat')):
    P("  ", nm, pct(rel[k], tr))
P("   bat dau >=2 ngay SAU ngay dong nhat:", pct(ge2, tr))
rv = collections.Counter()
for hv, d, v, dt in vo:
    if d in peak:
        rv[(dt.date() - peak[d]).days] += 1
P("video_opened theo (ngay - ngay dong nhat cua Day do):", dict(sorted(rv.items())))
rvn = sum(1 for hv, d, v, dt in vo if d in peak and dt.date() == peak[d] - timedelta(days=1) and dt.hour >= 21)
P("  video_opened toi >=21h hom TRUOC ngay dong nhat:", pct(rvn, nvo))
cd = collections.defaultdict(set)
for hv, d, v, dt in vo:
    if d is not None:
        cd[(hv, dt.date())].add(d)
cram = {k: v for k, v in cd.items() if len(v) >= 3}
P("(hv, ngay lich) mo video cua >=3 Day khac nhau trong 1 ngay:", pct(len(cram), len(cd)), "| so hv:", pct(len({k[0] for k in cram}), len(vo_l)))
done_t = collections.defaultdict(list)
for hv, d, dt in comp_times:
    done_t[(hv, d)].append(dt)
spans = []
for (hv, d), L in done_t.items():
    if full(hv, d) and (hv, d) in first_act:
        spans.append((max(L) - first_act[(hv, d)]).total_seconds() / 3600)
q = statistics.quantiles(spans, n=4)
P("learner-day xong het (n=%d): gio tu event dau Day toi module cuoi: trung vi %.1f h, p25 %.1f, p75 %.1f" % (len(spans), statistics.median(spans), q[0], q[2]))
P("  <=2 gio:", pct(sum(1 for s in spans if s <= 2), len(spans)), "| >24 gio:", pct(sum(1 for s in spans if s > 24), len(spans)))
P("learner-day hoc tren >=2 ngay lich khac nhau:", pct(sum(1 for s in act_dates.values() if len(s) >= 2), len(act_dates)))

# ---------- 4. Video ----------
P("\n== 4. VIDEO ==")
pairs_open = collections.Counter((hv, v) for hv, d, v, dt in vo)
pairs_end = {(hv, v) for hv, d, v in ended_ev}
P("video_opened (dong):", nvo, "| video_ended (dong):", len(ended_ev), "| ended/opened:", pct(len(ended_ev), nvo))
P("cap (hv,video) da mo:", len(pairs_open), "| co ended:", pct(len(pairs_end & set(pairs_open)), len(pairs_open)), "| ended khong co opened:", len(pairs_end - set(pairs_open)))
valid = {}
for k in pairs_open:
    du = vid_dur.get(k[1], 0)
    if du > 0:
        valid[k] = (union(fl[k]['seg']) if k in fl else 0.0, du)
P("cap khong biet do dai video (loai khoi coverage):", len(pairs_open) - len(valid))
for d in days:
    ps = [k for k in pairs_open if k[1].startswith(f"d{d:02d}")]
    pv = [k for k in ps if k in valid]
    P(f"D{d:02d} | cap mo {len(ps)} | co ended {pct(sum(1 for k in ps if k in pairs_end), len(ps))} | coverage>=90% {pct(sum(1 for k in pv if valid[k][0] >= 0.9 * valid[k][1]), len(pv))}")
nv = len(valid)
P("Coverage (hop cac quang segments / do dai video) tren", nv, "cap da mo:")
P("  >=90%:", pct(sum(1 for c, du in valid.values() if c >= 0.9 * du), nv), "| >=50%:", pct(sum(1 for c, du in valid.values() if c >= 0.5 * du), nv), "| <10%:", pct(sum(1 for c, du in valid.values() if c < 0.1 * du), nv))
ev_ = [k for k in valid if k in pairs_end]
P("  cap co ended nhung coverage<90% (segments co the ghi thieu):", pct(sum(1 for k in ev_ if valid[k][0] < 0.9 * valid[k][1]), len(ev_)))
unw = sum(max(0, du - c) for c, du in valid.values()) / 60
unw_hv = collections.Counter()
for (hv, v), (c, du) in valid.items():
    unw_hv[hv] += max(0, du - c) / 60
P("  phut video chua xem trong cac cap da mo (can duoi):", round(unw), "phut =", round(unw / 60, 1), "gio; hv co mo video n=%d: TB %.1f phut, trung vi %.1f" % (len(unw_hv), statistics.mean(unw_hv.values()), statistics.median(unw_hv.values())))
P("  cap mo >=2 lan:", pct(sum(1 for n in pairs_open.values() if n >= 2), len(pairs_open)))
import re
main_v = collections.defaultdict(set)
for v in vid_dur:
    if re.match(r'^d\d\d-r\d-v0[1-6]$', v):
        main_v[int(v[1:3])].add(v)
ended_hvd = collections.defaultdict(set)
for hv, d, v in ended_ev:
    ended_hvd[(hv, d)].add(v)
P("Kiem tra do (video xem het vs module danh dau xong). Bo Day02 vi co ma video lan nhieu phien ban.")
xa = xf = 0
for d in days:
    if d == 2 or not main_v[d]:
        continue
    allv = [k for k in act if k[1] == d and main_v[d] <= ended_hvd.get(k, set())]
    ff = sum(1 for k in allv if full(*k))
    xa += len(allv)
    xf += ff
    P(f"  D{d:02d}: {len(main_v[d])} video chinh; learner-day da video_ended du het: {len(allv)}; trong do xong het module: {pct(ff, len(allv))}")
P("  GOP: learner-day xem het video (ended du) ma van chua danh dau xong het module:", pct(xa - xf, xa), "(neu cao -> co the 'xong module' la thao tac rieng/ghi thieu)")
P("Toc do: flush co rate_changes>0:", pct(rate_pos, n_flush), "| last_rate != 1:", pct(rate_not1, n_flush), "(=> khong co du lieu tang toc)")
P("Stall: flush co stall_count>0:", pct(stall_flush, n_flush), "| tong stall:", round(stall_ms_total / 60000, 2), "phut")
hidset = {k for k in valid if fl[k]['hidden'] > 0} if valid else set()
P("Tab: app_visibility_changed:", hid_events, "| visible=false:", pct(vis_false, hid_events))
P("  cap co >=1 lan roi tab:", pct(len(hidset), nv))
c_h = sum(1 for k in hidset if valid[k][0] >= 0.9 * valid[k][1])
c_n = sum(1 for k in valid if k not in hidset and valid[k][0] >= 0.9 * valid[k][1])
P("  coverage>=90% o cap CO roi tab:", pct(c_h, len(hidset)), "| KHONG roi tab:", pct(c_n, nv - len(hidset)))
P("  co ended o cap CO roi tab:", pct(sum(1 for k in hidset if k in pairs_end), len(hidset)), "| KHONG roi tab:", pct(sum(1 for k in valid if k not in hidset and k in pairs_end), nv - len(hidset)))
P("Tua video:", seek_n, "| qua cau hoi (crossed_stop):", pct(seek_cross, seek_n))
P("Cau hoi giua video: dong", quiz_dismiss, "| bo qua (skipped_stop):", pct(quiz_skip, quiz_dismiss))
P("Lab: lab_completed", lab_comp, "| skipped:", pct(lab_skipped, lab_comp))

# ---------- 5. Thiet bi ----------
P("\n== 5. THIET BI ==")
dv = collections.Counter(s[2] for s in sess)
P("session_started theo device:", {k: pct(v, ns) for k, v in dv.items()})
hv_dev = collections.defaultdict(collections.Counter)
for hv, dt, dc_ in sess:
    hv_dev[hv][dc_] += 1
P("hv co session_started:", pct(len(hv_dev), NA), "| co >=1 phien tren phone:", pct(sum(1 for c in hv_dev.values() if c['phone'] > 0), len(hv_dev)))
prim = {hv: c.most_common(1)[0][0] for hv, c in hv_dev.items()}
P("thiet bi chinh (nhieu phien nhat):", dict(collections.Counter(prim.values())))
for dev in ('computer', 'phone'):
    ps = [k for k in valid if prim.get(k[0]) == dev]
    P(f"  cap cua hv thiet bi chinh={dev}: n={len(ps)} | co ended {pct(sum(1 for k in ps if k in pairs_end), len(ps))} | coverage>=90% {pct(sum(1 for k in ps if valid[k][0] >= 0.9 * valid[k][1]), len(ps))}")

# ---------- 6. Roi bo ----------
P("\n== 6. DROP-OFF Day01 -> Day13 ==")
d1 = {hv for hv in A if act.get((hv, 1))}
P("hv hoat dong o Day01:", pct(len(d1), NA), "| hv khong hoat dong Day01 (vao tu Day sau):", pct(NA - len(d1), NA))
for m in (2, 3, 5, 8, 10, 12, 13):
    P(f"  hv Day01 con hoat dong o Day>=D{m:02d}:", pct(sum(1 for hv in d1 if any(act.get((hv, d)) for d in days if d >= m)), len(d1)))
f1 = {hv for hv in d1 if full(hv, 1)}
P("hv xong het Day01:", pct(len(f1), len(d1)), "| trong do con hoat dong Day10+:", pct(sum(1 for hv in f1 if any(act.get((hv, d)) for d in days if d >= 10)), len(f1)))
nf1 = d1 - f1
P("hv Day01 chua xong het:", pct(len(nf1), len(d1)), "| trong do con hoat dong Day10+:", pct(sum(1 for hv in nf1 if any(act.get((hv, d)) for d in days if d >= 10)), len(nf1)))
for nm, a, b in (('tuan1 05-11/11', 5, 11), ('tuan2 12-18/11', 12, 18), ('tuan3 19-25/11', 19, 25)):
    s = {hv for hv, d, v, dt in vo if a <= dt.day <= b}
    P("  hv co mo video", nm, pct(len(s), NA))

# ---------- 7. Vi du ----------
P("\n== 7. VI DU (quy tac chon co dinh: hv dau tien theo thu tu ma thoa dieu kien; khong xep hang) ==")
ex = []


def first(cond, label):
    for hv in A:
        r = cond(hv)
        if r:
            ex.append((label, hv, r))
            return


def c1(hv):
    for d in days:
        if (hv, d) in first_act and len(completed.get((hv, d), ())) >= 2 and not full(hv, d):
            return f"Day{d:02d}: xong module {sorted(completed[(hv, d)])}/{M[d]}, hoat dong {first_act[(hv, d)]:%d/%m %H:%M} -> {last_act[(hv, d)]:%d/%m %H:%M} (VN)"


def c2(hv):
    for d in days:
        if act.get((hv, d)) and not completed.get((hv, d)) and len(act_dates[(hv, d)]) == 1 and vo_pairs.get((hv, d)):
            return f"Day{d:02d}: mo {len(vo_pairs[(hv, d)])} video, 0 module xong, chi hoc ngay {sorted(act_dates[(hv, d)])[0]:%d/%m}, bat dau {first_act[(hv, d)]:%H:%M}"


def c3(hv):
    for k, v in sorted(cram.items()):
        if k[0] == hv:
            return f"ngay {k[1]:%d/%m}: mo video cua Day {sorted(v)} trong cung 1 ngay lich"


def c4(hv):
    xs = [x for x in vo if x[0] == hv and x[3].hour >= 21]
    if len(xs) >= 5 and len(xs) == cnt_l[hv]:
        return f"{len(xs)}/{cnt_l[hv]} luot mo video deu sau 21:00 VN (vd {xs[0][3]:%d/%m %H:%M} {xs[0][2]})"


def c5(hv):
    if hv in d1 and not any(act.get((hv, d)) for d in days if d >= 3):
        return f"hoat dong Day01 ({len(completed.get((hv, 1), ()))}/{M[1]} module), khong hoat dong Day03+"


def c6(hv):
    for k, (c, du) in sorted(valid.items()):
        if k[0] == hv and c < 0.1 * du and fl[k]['hidden'] > 0:
            return f"video {k[1]}: coverage {100 * c / du:.0f}% ({c:.0f}/{du:.0f}s), roi tab {fl[k]['hidden']} lan"


def c7(hv):
    for d in days:
        if full(hv, d) and done_t.get((hv, d)):
            L = sorted(done_t[(hv, d)])
            if (L[-1] - L[0]).total_seconds() < 3600 and L[-1].hour >= 21 and len(L) >= 5:
                return f"Day{d:02d}: {len(L)} module xong trong {(L[-1] - L[0]).total_seconds() / 60:.0f} phut, xong luc {L[-1]:%d/%m %H:%M} VN"


def c8(hv):
    if hv in f1 and any(act.get((hv, d)) for d in days if d >= 10):
        return "xong het Day01 va van hoat dong Day10+"


def c9(hv):
    if prim.get(hv) == 'phone' and hv in d1:
        return f"thiet bi chinh phone ({hv_dev[hv]['phone']}/{sum(hv_dev[hv].values())} phien), Day01 xong {len(completed.get((hv, 1), ()))}/{M[1]} module"


for fn, lab in ((c1, 'bo do giua chung'), (c2, 'mo video, 0 module'), (c3, 'hoc don nhieu Day/1 ngay'), (c4, 'toan bo luot hoc sau 21h'),
                (c5, 'roi sau Day01-02'), (c6, 'mo video roi roi tab'), (c7, 'xong het mot mach luc toi'), (c8, 'ben bi'), (c9, 'dung dien thoai')):
    first(fn, lab)
for lab, hv, r in ex[:10]:
    P(f"  [{lab}] {hv}: {r}")

# ---------- 8. Impact ----------
P("\n== 8. SO CHO BANG IMPACT ==")
P("hv anh huong (>=1 Day hoat dong ma chua xong het):", pct(len(inc_learners), NA))
P("learner-day chua xong het:", tot_inc, "| /436 hv = %.2f lan/hv trong ~3 tuan (21 ngay) -> x30/21 = %.2f lan/hv/thang" % (tot_inc / NA, tot_inc / NA * 30 / 21))
P("  /hv bi anh huong (n=%d): %.2f lan/3 tuan -> %.2f lan/thang" % (len(inc_learners), tot_inc / len(inc_learners), tot_inc / len(inc_learners) * 30 / 21))
P("module chua xong trong cac learner-day co hoat dong:", ncomp_unw, "| /hv anh huong: %.1f" % (ncomp_unw / len(inc_learners)))
P("phut video chua xem (can duoi, chi video da mo):", round(unw), "phut tren", len(unw_hv), "hv = %.1f phut/hv/3 tuan -> %.1f phut/hv/thang" % (unw / len(unw_hv), unw / len(unw_hv) * 30 / 21))
P("done")
