import json, glob, random, math, collections, statistics as st
d=json.load(open('tasks.json')); T={t['id']:t for t in d['tasks']}
jobs={j['code']:j for j in json.load(open('jobs_all.json'))}
choices=json.load(open('choices.json'))
rec={}
for f in glob.glob('records/*.json'):
    r=json.load(open(f)); rec[r['code']]=r
audio=json.load(open('audio.json'))
def load(prefix):
    out={}
    for f in sorted(glob.glob(f'ratings/{prefix}_*.json')):
        for r in json.load(open(f)): out[r['code']]=r
    return out
r1=load('r1'); r2=load('r2')
CR=['C1','C2','C3','C4','C5']
def score(code,r):
    vals={c:r.get(c) for c in CR if r.get(c) is not None}
    t=T[jobs[code]['task']]
    if t['need']=='sound':
        a=audio.get(code,{})
        vals['C6']=2 if a.get('has_audio') and (a.get('mean_volume_db') or -99)>-50 else 0
    s=100*sum(vals.values())/(2*len(vals))
    return s, int(all(v>0 for v in vals.values())), vals
pair=collections.defaultdict(list)
for code,j in jobs.items():
    if code in r1 and rec.get(code,{}).get('status')=='completed':
        s,u,v=score(code,r1[code])
        pair[(j['task'],j['model'])].append(dict(code=code,score=s,usable=u,vals=v,credits=rec[code]['credits'],seconds=rec[code]['seconds']))
for code,j in jobs.items():
    r=rec.get(code)
    if r and r['status']!='completed':
        t=T[j['task']]; v={'C1':0,'C5':0}
        if t['products']: v['C2']=0
        if t['avatar']: v['C3']=0
        if t['expected_text']: v['C4']=0
        if t['need']=='sound': v['C6']=0
        pair[(j['task'],j['model'])].append(dict(code=code,score=0.0,usable=0,vals=v,credits=0,seconds=r['seconds'],failed=True))
def agg(k):
    L=pair[k]; return dict(score=st.mean(x['score'] for x in L),usable=st.mean(x['usable'] for x in L),credits=st.mean(x['credits'] for x in L),seconds=st.mean(x['seconds'] for x in L),n=len(L),
        crit={c:st.mean(x['vals'][c] for x in L) for c in L[0]['vals']})
rows=[]
for c in choices:
    t=T[c['id']]; row=dict(id=c['id'],medium=t['medium'],need=t['need'],surface=t['surface'])
    for X in 'ABC':
        row[X]=dict(model=c[X],**agg((c['id'],c[X]))) if (c['id'],c[X]) in pair else dict(model=c[X],missing=True)
    rows.append(row)
def summ(rs,X):
    rs=[r for r in rs if not r[X].get('missing')]
    if not rs: return None
    return dict(n=len(rs),score=round(st.mean(r[X]['score'] for r in rs),1),usable=round(100*st.mean(r[X]['usable'] for r in rs),1),credits=round(st.mean(r[X]['credits'] for r in rs),1),total_credits=round(sum(r[X]['credits'] for r in rs)),seconds=round(st.mean(r[X]['seconds'] for r in rs),1))
out={'overall':{},'by_medium':{},'by_need':{},'by_surface':{}}
for X in 'ABC':
    out['overall'][X]=summ(rows,X)
    for key,grp in (('by_medium','medium'),('by_need','need'),('by_surface','surface')):
        for g in sorted({r[grp] for r in rows}):
            out[key].setdefault(g,{})[X]=summ([r for r in rows if r[grp]==g],X)
random.seed(1)
def cmp(rs,X,Y,field='score'):
    D=[r[X][field]-r[Y][field] for r in rs]
    differ=[r for r in rs if r[X]['model']!=r[Y]['model']]
    w=sum(1 for r in differ if r[X]['score']>r[Y]['score']); l=sum(1 for r in differ if r[X]['score']<r[Y]['score']); n=w+l
    p=min(1.0,2*sum(math.comb(n,k) for k in range(0,min(w,l)+1))/2**n) if n else None
    bs=sorted(st.mean(random.choices(D,k=len(D))) for _ in range(10000))
    return dict(mean_diff=round(st.mean(D),1),ci95=[round(bs[250],1),round(bs[9750],1)],n_tasks=len(rs),n_differ=len(differ),wins=w,losses=l,ties=len(differ)-n,sign_p=round(p,4) if p is not None else None,
                cost_diff=round(st.mean(r[X]['credits']-r[Y]['credits'] for r in rs),1))
out['pairs']={f'{X}-{Y}':cmp(rows,X,Y) for X,Y in (('B','A'),('C','B'),('C','A'))}
out['pairs_images']={f'{X}-{Y}':cmp([r for r in rows if r['medium']=='image'],X,Y) for X,Y in (('B','A'),('C','B'),('C','A'))}
plain=[r for r in rows if r['need']=='plain']; special=[r for r in rows if r['need']!='plain']
out['h3']={k:{f'{X}-{Y}':cmp(rs,X,Y) for X,Y in (('B','A'),('C','B'),('C','A'))} for k,rs in (('plain',plain),('special',special))}
out['criteria']={X:{c:round(st.mean(r[X]['crit'][c] for r in rows if c in r[X]['crit']),2) for c in CR+['C6']} for X in 'ABC'}
pm=collections.defaultdict(list)
for code,j in jobs.items():
    if code in r1 and code in rec: s,u,_=score(code,r1[code]); pm[j['model']].append((s,u,rec[code]['credits'],rec[code]['seconds']))
out['per_model']={m:dict(n=len(L),score=round(st.mean(x[0] for x in L),1),usable=round(100*st.mean(x[1] for x in L)),credits=round(st.mean(x[2] for x in L),1),seconds=round(st.mean(x[3] for x in L),1)) for m,L in pm.items()}
rep=[abs(L[0]['score']-L[1]['score']) for L in pair.values() if len(L)==2]
out['repeat']=dict(n_pairs=len(rep),mean_abs_diff=round(st.mean(rep),1) if rep else None,max=round(max(rep),1) if rep else None,identical=sum(1 for x in rep if x==0),usable_flip=sum(1 for L in pair.values() if len(L)==2 and L[0]['usable']!=L[1]['usable']))
# inter-rater
a=[];b=[]; sa=[]; sb=[]
for code in r2:
    if code in r1:
        for c in CR:
            if r1[code].get(c) is not None and r2[code].get(c) is not None: a.append(r1[code][c]); b.append(r2[code][c])
        sa.append(score(code,r1[code])[0]); sb.append(score(code,r2[code])[0])
def wkappa(a,b,k=3):
    n=len(a); O=[[0]*k for _ in range(k)]
    for x,y in zip(a,b): O[x][y]+=1
    ra=[sum(O[i]) for i in range(k)]; rb=[sum(O[i][j] for i in range(k)) for j in range(k)]
    w=lambda i,j: abs(i-j)/(k-1)
    po=sum(w(i,j)*O[i][j] for i in range(k) for j in range(k))/n; pe=sum(w(i,j)*ra[i]*rb[j] for i in range(k) for j in range(k))/n**2
    return 1-po/pe if pe else None
if a:
    mx=st.mean(sa); my=st.mean(sb)
    cov=sum((x-mx)*(y-my) for x,y in zip(sa,sb)); vx=sum((x-mx)**2 for x in sa); vy=sum((y-my)**2 for y in sb)
    out['interrater']=dict(n_results=len(sa),n_scores=len(a),exact_agreement=round(100*sum(x==y for x,y in zip(a,b))/len(a),1),weighted_kappa=round(wkappa(a,b),2),score_pearson=round(cov/math.sqrt(vx*vy),2) if vx and vy else None,mean_abs_score_diff=round(st.mean(abs(x-y) for x,y in zip(sa,sb)),1),r1_mean=round(mx,1),r2_mean=round(my,1))
out['spend']=dict(jobs=len(rec),completed=sum(1 for r in rec.values() if r['status']=='completed'),credits=sum(r.get('credits') or 0 for r in rec.values() if r['status']=='completed'),image_credits=sum(r.get('credits') or 0 for c,r in rec.items() if jobs[c]['medium']=='image' and r['status']=='completed'),video_credits=sum(r.get('credits') or 0 for c,r in rec.items() if jobs[c]['medium']=='video' and r['status']=='completed'))
out['choice_agreement']=dict(A_eq_B=sum(c['A']==c['B'] for c in choices),B_eq_C=sum(c['B']==c['C'] for c in choices),A_eq_C=sum(c['A']==c['C'] for c in choices))
json.dump(dict(summary=out,rows=rows),open('results.json','w'),indent=1)
print(json.dumps(out,indent=0))
print()
for r in rows: print(r['id'],r['need'][:5],*(f"{X}:{r[X]['model'][:14]}={r[X].get('score',-1):.0f}/{r[X].get('usable',-1):.1f}/{r[X].get('credits',-1):.0f}cr/{r[X].get('seconds',-1):.0f}s" for X in 'ABC'))

# gap between the C-minus-A difference on special-need tasks and on plain tasks (Section 6.3)
random.seed(3)
pl=[r['C']['score']-r['A']['score'] for r in rows if r['need']=='plain']; sp=[r['C']['score']-r['A']['score'] for r in rows if r['need']!='plain']
bs=sorted(st.mean(random.choices(sp,k=len(sp)))-st.mean(random.choices(pl,k=len(pl))) for _ in range(10000))
print('gap special-plain (C-A):',round(st.mean(sp)-st.mean(pl),1),[round(bs[250],1),round(bs[9750],1)])
print('upper bound (best tried model per task):',round(st.mean(max(r[X]['score'] for X in 'ABC') for r in rows),1))
