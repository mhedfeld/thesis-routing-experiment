import json, random, glob
d=json.load(open('tasks.json'))
A=lambda t: 'nano-banana-2' if t['medium']=='image' else 'seedance'
def B(t):
    if t['medium']=='video': return 'seedance'
    if t['surface']=='recreate': return 'gpt-image-25-sunburst'
    if t['surface']=='flow' and t['flow_node']=='image.generate': return 'nano-banana'
    return 'nano-banana-2'
C={}
for f in sorted(glob.glob('router_out_*.json')):
    for r in json.load(open(f)): C[r['id']]=r
REPEAT={'I01','I07','I10','I14','I16','I20'}
random.seed(20261206)
choices=[]; jobs=[]; seen={}
codes=random.sample(range(1000,9999),200); ci=0
for t in d['tasks']:
    ch=dict(id=t['id'],A=A(t),B=B(t),C=C[t['id']]['model'],C_reason=C[t['id']]['reason'])
    choices.append(ch)
    for model in dict.fromkeys([ch['A'],ch['B'],ch['C']]):
        for run in ([1,2] if t['id'] in REPEAT else [1]):
            code=f"G{codes[ci]}"; ci+=1
            args=dict(model_id=model,aspect_ratio=t['aspect_ratio'],text=t['text'],idempotency_key=f"thesis-exp1-{code}")
            if t['products']: args['products']=[dict(product_id=d['products'][p]['product_id'],image_asset_ids=[d['products'][p]['hero_asset_id']]) for p in t['products']]
            if t['avatar']: args['avatar_ids']=[d['avatars'][t['avatar']]['avatar_id']]
            if t['ref']: args['references']=[dict(catalog_id=d['references'][t['ref']])]
            if t['medium']=='video': args.update(duration_seconds=5,resolution='720p')
            jobs.append(dict(code=code,task=t['id'],medium=t['medium'],model=model,run=run,tool='generate_playground_'+t['medium'],args=args))
json.dump(choices,open('choices.json','w'),indent=1)
random.shuffle(jobs)
json.dump(jobs,open('jobs_all.json','w'),indent=1,ensure_ascii=False)
img=[j for j in jobs if j['medium']=='image']; vid=[j for j in jobs if j['medium']=='video']
n=0
for i in range(0,len(img),9):
    n+=1; json.dump([{k:j[k] for k in ('code','tool','args')} for j in img[i:i+9]],open(f'jobs_img_{n}.json','w'),indent=1,ensure_ascii=False)
m=0
for i in range(0,len(vid),4):
    m+=1; json.dump([{k:j[k] for k in ('code','tool','args')} for j in vid[i:i+4]],open(f'jobs_vid_{m}.json','w'),indent=1,ensure_ascii=False)
from collections import Counter
print('image jobs',len(img),'batches',n,'| video jobs',len(vid),'batches',m)
print('C picks',Counter(c['C'] for c in choices))
print('A==B',sum(c['A']==c['B'] for c in choices),'B==C',sum(c['B']==c['C'] for c in choices),'A==C',sum(c['A']==c['C'] for c in choices))
