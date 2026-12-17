# Post-hoc control (13 December 2026): GPT Image 2.5 Sunburst on every image task where no approach had chosen it,
# so that "always Sunburst" can be compared with the three approaches as a second fixed default.
import json, random
d=json.load(open('tasks.json'))
jobs=json.load(open('jobs_all.json')); used={int(j['code'][1:]) for j in jobs}
have={j['task'] for j in jobs if j['model']=='gpt-image-25-sunburst'}
random.seed(20261214)
codes=[c for c in random.sample(range(1000,9999),200) if c not in used]; new=[]
for t in d['tasks']:
    if t['medium']!='image' or t['id'] in have: continue
    code=f"G{codes[len(new)]}"
    args=dict(model_id='gpt-image-25-sunburst',aspect_ratio=t['aspect_ratio'],text=t['text'],idempotency_key=f"thesis-exp3-{code}")
    if t['products']: args['products']=[dict(product_id=d['products'][p]['product_id'],image_asset_ids=[d['products'][p]['hero_asset_id']]) for p in t['products']]
    if t['avatar']: args['avatar_ids']=[d['avatars'][t['avatar']]['avatar_id']]
    if t['ref']: args['references']=[dict(catalog_id=d['references'][t['ref']])]
    new.append(dict(code=code,task=t['id'],medium='image',model='gpt-image-25-sunburst',run=1,tool='generate_playground_image',args=args,batch=3))
random.shuffle(new)
json.dump(jobs+new,open('jobs_all.json','w'),indent=1,ensure_ascii=False)
for k in range(3):
    json.dump([{x:j[x] for x in ('code','tool','args')} for j in new[k::3]],open(f'jobs_s_img_{k+1}.json','w'),indent=1,ensure_ascii=False)
print(len(new),sorted(j['task'] for j in new))
