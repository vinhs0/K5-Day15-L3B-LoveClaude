"""H1 - tro giang AI: hoi lai / thieu ngu canh / hanh vi sau khi duoc tra loi.
Chi dung stdlib. Chay: python h1_tutor.py [thu_muc_data]
Dinh nghia dem nam trong evidence/mining/h1-tutor.md muc 1; moi con so bao cao deu in ra o day."""
import csv, json, os, sys, statistics as st
from collections import Counter, defaultdict
from datetime import datetime, timedelta

HERE = os.path.dirname(os.path.abspath(__file__))
D = sys.argv[1] if len(sys.argv) > 1 else os.path.normpath(os.path.join(HERE, '../../../data/preclass'))
def rd(n): return list(csv.DictReader(open(os.path.join(D, n), encoding='utf-8-sig')))
def T(s): return datetime.fromisoformat(s)
def pct(x, n): return f"{x}/{n} ({(100*x/n if n else 0):.1f}%)"
def q(v, p):
    v = sorted(v); return v[min(len(v)-1, int(p*len(v)))] if v else float('nan')

learners = rd('learners.csv'); ev = rd('events.csv'); chat = {r['id']: r for r in rd('chat.csv')}
active = {e['hv'] for e in ev}
NA = len(active)
print(f"Hoc vien trong learners.csv: {len(learners)}; co hoat dong (co dong trong events.csv): {NA}")
for e in ev:
    e['_d'] = json.loads(e['data']) if e['data'] else {}
    e['_t'] = T(e['occurred_at'])
sent = {e['ref_id']: e for e in ev if e['type'] == 'chat_sent'}
rep = {e['ref_id']: e for e in ev if e['type'] == 'agent_replied'}
print("chat_sent:", len(sent), "agent_replied:", len(rep), "chat.csv:", len(chat))

# ---- A. Tap TA: tro giang AI, kind=question (hoc vien chu dong hoi)
TA = [c for c in chat.values() if c['agent_id'] == 'teaching_assistant' and c['kind'] == 'question']
print("\n== A. Ai hoi tro giang ==")
print("Luot hoi TA kind=question (mau so A):", len(TA), dict(Counter(c['channel'] for c in TA)))
asker = Counter(c['hv'] for c in TA)
print("Hoc vien hoi TA >=1 lan:", pct(len(asker), NA))
anyai = {c['hv'] for c in chat.values()}
print("Hoc vien nhan AI bat ky (ke ca ban hoc AI) >=1 lan:", pct(len(anyai), NA))
vals = sorted(asker.values())
print("So luot/nguoi (chi nhung nguoi co hoi): trung vi", st.median(vals), "TB %.2f" % st.mean(vals), "p90", q(vals, .9), "max", vals[-1])
for k in (1, 2, 3, 5, 10): print(f"  hoi >= {k} lan:", pct(sum(1 for v in vals if v >= k), NA))
print("Kenh x kind x agent (chat.csv):", dict(Counter((c['channel'], c['kind'], c['agent_id']) for c in chat.values())))
print("Slide text asked:", sum(1 for e in ev if e['type'] == 'slide_text_asked'), "dong;",
      pct(len({e['hv'] for e in ev if e['type'] == 'slide_text_asked'}), NA), "hoc vien")
print("So luot hoi TA theo ngay UTC:", dict(sorted(Counter(c['asked_at'][:10] for c in TA).items())))
print("chat_sent (TA) co video_seconds:", pct(sum(1 for c in TA if 'video_seconds' in sent[c['id']]['_d']), len(TA)))

# ---- B. Hoi lai
print("\n== B. Hoi lai ==")
ac = [(c, sent[c['id']]['_d'].get('ask_count')) for c in TA]
have = [x for x in ac if x[1] is not None]
print("B1 TA co truong ask_count:", pct(len(have), len(TA)), " phan bo:", dict(sorted(Counter(x[1] for x in have).items())))
print("B1 ask_count>1 / dong co truong:", pct(sum(1 for x in have if x[1] > 1), len(have)),
      "| / tat ca TA:", pct(sum(1 for x in have if x[1] > 1), len(TA)))
bytime = defaultdict(list)
for c in sorted(TA, key=lambda c: c['asked_at']): bytime[(c['hv'], c['transcript'])].append(c)
def reask(win_min):
    s = set()
    for lst in bytime.values():
        for i in range(1, len(lst)):
            if T(lst[i]['asked_at']) - T(lst[i-1]['asked_at']) <= timedelta(minutes=win_min): s.add(lst[i]['id'])
    return s
for w in (2, 5, 10, 30):
    r = reask(w)
    print(f"B2 hoi lai cung hv+cung video trong <= {w} phut sau cau TA truoc:", pct(len(r), len(TA)),
          "| so hv:", pct(len({chat[i]['hv'] for i in r}), len(asker)), "(mau so = nguoi co hoi TA)")
R5 = reask(5)
same_sec = 0; tot = 0
for lst in bytime.values():
    for i in range(1, len(lst)):
        if lst[i]['id'] in R5:
            tot += 1
            a = sent[lst[i-1]['id']]['_d'].get('video_seconds'); b = sent[lst[i]['id']]['_d'].get('video_seconds')
            if a is not None and b is not None and abs(a-b) < 1: same_sec += 1
print("B2' trong cac cau hoi-lai(5p): cung giay video (<1s) voi cau truoc:", pct(same_sec, tot))
chains = Counter()
for lst in bytime.values():
    run = 1
    for i in range(1, len(lst)):
        if lst[i]['id'] in R5: run += 1
        else:
            if run > 1: chains[run] += 1
            run = 1
    if run > 1: chains[run] += 1
print("Chuoi hoi lai (5p): do dai -> so chuoi:", dict(sorted(chains.items())))

# ---- C. Thieu ngu canh
print("\n== C. Cau tra loi cua TA ==")
RT = [rep[c['id']] for c in TA if c['id'] in rep]
mcp = [e for e in RT if 'missing_context' in e['_d']]
mc = [e for e in mcp if e['_d']['missing_context']]
print("C1 reply TA co truong missing_context:", pct(len(mcp), len(RT)))
print("C1 missing_context=True / reply TA co truong:", pct(len(mc), len(mcp)), "| so hv:", pct(len({e['hv'] for e in mc}), len(asker)), "(mau so = nguoi co hoi TA)")
print("   (cached, missing_context):", dict(Counter((e['_d']['cached'], e['_d']['missing_context']) for e in mcp)))
mcall = [e for e in rep.values() if 'missing_context' in e['_d']]
print("   (tham khao) tat ca agent_replied:", pct(sum(1 for e in mcall if e['_d']['missing_context']), len(mcall)))
ng = Counter((e['_d'].get('ngu_canh'), e['_d'].get('missing_context')) for e in mcp if 'ngu_canh' in e['_d'])
print("   theo (ngu_canh, missing_context):", dict(ng), "| ngay dau co ngu_canh:", min((e['occurred_at'][:10] for e in RT if 'ngu_canh' in e['_d']), default=None))
mday = defaultdict(lambda: [0, 0])
for e in mcp:
    mday[e['occurred_at'][:10]][1] += 1; mday[e['occurred_at'][:10]][0] += e['_d']['missing_context']
print("   missing_context theo ngay (x/n):", {k: f"{a}/{b}" for k, (a, b) in sorted(mday.items())})
vid = defaultdict(lambda: [0, 0])
for c in TA:
    e = rep.get(c['id'])
    if e and 'missing_context' in e['_d']:
        vid[c['transcript']][1] += 1; vid[c['transcript']][0] += e['_d']['missing_context']
tv = sorted(vid.items(), key=lambda kv: -kv[1][0])[:5]
print("   5 video nhieu missing_context nhat (x/n):", [(k, f"{a}/{b}") for k, (a, b) in tv])
print("   so video co >=1 missing_context:", pct(sum(1 for a, b in vid.values() if a), len(vid)), "(mau so = video co cau hoi TA)")
nxt = {}
for lst in bytime.values():
    for i in range(len(lst)-1): nxt[lst[i]['id']] = lst[i+1]['id']
g = defaultdict(lambda: [0, 0])
for cid, nid in nxt.items():
    e = rep.get(cid)
    if not e or 'missing_context' not in e['_d']: continue
    g[e['_d']['missing_context']][1] += 1
    g[e['_d']['missing_context']][0] += (T(chat[nid]['asked_at']) - T(chat[cid]['asked_at']) <= timedelta(minutes=5))
print("C2 sau reply TA, co cau TA tiep theo cung hv+video trong <=5p | reply truoc missing_context=True:", pct(*g[True]), "| =False:", pct(*g[False]),
      "(mau so = cac cau TA co cau ke tiep cung hv+video)")
lat = [e['_d']['latency_ms'] for e in RT]
print("C3 latency_ms reply TA: trung vi %.0f, TB %.0f, p90 %.0f, max %.0f; >=5s: %s; >10s: %s" % (
    st.median(lat), st.mean(lat), q(lat, .9), max(lat), pct(sum(1 for x in lat if x >= 5000), len(lat)), pct(sum(1 for x in lat if x > 10000), len(lat))))
print("   cached=True:", pct(sum(1 for e in RT if e['_d']['cached']), len(RT)))
print("   do dai tra loi (ky tu) trung vi", st.median(int(c['do_dai_tra_loi']) for c in TA), "; do dai cau hoi trung vi", st.median(int(c['do_dai_cau_hoi']) for c in TA))
moc = [e for e in RT if 'moc_trich_dan' in e['_d']]
withm = [e for e in moc if e['_d']['moc_trich_dan']]
print("C4 reply TA co truong moc_trich_dan:", pct(len(moc), len(RT)), "| ngay dau:", min(e['occurred_at'][:10] for e in moc))
print("   trong do co >=1 moc:", pct(len(withm), len(moc)), "; so moc TB / reply co moc: %.1f" % st.mean([len(e['_d']['moc_trich_dan']) for e in withm]))
print("   (missing_context, co_moc):", dict(Counter((e['_d'].get('missing_context'), bool(e['_d']['moc_trich_dan'])) for e in moc)))
print("   verdict/reply_kind tren reply TA:", dict(Counter(e['_d'].get('verdict') for e in RT if 'verdict' in e['_d'])), dict(Counter(e['_d'].get('reply_kind') for e in RT if 'reply_kind' in e['_d'])))
print("   verdict/reply_kind tren moi agent_replied:", dict(Counter(e['_d']['verdict'] for e in rep.values() if 'verdict' in e['_d'])),
      dict(Counter(e['_d']['reply_kind'] for e in rep.values() if 'reply_kind' in e['_d'])))

# ---- D. Hanh vi sau tra loi
print("\n== D. Sau khi TA tra loi (cung hv, cung video) ==")
vids = defaultdict(list); hid = defaultdict(list)
for e in ev:
    if e['type'] == 'video_seeked' and e['video']: vids[(e['hv'], e['video'])].append((e['_t'], e['_d']))
    if e['type'] == 'app_visibility_changed' and e['_d'].get('visible') is False: hid[e['hv']].append(e['_t'])
def back(hv, video, t0, t1, thr=10):
    n = 0; sec = 0
    for t, d in vids.get((hv, video), []):
        if t0 < t <= t1 and d.get('by') == 'player' and d['from'] - d['to'] >= thr:
            n += 1; sec += d['from'] - d['to']
    return n, sec
for N in (3, 5):
    thr = 10
    aft = bef = 0; aft_s = bef_s = 0; k = 0
    for c in TA:
        v = c['transcript'].split('/')[-1].replace('.txt', '')
        e = rep.get(c['id'])
        if not v or not e: continue
        ta, tb = e['_t'], T(c['asked_at'])
        a, asec = back(c['hv'], v, ta, ta+timedelta(minutes=N), thr)
        b, bsec = back(c['hv'], v, tb-timedelta(minutes=N), tb, thr)
        k += 1; aft += a > 0; bef += b > 0; aft_s += asec; bef_s += bsec
    print(f"D1 tua LUI >= {thr}s (by=player) trong {N}p SAU reply: {pct(aft, k)} | {N}p TRUOC luc hoi (doi chung): {pct(bef, k)}")
    print(f"   tong giay tua lui sau: {aft_s:.0f}s ({aft_s/60:.0f} phut)/{k} luot = {aft_s/k:.1f}s/luot; truoc: {bef_s:.0f}s = {bef_s/k:.1f}s/luot")
def hide_in(hv, t0, t1): return any(t0 < t <= t1 for t in hid.get(hv, []))
N = 60
a = b = k = 0
for c in TA:
    e = rep.get(c['id'])
    if not e: continue
    ta, tb = e['_t'], T(c['asked_at'])
    k += 1; a += hide_in(c['hv'], ta, ta+timedelta(seconds=N)); b += hide_in(c['hv'], tb-timedelta(seconds=N), tb)
print(f"D2 roi tab (visible=false) trong {N}s SAU reply TA: {pct(a, k)} | {N}s TRUOC luc hoi: {pct(b, k)}")

# ---- E. Ban hoc AI
print("\n== E. Ban hoc AI xen vao ==")
shown = [e for e in ev if e['type'] == 'agent_message_shown']
cm = [e for e in shown if e['_d'].get('agent_id', '').startswith('classmate')]
print("agent_message_shown tong:", len(shown), "theo agent:", dict(Counter(e['_d'].get('agent_id') for e in shown)))
cmi = [e for e in cm if e['_d'].get('intervention_id')]
print("E0 ban hoc AI co intervention_id:", len(cmi), "/", len(cm), "luot hien thi; hien cho", pct(len({e['hv'] for e in cmi}), NA), "hoc vien")
pairs = {(e['hv'], e['_d']['intervention_id']) for e in cmi}
repl = [c for c in chat.values() if c['intervention_id']]
rp = {(c['hv'], c['intervention_id']) for c in repl}
print("E1 so cap (hv, intervention) duoc hien:", len(pairs), "; cap co hoc vien tra loi lai:", pct(len(rp & pairs), len(pairs)),
      "| chat co intervention_id:", len(repl), "; cap tra loi khong khop cap hien thi:", len(rp - pairs))
print("   luot hien thi (dong) co tra loi (cung cap):", pct(sum(1 for e in cmi if (e['hv'], e['_d']['intervention_id']) in rp), len(cmi)))
print("   so intervention_id khac nhau:", len({e['_d']['intervention_id'] for e in cmi}), "; hv tra loi lai >=1:", pct(len({c['hv'] for c in repl}), NA))
print("   chat co intervention_id theo (kind, agent):", dict(Counter((c['kind'], c['agent_id']) for c in repl)))
byag = defaultdict(lambda: [0, 0])
for e in cmi:
    k2 = (e['hv'], e['_d']['intervention_id']); byag[e['_d']['agent_id']][1] += 1; byag[e['_d']['agent_id']][0] += k2 in rp
print("   ty le co tra loi theo loai ban hoc (x/luot hien thi):", {a2: f"{x}/{n}" for a2, (x, n) in byag.items()})
a = b = k = 0
for e in cmi:
    k += 1; a += hide_in(e['hv'], e['_t'], e['_t']+timedelta(seconds=60)); b += hide_in(e['hv'], e['_t']-timedelta(seconds=60), e['_t'])
print(f"E2 roi tab trong 60s SAU khi ban hoc AI hien: {pct(a, k)} | 60s TRUOC: {pct(b, k)}")
print("class_events (type, inserted):", dict(Counter((r['type'], json.loads(r['data']).get('inserted')) for r in rd('class_events.csv'))))

# ---- F. Quy mo
print("\n== F. Quy mo cho impact ==")
d0 = min(e['_t'] for e in ev); d1 = max(e['_t'] for e in ev)
days = (d1.date()-d0.date()).days+1
print("Cua so:", d0.date(), "->", d1.date(), "=", days, "ngay; he so quy thang = 30/%d = %.2f" % (days, 30/days))
print("Luot hoi TA / nguoi co hoi: %.2f (3 tuan) -> %.2f /thang" % (len(TA)/len(asker), len(TA)/len(asker)*30/days))
print("Luot hoi TA / hoc vien hoat dong (436): %.2f" % (len(TA)/NA))
rh = {chat[i]['hv'] for i in R5}
print("Cau hoi-lai(5p):", len(R5), "tu", pct(len(rh), NA), "hoc vien hoat dong =", "%.2f cau/nguoi" % (len(R5)/max(1, len(rh))), "-> thang %.2f" % (len(R5)/max(1, len(rh))*30/days))
print("Tong thoi gian cho latency TA: %.0f phut (%.1f s/luot)" % (sum(lat)/60000, sum(lat)/1000/len(lat)))

# ---- Vi du
print("\n== Vi du ==")
ex = []
for lst in bytime.values():
    for i in range(1, len(lst)):
        if lst[i]['id'] in R5:
            e0 = rep.get(lst[i-1]['id'])
            ex.append((lst[i-1]['id'], lst[i]['id'], lst[i]['hv'], lst[i]['transcript'], lst[i-1]['asked_at'][11:19], lst[i]['asked_at'][11:19],
                       'mc_truoc=%s' % (e0['_d'].get('missing_context') if e0 else None), 'ask_count=%s' % sent[lst[i]['id']]['_d'].get('ask_count'),
                       'len_q=%s' % lst[i]['do_dai_cau_hoi']))
for x in ex[::max(1, len(ex)//10)]: print(x)
print("vi du missing_context=True:", [(e['ref_id'], e['hv'], e['video'], e['occurred_at'][:19]) for e in mc[:6]])

# ---- Bo sung: tach giai doan + vi du co ma
print("\n== G. Bo sung ==")
early = [e for e in mcp if e['occurred_at'][:10] <= '2026-11-13']; late = [e for e in mcp if e['occurred_at'][:10] > '2026-11-13']
print("missing_context=True truoc/den 13/11 (UTC):", pct(sum(e['_d']['missing_context'] for e in early), len(early)), "| tu 14/11:", pct(sum(e['_d']['missing_context'] for e in late), len(late)))
d1v = [e for e in mcp if 'Day01' in e['video'] or 'd01-' in e['video']]
print("missing_context=True o video Day01:", pct(sum(e['_d']['missing_context'] for e in d1v), len(d1v)), "| video khac:", pct(sum(e['_d']['missing_context'] for e in mcp if e not in d1v), len(mcp)-len(d1v)))
print("Chuoi ask_count>=2 (id, hv, video, gio UTC, ask_count, video_seconds):")
for c in sorted(TA, key=lambda c: c['asked_at']):
    d = sent[c['id']]['_d']
    if d.get('ask_count', 0) >= 2 and c['hv'] in ('L0658', 'L0400', 'L0247'): print(" ", c['id'], c['hv'], c['transcript'], c['asked_at'][5:19], d['ask_count'], round(d.get('video_seconds', -1), 1))
print("Chuoi 3 cau cua L0424 Day01 v02 (id, gio, video_seconds, mc):")
for c in bytime[('L0424', 'Day01/d01-r1-v02.txt')][:5]:
    print(" ", c['id'], c['asked_at'][11:19], round(sent[c['id']]['_d'].get('video_seconds', -1), 1), rep[c['id']]['_d'].get('missing_context'))
print("Vi du ban hoc AI duoc tra loi (id chat, hv, agent, intervention):", [(c['id'], c['hv'], c['agent_id'], c['intervention_id'].split(':')[-2] if c['intervention_id'] else '') for c in repl[:3]])
ex_ni = [e for e in cmi if e['_d']['agent_id'] == 'classmate_note_taker'][:1]
print("Vi du note_taker hien (hv, giay video, intervention):", [(e['hv'], e['_d'].get('at_video_seconds'), e['_d']['intervention_id']) for e in ex_ni])
