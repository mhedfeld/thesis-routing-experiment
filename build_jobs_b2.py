# Batch 2 (13 December 2026): same rules as build_jobs.py, applied to the 24 new image tasks only.
# Appends to choices.json and jobs_all.json; batch-1 jobs and codes are left untouched.
import json, random
d=json.load(open('tasks.json'))
A=lambda t: 'nano-banana-2' if t['medium']=='image' else 'seedance'
def B(t):
    if t['medium']=='video': return 'seedance'
    if t['surface']=='recreate': return 'gpt-image-25-sunburst'
    if t['surface']=='flow' and t['flow_node']=='image.generate': return 'nano-banana'
    return 'nano-banana-2'
C={}
for f in ('router_out_4.json','router_out_5.json'):
    for r in json.load(open(f)): C[r['id']]=r
REPEAT={'I25','I33','I35','I38','I40','I44'}
old_jobs=json.load(open('jobs_all_batch1_backup.json')); used={int(j['code'][1:]) for j in old_jobs}
old_choices=json.load(open('choices_batch1_backup.json'))
random.seed(20261213)
codes=[c for c in random.sample(range(1000,9999),300) if c not in used]; ci=0
choices=[]; jobs=[]
for t in d['tasks']:
    if t.get('batch')!=2: continue
    ch=dict(id=t['id'],A=A(t),B=B(t),C=C[t['id']]['model'],C_reason=C[t['id']]['reason'])
    choices.append(ch)
    for model in dict.fromkeys([ch['A'],ch['B'],ch['C']]):
        for run in ([1,2] if t['id'] in REPEAT else [1]):
            code=f"G{codes[ci]}"; ci+=1
            args=dict(model_id=model,aspect_ratio=t['aspect_ratio'],text=t['text'],idempotency_key=f"thesis-exp2-{code}")
            if t['products']: args['products']=[dict(product_id=d['products'][p]['product_id'],image_asset_ids=[d['products'][p]['hero_asset_id']]) for p in t['products']]
            if t['avatar']: args['avatar_ids']=[d['avatars'][t['avatar']]['avatar_id']]
            if t['ref']: args['references']=[dict(catalog_id=d['references'][t['ref']])]
            jobs.append(dict(code=code,task=t['id'],medium=t['medium'],model=model,run=run,tool='generate_playground_'+t['medium'],args=args,batch=2))
random.shuffle(jobs)
json.dump(old_choices+choices,open('choices.json','w'),indent=1,ensure_ascii=False)
json.dump(old_jobs+jobs,open('jobs_all.json','w'),indent=1,ensure_ascii=False)
n=0
for i in range(0,len(jobs),9):
    n+=1; json.dump([{k:j[k] for k in ('code','tool','args')} for j in jobs[i:i+9]],open(f'jobs_b2_img_{n}.json','w'),indent=1,ensure_ascii=False)
from collections import Counter
print('batch-2 image jobs',len(jobs),'batches',n)
print('C picks',Counter(c['C'] for c in choices)); print('B picks',Counter(c['B'] for c in choices))
print('A==B',sum(c['A']==c['B'] for c in choices),'B==C',sum(c['B']==c['C'] for c in choices),'A==C',sum(c['A']==c['C'] for c in choices))
