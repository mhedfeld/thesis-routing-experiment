# Analysis of both batches (batch 1: 6 December 2026, 30 tasks; batch 2: 13 December 2026, 24 image tasks).
# The batch-1-only analysis as first reported is kept in analyze_batch1.py / results_batch1.json.
#
# Raters. Without human ratings the first and second rater are the AI raters in ratings/ (r1_*, r2_*).
# As soon as ratings_human/ holds the files exported by the rating page (human_rating/index.html), named
# h1_<anything>.json for the person who rated all results and h2_<anything>.json for the second person,
# the human raters become first and second rater, and the AI rater is reported as a comparison.
#   python3 analyze.py                 picks human ratings when they exist, else AI ratings
#   python3 analyze.py --raters ai     forces the AI raters (writes results_ai.json only)
# Output: results_<ai|human>.json, and results.json as a copy of the preferred one.
import json, glob, random, math, collections, os, shutil, sys, statistics as st

d = json.load(open('tasks.json')); T = {t['id']: t for t in d['tasks']}
jobs = {j['code']: j for j in json.load(open('jobs_all.json'))}
choices = json.load(open('choices.json'))
rec = {}
for f in glob.glob('records/*.json'):
    r = json.load(open(f)); rec[r['code']] = r
audio = json.load(open('audio.json'))

def load(prefix):
    out = {}
    for f in sorted(glob.glob(f'ratings/{prefix}_*.json')):
        for r in json.load(open(f)): out[r['code']] = r
    return out
HUMAN_DIR = os.environ.get('HUMAN_DIR', 'ratings_human')
def load_human(prefix):
    out = {}; names = []; secs = []
    for f in sorted(glob.glob(f'{HUMAN_DIR}/{prefix}_*.json') + glob.glob(f'{HUMAN_DIR}/{prefix}.json')):
        x = json.load(open(f))
        if x.get('format') != 'ad-rating-v1': sys.exit(f'{f} is not a file exported by the rating page')
        names.append(x.get('rater', '?'))
        for code, r in x['ratings'].items():
            if code in jobs: out[code] = r; secs.append(r.get('seconds') or 0)
    return out, ', '.join(names), secs
ai1 = load('r1'); ai2 = load('r2')
# Checklist revision of 14 December 2026: C5 "No visible errors" no longer counts defects of the product itself (they are C2).
# The AI raters re-rated C5 under the new wording for every result with a product photo that had C5 below 2 (c5_revision/).
# CHECKLIST=original switches the re-rating off. Human raters use the revised checklist from the start; nothing is changed in their files.
CHECKLIST = os.environ.get('CHECKLIST', 'revised')
ai1_orig = {c: dict(r) for c, r in ai1.items()}; ai2_orig = {c: dict(r) for c, r in ai2.items()}
REV = {'r1': {}, 'r2': {}}
for who, R in (('r1', ai1), ('r2', ai2)):
    for f in sorted(glob.glob(f'c5_revision/out_{who}_*.json')):
        for x in json.load(open(f)):
            if x['code'] in R and x.get('C5') in (0, 1, 2):
                REV[who][x['code']] = (R[x['code']]['C5'], x['C5'])
                if CHECKLIST == 'revised': R[x['code']] = dict(R[x['code']], C5=x['C5'])
HAVE_HUMAN = bool(glob.glob(f'{HUMAN_DIR}/h1_*.json') + glob.glob(f'{HUMAN_DIR}/h1.json'))
MODE = sys.argv[sys.argv.index('--raters') + 1] if '--raters' in sys.argv else ('human' if HAVE_HUMAN else 'ai')
if MODE not in ('ai', 'human'): sys.exit('--raters must be ai or human')
CR = ['C1', 'C2', 'C3', 'C4', 'C5']
def applicable(code):
    t = T[jobs[code]['task']]
    return ['C1'] + (['C2'] if t['products'] else []) + (['C3'] if t['avatar'] else []) + (['C4'] if t['expected_text'] else []) + ['C5'] + (['C6'] if t['need'] == 'sound' else [])
RATERS = dict(mode=MODE)
if MODE == 'human':
    if not HAVE_HUMAN: sys.exit(f'no human ratings found: put the exported files into {HUMAN_DIR}/ as h1_<name>.json and h2_<name>.json')
    (r1, n1, s1), (r2, n2, s2) = load_human('h1'), load_human('h2')
    done = [c for c in jobs if rec.get(c, {}).get('status') == 'completed']
    # the five images of batch 4 (17 December 2026) were generated after the rating kit was built: people are not asked to rate them,
    # so in human mode the stability figures only use the repeated choices that people rated
    done = [c for c in done if jobs[c].get('batch', 1) != 4 or c in r1]
    gaps = [c for c in done if c not in r1 or any(r1[c].get(k) not in (0, 1, 2) for k in applicable(c))]
    if gaps: sys.exit(f'the first human rater (h1) has not rated {len(gaps)} of {len(done)} results completely, for example {gaps[:8]}. Finish the rating and export again.')
    part = [c for c in r2 if any(r2[c].get(k) not in (0, 1, 2) for k in applicable(c))]
    for c in part: del r2[c]                      # incomplete items of the second rater are left out
    RATERS.update(first=dict(kind='human', n=len(r1), median_seconds=st.median(s1) if s1 else None, total_minutes=round(sum(s1) / 60)),
                  second=dict(kind='human', n=len(r2), median_seconds=st.median(s2) if s2 else None, total_minutes=round(sum(s2) / 60), dropped_incomplete=len(part)) if r2 else None)
else:
    r1, r2 = ai1, ai2
    RATERS.update(first=dict(kind='ai', n=len(r1)), second=dict(kind='ai', n=len(r2)))

def score(code, r):
    vals = {c: r.get(c) for c in CR if r.get(c) is not None}
    t = T[jobs[code]['task']]
    if t['need'] == 'sound':
        if r.get('C6') is not None: vals['C6'] = r['C6']          # a human rater listened to the clip
        else:
            a = audio.get(code, {})
            vals['C6'] = 2 if a.get('has_audio') and (a.get('mean_volume_db') or -99) > -50 else 0
    s = 100 * sum(vals.values()) / (2 * len(vals))
    return s, int(all(v > 0 for v in vals.values())), vals

pair = collections.defaultdict(list); missing = []
for code, j in jobs.items():
    r = rec.get(code)
    if not r: missing.append(code); continue
    if r['status'] == 'completed' and code in r1:
        s, u, v = score(code, r1[code])
        pair[(j['task'], j['model'])].append(dict(code=code, score=s, usable=u, vals=v, credits=r['credits'], seconds=r['seconds']))
    elif r['status'] != 'completed':
        t = T[j['task']]; v = {'C1': 0, 'C5': 0}
        if t['products']: v['C2'] = 0
        if t['avatar']: v['C3'] = 0
        if t['expected_text']: v['C4'] = 0
        if t['need'] == 'sound': v['C6'] = 0
        pair[(j['task'], j['model'])].append(dict(code=code, score=0.0, usable=0, vals=v, credits=0, seconds=r['seconds'], failed=True))
    else: missing.append(code)

def agg(k):
    L = pair[k]
    return dict(score=st.mean(x['score'] for x in L), usable=st.mean(x['usable'] for x in L), credits=st.mean(x['credits'] for x in L),
                seconds=st.mean(x['seconds'] for x in L), n=len(L), codes=[x['code'] for x in L], flawless=st.mean(1.0 if x['score'] == 100 else 0.0 for x in L),
                crit={c: st.mean(x['vals'][c] for x in L) for c in L[0]['vals']})
rows = []
for c in choices:
    t = T[c['id']]; row = dict(id=c['id'], batch=t.get('batch', 1), medium=t['medium'], need=t['need'], surface=t['surface'], flow_node=t['flow_node'])
    ok = True
    for X in 'ABC':
        if (c['id'], c[X]) in pair: row[X] = dict(model=c[X], **agg((c['id'], c[X])))
        else: ok = False
    if ok: rows.append(row)
    else: missing.append(c['id'])

def summ(rs, X):
    if not rs: return None
    return dict(n=len(rs), score=round(st.mean(r[X]['score'] for r in rs), 1), usable=round(100 * st.mean(r[X]['usable'] for r in rs), 1), flawless=round(100 * st.mean(r[X]['flawless'] for r in rs), 1),
                credits=round(st.mean(r[X]['credits'] for r in rs), 1), total_credits=round(sum(r[X]['credits'] for r in rs)),
                seconds=round(st.mean(r[X]['seconds'] for r in rs), 1))

def boot(D, seed, n=10000):
    rng = random.Random(seed)
    bs = sorted(st.mean(rng.choices(D, k=len(D))) for _ in range(n))
    return [round(bs[int(0.025 * n)], 1), round(bs[int(0.975 * n)], 1)]

def cmp(rs, X, Y, seed=1):
    D = [r[X]['score'] - r[Y]['score'] for r in rs]
    differ = [r for r in rs if r[X]['model'] != r[Y]['model']]
    w = sum(1 for r in differ if r[X]['score'] > r[Y]['score']); l = sum(1 for r in differ if r[X]['score'] < r[Y]['score']); n = w + l
    p = min(1.0, 2 * sum(math.comb(n, k) for k in range(0, min(w, l) + 1)) / 2 ** n) if n else None
    return dict(mean_diff=round(st.mean(D), 1), ci95=boot(D, seed), n_tasks=len(rs), n_differ=len(differ), wins=w, losses=l, ties=len(differ) - n,
                sign_p=round(p, 4) if p is not None else None,
                usable_diff=round(100 * st.mean(r[X]['usable'] - r[Y]['usable'] for r in rs), 1),
                cost_diff=round(st.mean(r[X]['credits'] - r[Y]['credits'] for r in rs), 1),
                cost_ratio=round(st.mean(r[X]['credits'] for r in rs) / st.mean(r[Y]['credits'] for r in rs), 3),
                time_diff=round(st.mean(r[X]['seconds'] - r[Y]['seconds'] for r in rs), 1))

SUB = {
    'all': rows,
    'images': [r for r in rows if r['medium'] == 'image'],
    'video': [r for r in rows if r['medium'] == 'video'],
    'images_b1': [r for r in rows if r['medium'] == 'image' and r['batch'] == 1],
    'images_b2': [r for r in rows if r['medium'] == 'image' and r['batch'] == 2],
    'batch1_all': [r for r in rows if r['batch'] == 1],
}
PAIRS = (('B', 'A'), ('C', 'B'), ('C', 'A'))
out = {'mode': MODE, 'raters': RATERS, 'n_rows': len(rows), 'missing': sorted(set(missing))}
out['summary'] = {k: {X: summ(rs, X) for X in 'ABC'} for k, rs in SUB.items()}
out['pairs'] = {k: {f'{X}-{Y}': cmp(rs, X, Y) for X, Y in PAIRS} for k, rs in SUB.items() if rs}
for key, grp in (('by_need', 'need'), ('by_surface', 'surface')):
    out[key] = {}
    for scope in ('all', 'images', 'images_b1', 'images_b2'):
        out[key][scope] = {g: {X: summ([r for r in SUB[scope] if r[grp] == g], X) for X in 'ABC'} for g in sorted({r[grp] for r in SUB[scope]})}
out['by_need_pairs_images'] = {g: {f'{X}-{Y}': cmp([r for r in SUB['images'] if r['need'] == g], X, Y) for X, Y in PAIRS} for g in sorted({r['need'] for r in SUB['images']})}

def h3(rs, X, Y, seed=3):
    pl = [r[X]['score'] - r[Y]['score'] for r in rs if r['need'] == 'plain']; sp = [r[X]['score'] - r[Y]['score'] for r in rs if r['need'] != 'plain']
    if not pl or not sp: return None
    rng = random.Random(seed)
    bs = sorted(st.mean(rng.choices(sp, k=len(sp))) - st.mean(rng.choices(pl, k=len(pl))) for _ in range(10000))
    return dict(n_plain=len(pl), n_special=len(sp), plain=round(st.mean(pl), 1), plain_ci=boot(pl, seed + 1), special=round(st.mean(sp), 1), special_ci=boot(sp, seed + 2),
                gap=round(st.mean(sp) - st.mean(pl), 1), gap_ci=[round(bs[250], 1), round(bs[9750], 1)])
out['h3'] = {k: {f'{X}-{Y}': h3(SUB[k], X, Y) for X, Y in PAIRS} for k in ('all', 'images', 'images_b1', 'images_b2')}

out['criteria'] = {k: {X: {c: (round(st.mean(r[X]['crit'][c] for r in SUB[k] if c in r[X]['crit']), 2) if any(c in r[X]['crit'] for r in SUB[k]) else None) for c in CR + ['C6']} for X in 'ABC'} for k in ('all', 'images')}

# the two rules of approach B, separately (image tasks)
rule = {}
for name, f in (('recreate_sunburst', lambda r: r['surface'] == 'recreate'), ('flow_generate_nano_banana', lambda r: r['flow_node'] == 'image.generate'),
                ('same_as_default', lambda r: r['A']['model'] == r['B']['model'])):
    rs = [r for r in SUB['images'] if f(r)]
    rule[name] = dict(n=len(rs), A=summ(rs, 'A'), B=summ(rs, 'B'), C=summ(rs, 'C'), B_minus_A=cmp(rs, 'B', 'A') if rs else None)
out['rules_of_B'] = rule

pm = collections.defaultdict(list)
for (task, model), L in pair.items():
    for x in L: pm[model].append(x)
out['per_model'] = {m: dict(n=len(L), failed=sum(1 for x in L if x.get('failed')), score=round(st.mean(x['score'] for x in L), 1), usable=round(100 * st.mean(x['usable'] for x in L)),
                            credits=round(st.mean(x['credits'] for x in L if not x.get('failed')), 1), seconds=round(st.mean(x['seconds'] for x in L if not x.get('failed')), 1),
                            tasks=len({k[0] for k in pair if k[1] == m})) for m, L in pm.items()}
# head-to-head on the same tasks: model X vs nano-banana-2 where both ran
h2h = {}
for m in sorted(pm):
    if m == 'nano-banana-2': continue
    common = [t for (t, mm) in pair if mm == m and (t, 'nano-banana-2') in pair]
    if common:
        D = [agg((t, m))['score'] - agg((t, 'nano-banana-2'))['score'] for t in common]
        h2h[m] = dict(n_tasks=len(common), score=round(st.mean(agg((t, m))['score'] for t in common), 1), nb2_score=round(st.mean(agg((t, 'nano-banana-2'))['score'] for t in common), 1),
                      mean_diff=round(st.mean(D), 1), ci95=boot(D, 7) if len(D) > 1 else None, wins=sum(x > 0 for x in D), losses=sum(x < 0 for x in D))
out['vs_nano_banana_2'] = h2h

rep = [(k, abs(L[0]['score'] - L[1]['score']), L[0]['usable'] != L[1]['usable']) for k, L in pair.items() if len(L) == 2]
out['repeat'] = dict(n_pairs=len(rep), mean_abs_diff=round(st.mean(x[1] for x in rep), 1), max=round(max(x[1] for x in rep), 1), identical=sum(1 for x in rep if x[1] == 0),
                     usable_flip=sum(1 for x in rep if x[2]), large=[(k[0], k[1], round(dv, 1)) for k, dv, _ in rep if dv >= 20])

def wkappa(a, b, k=3):
    n = len(a); O = [[0] * k for _ in range(k)]
    for x, y in zip(a, b): O[x][y] += 1
    ra = [sum(O[i]) for i in range(k)]; rb = [sum(O[i][j] for i in range(k)) for j in range(k)]
    w = lambda i, j: abs(i - j) / (k - 1)
    po = sum(w(i, j) * O[i][j] for i in range(k) for j in range(k)) / n; pe = sum(w(i, j) * ra[i] * rb[j] for i in range(k) for j in range(k)) / n ** 2
    return 1 - po / pe if pe else None
def inter(codes, r1=r1, r2=r2):
    a = []; b = []; sa = []; sb = []; ua = []; ub = []; per = {c: [[], []] for c in CR}
    for code in codes:
        if code in r1 and code in r2:
            for c in CR:
                if r1[code].get(c) is not None and r2[code].get(c) is not None:
                    a.append(r1[code][c]); b.append(r2[code][c]); per[c][0].append(r1[code][c]); per[c][1].append(r2[code][c])
            s1 = score(code, r1[code]); s2 = score(code, r2[code]); sa.append(s1[0]); sb.append(s2[0]); ua.append(s1[1]); ub.append(s2[1])
    if not a: return None
    return dict(n_results=len(sa), n_tasks=len({jobs[c]['task'] for c in codes if c in r1 and c in r2}), n_scores=len(a), exact_agreement=round(100 * sum(x == y for x, y in zip(a, b)) / len(a), 1),
                weighted_kappa=round(wkappa(a, b), 2), mean_abs_score_diff=round(st.mean(abs(x - y) for x, y in zip(sa, sb)), 1), r1_mean=round(st.mean(sa), 1), r2_mean=round(st.mean(sb), 1),
                usable_agreement=round(100 * sum(x == y for x, y in zip(ua, ub)) / len(ua), 1),
                per_criterion={c: dict(n=len(v[0]), exact=round(100 * sum(x == y for x, y in zip(*v)) / len(v[0]), 1), kappa=(lambda k: round(k, 2) if k is not None else None)(wkappa(*v))) for c, v in per.items() if v[0]})
out['interrater'] = {'all': inter(list(r2)), 'batch1': inter([c for c in r2 if jobs[c].get('batch', 1) == 1]), 'batch2': inter([c for c in r2 if jobs[c].get('batch', 1) == 2])}

# does the conclusion hold under the second rater? (tasks where every chosen model's result was rated by rater 2)
def rows_r2(r2=r2):
    rs = []
    for r in rows:
        ok = True; seen = False; row = dict(id=r['id'])
        for X in 'ABC':
            codes = [c for c in r[X]['codes'] if rec[c]['status'] == 'completed']
            if not codes: row[X] = dict(model=r[X]['model'], score=0.0, usable=0); continue          # failed job: 0 under every rater
            codes = [c for c in codes if c in r2]
            if not codes: ok = False; break
            seen = True
            row[X] = dict(model=r[X]['model'], score=st.mean(score(c, r2[c])[0] for c in codes), usable=st.mean(score(c, r2[c])[1] for c in codes))
        if ok and (seen or len(r2) >= len(r1)): rs.append((row, r))          # a task this rater saw nothing of is left out, unless the rater rated everything
    return rs
def check(R2):
    return dict(n_tasks=len(R2), r2={X: round(st.mean(a[X]['score'] for a, _ in R2), 1) for X in 'ABC'}, r1={X: round(st.mean(b[X]['score'] for _, b in R2), 1) for X in 'ABC'})
R2 = rows_r2()
if R2: out['second_rater_check'] = check(R2)

def spend(b):
    cs = [c for c in rec if c in jobs and jobs[c].get('batch', 1) == b]
    done = [c for c in cs if rec[c]['status'] == 'completed']
    return dict(jobs=len(cs), completed=len(done), credits=sum(rec[c].get('credits') or 0 for c in done),
                image_credits=sum(rec[c].get('credits') or 0 for c in done if jobs[c]['medium'] == 'image'), video_credits=sum(rec[c].get('credits') or 0 for c in done if jobs[c]['medium'] == 'video'),
                image_jobs=sum(1 for c in cs if jobs[c]['medium'] == 'image'), video_jobs=sum(1 for c in cs if jobs[c]['medium'] == 'video'),
                not_completed=[(c, rec[c]['status']) for c in cs if rec[c]['status'] != 'completed'])
out['spend'] = {'batch1': spend(1), 'batch2': spend(2), 'control': spend(3), 'stability': spend(4)}  # batch 4: the five repeated agent choices generated on 17 December 2026
def agree(cs): return dict(n=len(cs), A_eq_B=sum(c['A'] == c['B'] for c in cs), B_eq_C=sum(c['B'] == c['C'] for c in cs), A_eq_C=sum(c['A'] == c['C'] for c in cs))
out['choice_agreement'] = {'all': agree(choices), 'batch1': agree([c for c in choices if T[c['id']].get('batch', 1) == 1]), 'batch2': agree([c for c in choices if T[c['id']].get('batch', 1) == 2]),
                           'images': agree([c for c in choices if T[c['id']]['medium'] == 'image'])}
out['models_chosen'] = {X: dict(collections.Counter(c[X] for c in choices)) for X in 'ABC'}
out['agent_by_need'] = {f"b{b}": {n: dict(collections.Counter(c['C'] for c in choices if T[c['id']].get('batch', 1) == b and T[c['id']]['need'] == n and T[c['id']]['medium'] == 'image')) for n in ('plain', 'text', 'product', 'person')} for b in (1, 2)}
out['upper_bound'] = {k: round(st.mean(max(r[X]['score'] for X in 'ABC') for r in SUB[k]), 1) for k in ('all', 'images') if SUB[k]}
# best of every model that was tried on a task, the control included
out['upper_bound']['images_all_models'] = round(st.mean(max(agg(k)['score'] for k in pair if k[0] == r['id']) for r in SUB['images']), 1)
out['task_counts'] = {k: dict(collections.Counter((r['need']) for r in SUB[k])) for k in ('all', 'images', 'images_b1', 'images_b2')}
out['task_counts_surface'] = dict(collections.Counter(f"{r['need']}|{r['surface']}" for r in rows))
# ---- post-hoc control: "always GPT Image 2.5 Sunburst" as a second fixed default (image tasks)
SB = 'gpt-image-25-sunburst'
ctrl = []
for r in SUB['images']:
    if (r['id'], SB) in pair:
        rr = dict(r); rr['S'] = dict(model=SB, **agg((r['id'], SB))); ctrl.append(rr)
if len(ctrl) == len(SUB['images']):
    out['control_sunburst'] = dict(n=len(ctrl), summary={X: summ(ctrl, X) for X in 'ABCS'},
        pairs={f'{X}-{Y}': cmp(ctrl, X, Y, seed=11) for X, Y in (('S', 'A'), ('S', 'B'), ('C', 'S'))},
        by_need={g: {X: summ([r for r in ctrl if r['need'] == g], X) for X in 'ABCS'} for g in ('plain', 'text', 'product', 'person')},
        person_pair=cmp([r for r in ctrl if r['need'] == 'person'], 'C', 'S', seed=12),
        on_new_tasks=dict(n=sum(1 for r in ctrl if r['C']['model'] != SB and r['B']['model'] != SB),
            S=round(st.mean(r['S']['score'] for r in ctrl if r['C']['model'] != SB and r['B']['model'] != SB), 1),
            C=round(st.mean(r['C']['score'] for r in ctrl if r['C']['model'] != SB and r['B']['model'] != SB), 1),
            A=round(st.mean(r['A']['score'] for r in ctrl if r['C']['model'] != SB and r['B']['model'] != SB), 1)),
        criteria={c: round(st.mean(x[c] for r in ctrl for x in [r['S']['crit']] if x.get(c) is not None), 2) for c in ('C1', 'C2', 'C3', 'C4', 'C5')},
        rows={r['id']: r['S'] for r in ctrl},
        failed=[(r['id']) for r in ctrl if r['S']['score'] == 0 and r['S']['credits'] == 0],
        new_jobs=spend(3))
else:
    out['control_sunburst'] = dict(incomplete=len(ctrl))
# test-retest of rater 1 on the anchor results that were rated a second time with the control
rt = {}
for f in sorted(glob.glob('ratings_retest/*.json')):
    for x in json.load(open(f)): rt[x['code']] = x
if rt and MODE == 'ai':
    a = []; b = []; sa = []; sb = []
    for code, x in rt.items():
        if code in ai1_orig:
            for c in CR:
                if ai1_orig[code].get(c) is not None and x.get(c) is not None: a.append(ai1_orig[code][c]); b.append(x[c])
            sa.append(score(code, ai1_orig[code])[0]); sb.append(score(code, x)[0])
    out['retest'] = dict(n_results=len(sa), n_scores=len(a), exact_agreement=round(100 * sum(p == q for p, q in zip(a, b)) / len(a), 1), weighted_kappa=round(wkappa(a, b), 2),
                         mean_abs_score_diff=round(st.mean(abs(p - q) for p, q in zip(sa, sb)), 1), first_mean=round(st.mean(sa), 1), second_mean=round(st.mean(sb), 1))
# ---- with human raters: how does the AI rater compare with the first human rater?
if MODE == 'human':
    out['human_vs_ai'] = inter(list(r1), r1, ai1)
    RA = rows_r2(ai1)
    if RA: out['ai_rater_check'] = check(RA)          # r2 = scores under the AI rater, r1 = under the first human rater
    SBc = [(k, L) for k, L in pair.items() if k[1] == SB and T[k[0]]['medium'] == 'image']
    if SBc and all(x['code'] in ai1 for _, L in SBc for x in L):
        out['ai_rater_check']['control'] = dict(ai=round(st.mean(st.mean(score(x['code'], ai1[x['code']])[0] for x in L) for _, L in SBc), 1), human=round(st.mean(st.mean(x['score'] for x in L) for _, L in SBc), 1))
# =====================================================================================================================
# Extended analysis (14 December 2026): image tasks as the main analysis, the fixed control S next to A, B and C,
# attachments, intervals that respect the product clusters, a decision rule, sensitivity checks, stability of the agent.
IMG = out['control_sunburst'].get('rows') and ctrl or []
def cluster_key(tid):
    t = T[tid]; return t['products'][0] if t['products'] else (t['avatar'] or tid)
def ci_of(bs): n = len(bs); bs = sorted(bs); return [round(bs[int(0.025 * n)], 1), round(bs[int(0.975 * n)], 1)]
def boot_cluster(ids, D, seed, n=10000):
    g = collections.defaultdict(list)
    for i, v in zip(ids, D): g[cluster_key(i)].append(v)
    G = list(g.values()); rng = random.Random(seed); bs = []
    for _ in range(n):
        s = [v for grp in rng.choices(G, k=len(G)) for v in grp]; bs.append(sum(s) / len(s))
    return ci_of(bs), len(G)
def cmp2(rs, X, Y, seed):
    c = cmp(rs, X, Y, seed=seed); D = [r[X]['score'] - r[Y]['score'] for r in rs]
    c['ci95_cluster'], c['n_clusters'] = boot_cluster([r['id'] for r in rs], D, seed + 100)
    c['flawless_diff'] = round(100 * st.mean(r[X]['flawless'] - r[Y]['flawless'] for r in rs), 1)
    return c
ALLP = (('B', 'A'), ('C', 'A'), ('C', 'B'), ('S', 'A'), ('S', 'B'), ('C', 'S'))
if IMG:
    ext = {}
    ext['images'] = dict(n=len(IMG), summary={X: summ(IMG, X) for X in 'ABCS'}, pairs={f'{X}-{Y}': cmp2(IMG, X, Y, 21 + i) for i, (X, Y) in enumerate(ALLP)},
                         models={X: dict(collections.Counter(r[X]['model'] for r in IMG)) for X in 'ABCS'})
    VID = SUB['video']
    ext['video'] = dict(n=len(VID), summary={X: summ(VID, X) for X in 'ABC'},
                        rows={r['id']: {X: dict(model=r[X]['model'], score=round(r[X]['score'], 1), credits=round(r[X]['credits']), seconds=round(r[X]['seconds'])) for X in 'ABC'} for r in VID},
                        differ=dict(B=sum(r['B']['model'] != r['A']['model'] for r in VID), C=sum(r['C']['model'] != r['A']['model'] for r in VID)),
                        saving_C=round(sum(r['A']['credits'] - r['C']['credits'] for r in VID)), saving_C_images=round(sum(r['A']['credits'] - r['C']['credits'] for r in IMG)),
                        share_of_A_cost=round(100 * sum(r['A']['credits'] for r in VID) / sum(r['A']['credits'] for r in rows), 1))
    # with and without a product photo
    att = {}
    for name, f in (('product', lambda r: bool(T[r['id']]['products'])), ('no_product', lambda r: not T[r['id']]['products'])):
        rs = [r for r in IMG if f(r)]
        att[name] = dict(n=len(rs), summary={X: summ(rs, X) for X in 'ABCS'}, pairs={f'{X}-{Y}': cmp(rs, X, Y, seed=41) for X, Y in (('S', 'A'), ('C', 'S'), ('C', 'A'), ('B', 'A'))})
    ext['by_attachment'] = att
    grp = collections.defaultdict(list)
    for r in IMG: grp[T[r['id']]['products'][0] if T[r['id']]['products'] else 'none'].append(r)
    names = {k: v['name'].split(' (')[0] for k, v in d.get('products', {}).items()}
    ext['by_product'] = {k: dict(n=len(rs), name=names.get(k), **{X: round(st.mean(r[X]['score'] for r in rs), 1) for X in 'ABCS'}) for k, rs in sorted(grp.items())}
    # need groups with the control
    ext['by_need'] = {g: dict(n=len([r for r in IMG if r['need'] == g]), **{X: summ([r for r in IMG if r['need'] == g], X) for X in 'ABCS'}) for g in ('plain', 'text', 'product', 'person')}
    def gap(X, Y, seed):
        pl = [r[X]['score'] - r[Y]['score'] for r in IMG if r['need'] == 'plain']; sp = [r[X]['score'] - r[Y]['score'] for r in IMG if r['need'] != 'plain']
        rng = random.Random(seed); bs = [st.mean(rng.choices(sp, k=len(sp))) - st.mean(rng.choices(pl, k=len(pl))) for _ in range(10000)]
        return dict(n_plain=len(pl), n_special=len(sp), plain=round(st.mean(pl), 1), special=round(st.mean(sp), 1), gap=round(st.mean(sp) - st.mean(pl), 1), gap_ci=ci_of(bs))
    ext['need_gap'] = {f'{X}-{Y}': gap(X, Y, 51 + i) for i, (X, Y) in enumerate((('B', 'A'), ('C', 'A'), ('S', 'A'), ('C', 'S')))}
    ext['criteria'] = {X: {c: (round(st.mean(r[X]['crit'][c] for r in IMG if c in r[X]['crit']), 2)) for c in CR} for X in 'ABCS'}
    # which model ran on how many image tasks, and the best result among the models that were tried on a task
    img_ids = [r['id'] for r in IMG]
    cov = collections.Counter(m for (t, m) in pair if t in set(img_ids))
    ext['coverage'] = dict(sorted(cov.items(), key=lambda kv: -kv[1]))
    ext['models_per_task'] = dict(sorted(collections.Counter(sum(1 for (t, m) in pair if t == i) for i in img_ids).items()))
    ext['best_tried'] = round(st.mean(max(agg(k)['score'] for k in pair if k[0] == i) for i in img_ids), 1)
    ext['ceiling'] = {X: sum(1 for r in IMG if r[X]['score'] == 100) for X in 'ABCS'}
    ext['S_vs_A_tasks'] = dict(wins=sum(r['S']['score'] > r['A']['score'] for r in IMG), losses=sum(r['S']['score'] < r['A']['score'] for r in IMG), ties=sum(r['S']['score'] == r['A']['score'] for r in IMG))
    ext['C_vs_S_tasks'] = dict(same_model=sum(r['C']['model'] == SB for r in IMG), wins=sum(r['C']['score'] > r['S']['score'] for r in IMG if r['C']['model'] != SB),
                               losses=sum(r['C']['score'] < r['S']['score'] for r in IMG if r['C']['model'] != SB), ties=sum(r['C']['score'] == r['S']['score'] for r in IMG if r['C']['model'] != SB),
                               by_model={m: dict(n=len(rs), C=round(st.mean(r['C']['score'] for r in rs), 1), S=round(st.mean(r['S']['score'] for r in rs), 1),
                                                 credits_C=round(st.mean(r['C']['credits'] for r in rs), 1), credits_S=round(st.mean(r['S']['credits'] for r in rs), 1), seconds_C=round(st.mean(r['C']['seconds'] for r in rs), 1), seconds_S=round(st.mean(r['S']['seconds'] for r in rs), 1))
                                         for m in sorted({r['C']['model'] for r in IMG}) for rs in [[r for r in IMG if r['C']['model'] == m]]})
    # ---- decision rule (stated in Chapter 3 of the thesis). Fixed after the data were seen; the expose named no rule.
    MARGIN = 5.0; COST = 1.10
    P_ = ext['images']['pairs']; S_ = ext['images']['summary']
    better = lambda p: p['ci95'][0] > 0
    not_worse = lambda p: p['ci95'][0] > -MARGIN
    cost_ok = lambda X, Y: S_[X]['credits'] <= COST * S_[Y]['credits']
    g = ext['need_gap']
    ext['decision'] = dict(margin=MARGIN, cost_factor=COST,
        H1=dict(better=better(P_['B-A']), cost_ok=cost_ok('B', 'A'), confirmed=better(P_['B-A']) and cost_ok('B', 'A')),
        H2=dict(not_worse=not_worse(P_['C-B']), better=better(P_['C-B']), confirmed=not_worse(P_['C-B'])),
        H3=dict(gap_positive={k: g[k]['gap_ci'][0] > 0 for k in ('B-A', 'C-A')}, confirmed=g['B-A']['gap_ci'][0] > 0 and g['C-A']['gap_ci'][0] > 0),
        Q1_default_is_best_fixed=dict(S_better_than_A=better(P_['S-A']), S_cost_ok=cost_ok('S', 'A')),
        Q2_choice_beats_best_fixed=dict(C_better_than_S=better(P_['C-S']), C_not_worse_than_S=not_worse(P_['C-S']), S_better_than_C=P_['C-S']['ci95'][1] < 0, C_cost_ok=cost_ok('C', 'S')),
        general=dict(C_better_than_A=better(P_['C-A']), C_cost_ok_vs_A=cost_ok('C', 'A'), C_better_than_S=better(P_['C-S'])))
    # ---- sensitivity: do the comparisons depend on how the checklist is scored?
    def variant(R, drop=(), weakest=False, need=None):
        rs = []
        for r in IMG:
            row = dict(id=r['id'])
            for X in 'ABCS':
                L = []
                for code in r[X]['codes']:
                    if rec[code]['status'] != 'completed': L.append(0.0); continue
                    if code not in R: L = None; break
                    v = {c: p for c, p in score(code, R[code])[2].items() if c not in drop}
                    if need and not all(c in v for c in need): L = None; break
                    L.append(100 * min(v.values()) / 2 if weakest else 100 * sum(v.values()) / (2 * len(v)))
                if not L: row = None; break
                row[X] = dict(score=st.mean(L), model=r[X]['model'], usable=0, credits=0, seconds=0)
            if row: rs.append(row)
        if len(rs) < 5: return None
        return dict(n=len(rs), **{X: round(st.mean(r[X]['score'] for r in rs), 1) for X in 'ABCS'},
                    **{f'{X}-{Y}': dict(mean_diff=round(st.mean(r[X]['score'] - r[Y]['score'] for r in rs), 1), ci95=boot([r[X]['score'] - r[Y]['score'] for r in rs], 61)) for X, Y in (('S', 'A'), ('C', 'S'), ('C', 'A'), ('B', 'A'))})
    sens = {'without_C5': variant(r1, drop=('C5',)), 'without_C2': variant(r1, drop=('C2',)), 'weakest_criterion': variant(r1, weakest=True),
            'only_C1_C5': variant(r1, drop=('C2', 'C3', 'C4'))}
    if MODE == 'ai': sens['original_wording'] = variant(ai1_orig)
    if r2: sens['second_rater'] = variant(r2)
    ext['sensitivity'] = {k: v for k, v in sens.items() if v}
    # ---- what the revision of C5 changed (AI ratings)
    def dbl(R): return sum(1 for c, x in R.items() if c in jobs and jobs[c]['medium'] == 'image' and T[jobs[c]['task']]['products'] and x.get('C2') == 1 and x.get('C5') == 1)
    ext['checklist_revision'] = dict(applied=CHECKLIST == 'revised' and MODE == 'ai',
        first=dict(n=len(REV['r1']), raised=sum(b > a for a, b in REV['r1'].values()), same=sum(b == a for a, b in REV['r1'].values()), lowered=sum(b < a for a, b in REV['r1'].values())),
        second=dict(n=len(REV['r2']), raised=sum(b > a for a, b in REV['r2'].values()), same=sum(b == a for a, b in REV['r2'].values()), lowered=sum(b < a for a, b in REV['r2'].values())),
        product_image_results=sum(1 for c in ai1 if c in jobs and jobs[c]['medium'] == 'image' and T[jobs[c]['task']]['products']),
        C2_1_and_C5_1=dict(original=dbl(ai1_orig), revised=dbl(ai1)))
    # ---- stability of the agent: three more draws with the same instruction and descriptions (tasks reshuffled), one draw with anonymous model names
    if glob.glob('router_stability/draw2_out_*.json'):
        dr = {1: {c['id']: c['C'] for c in choices}}
        for k in (2, 3, 4): dr[k] = {x['id']: x['model'] for f in sorted(glob.glob(f'router_stability/draw{k}_out_*.json')) for x in json.load(open(f))}
        amap = {v: k for k, v in json.load(open('router_stability/anon_map.json')).items()}
        dr['anon'] = {x['id']: amap.get(x['model'], x['model']) for f in sorted(glob.glob('router_stability/anon_out_*.json')) for x in json.load(open(f))}
        vid_ids = [r['id'] for r in VID]
        def exp(k):
            known = [agg((i, dr[k][i]))['score'] for i in img_ids if (i, dr[k][i]) in pair]
            return dict(sunburst=sum(dr[k][i] == SB for i in img_ids), same_as_first=sum(dr[k][i] == dr[1][i] for i in img_ids), same_as_first_video=sum(dr[k][i] == dr[1][i] for i in vid_ids),
                        models=dict(collections.Counter(dr[k][i] for i in img_ids)), tasks_with_result=len(known), score_on_those=round(st.mean(known), 1) if known else None,
                        first_draw_on_those=round(st.mean(agg((i, dr[1][i]))['score'] for i in img_ids if (i, dr[k][i]) in pair), 1) if known else None)
        ext['stability'] = dict(draws={str(k): exp(k) for k in dr}, all_four_same=sum(len({dr[k][i] for k in (1, 2, 3, 4)}) == 1 for i in img_ids), all_four_same_video=sum(len({dr[k][i] for k in (1, 2, 3, 4)}) == 1 for i in vid_ids),
                                unstable_by_need=dict(collections.Counter(T[i]['need'] for i in img_ids if len({dr[k][i] for k in (1, 2, 3, 4)}) > 1)),
                                unstable_models=sorted({m for i in img_ids if len({dr[k][i] for k in (1, 2, 3, 4)}) > 1 for k in (1, 2, 3, 4) for m in [dr[k][i]]}))
    # time of one call of the agent for a batch of 10 or 11 tasks, read from the task log of the 20 calls of 14 December 2026 (11.7 to 15.2 s)
    if 'stability' in ext: ext['stability']['call_seconds'] = [12, 15]
    ext['by_batch'] = {f'b{b}': {X: round(st.mean(r[X]['score'] for r in IMG if r['batch'] == b), 1) for X in 'ABCS'} for b in (1, 2)}
    out['ext'] = ext

OUT_DIR = os.environ.get('RESULTS_DIR', '.')          # tests write somewhere else
# one entry per generated result with the points of both raters: the raw data behind every table (Appendix F of the thesis)
per_result = []
for code, j in jobs.items():
    r = rec.get(code)
    if not r: continue
    e = dict(code=code, task=j['task'], model=j['model'], run=j.get('run', 1), status=r['status'], applicable=applicable(code))
    if r['status'] == 'completed':
        if code in r1: sc_, us_, v_ = score(code, r1[code]); e.update(first=v_, score=sc_, usable=us_)
        if code in r2: e['second'] = score(code, r2[code])[2]
    per_result.append(e)
json.dump(dict(summary=out, rows=rows, results=per_result), open(f'{OUT_DIR}/results_{MODE}.json', 'w'), indent=1)
if MODE == ('human' if HAVE_HUMAN else 'ai'): shutil.copy(f'{OUT_DIR}/results_{MODE}.json', f'{OUT_DIR}/results.json')

if __name__ == '__main__':
    P = lambda *a: print(*a)
    P('raters', json.dumps(RATERS)); P('rows', len(rows), 'missing', out['missing'])
    for k in SUB:
        P(f"\n== {k} (n={len(SUB[k])})")
        for X in 'ABC': P(' ', X, out['summary'][k][X])
        for pr, v in out['pairs'].get(k, {}).items(): P(' ', pr, v)
    P('\nby_need images', json.dumps(out['by_need']['images']))
    P('by_need all', json.dumps(out['by_need']['all']))
    P('by_need b1', json.dumps({g: {X: v[X]['score'] for X in 'ABC'} for g, v in out['by_need']['images_b1'].items()}))
    P('by_need b2', json.dumps({g: {X: v[X]['score'] for X in 'ABC'} for g, v in out['by_need']['images_b2'].items()}))
    P('by_need_pairs_images', json.dumps(out['by_need_pairs_images']))
    P('\nh3', json.dumps(out['h3'], indent=0))
    P('\ncriteria', json.dumps(out['criteria']))
    P('rules_of_B', json.dumps(out['rules_of_B']))
    P('\nper_model', json.dumps(out['per_model'], indent=0))
    P('vs_nb2', json.dumps(out['vs_nano_banana_2'], indent=0))
    P('repeat', out['repeat'])
    P('interrater', json.dumps(out['interrater'], indent=0))
    P('second_rater_check', out.get('second_rater_check')); P('human_vs_ai', out.get('human_vs_ai')); P('ai_rater_check', out.get('ai_rater_check'))
    P('spend', json.dumps(out['spend']))
    P('choice_agreement', out['choice_agreement']); P('models_chosen', out['models_chosen']); P('agent_by_need', out['agent_by_need'])
    P('control', json.dumps(out.get('control_sunburst'))); P('retest', out.get('retest'))
    P('upper_bound', out['upper_bound']); P('surface counts', out['task_counts_surface'])
    P('\nEXT', json.dumps(out.get('ext'), indent=0))
    P()
    for r in rows: P(r['id'], r['need'][:5], *(f"{X}:{r[X]['model'][:14]}={r[X]['score']:.0f}/{r[X]['usable']:.1f}/{r[X]['credits']:.0f}cr/{r[X]['seconds']:.0f}s" for X in 'ABC'))
