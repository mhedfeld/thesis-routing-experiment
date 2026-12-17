# Blind rating material for batch 2 (24 new image tasks). Same procedure as prepare_rating.py.
import json, os, subprocess, random, glob
d=json.load(open('tasks.json')); T={t['id']:t for t in d['tasks']}
jobs=[j for j in json.load(open('jobs_all.json')) if j.get('batch')==2]
os.makedirs('rate',exist_ok=True)
items=[]; skipped=[]
for j in jobs:
    rec='records/%s.json'%j['code']
    if not os.path.exists(rec): skipped.append((j['code'],'no record')); continue
    r=json.load(open(rec))
    if r.get('status')!='completed': skipped.append((j['code'],r.get('status'))); continue
    g=glob.glob('outputs/%s.*'%j['code'])
    if not g: skipped.append((j['code'],'no file')); continue
    out='rate/%s.jpg'%j['code']
    if not os.path.exists(out): subprocess.run(['sips','-s','format','jpeg','-Z','1400',g[0],'--out',out],capture_output=True)
    t=T[j['task']]
    items.append(dict(code=j['code'],task=j['task'],medium='image',file=os.path.abspath(out),request=t['text'],expected_text=t['expected_text'],
        product_photos=[os.path.abspath('refs/%s.jpg'%p) for p in t['products']],avatar_photo=os.path.abspath('refs/%s.jpg'%t['avatar']) if t['avatar'] else None,
        reference_ad=os.path.abspath('refs/%s.jpg'%t['ref']) if t['ref'] else None,note=None))
random.seed(31); tasks=sorted({i['task'] for i in items}); random.shuffle(tasks)
def write(prefix,tasklist,n):
    k=0
    for b in range(n):
        part=tasklist[b::n]; its=[i for i in items if i['task'] in part]; random.shuffle(its)
        its.sort(key=lambda i:part.index(i['task']))
        k+=1; json.dump([{x:i[x] for x in i if x!='task'} for i in its],open(f'{prefix}_{k}.json','w'),indent=1,ensure_ascii=False)
        print(prefix,k,len(its))
write('rate_b2_image_r1',tasks,4)
random.seed(37); sample=random.sample(tasks,12)
write('rate_b2_image_r2',sample,2)
json.dump(sample,open('r2_sample_image_b2.json','w'))
print('items',len(items),'skipped',skipped)
