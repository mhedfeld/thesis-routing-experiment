# Blind rating material for the post-hoc Sunburst control: the 22 new results, each paired with the
# already-rated Nano Banana 2 result of the same task (re-rated here to measure test-retest agreement of rater 1).
import json, os, subprocess, random, glob
d=json.load(open('tasks.json')); T={t['id']:t for t in d['tasks']}
jobs=json.load(open('jobs_all.json'))
new=[j for j in jobs if j.get('batch')==3]
anchor={}
for j in jobs:
    if j.get('batch')!=3 and j['model']=='nano-banana-2' and j['run']==1: anchor[j['task']]=j
items=[]; skipped=[]
def item(j,role):
    r=json.load(open('records/%s.json'%j['code']))
    if r.get('status')!='completed': skipped.append((j['code'],j['task'],r.get('status'),str(r.get('error'))[:160])); return
    g=glob.glob('outputs/%s.*'%j['code']); out='rate/%s.jpg'%j['code']
    if not os.path.exists(out): subprocess.run(['sips','-s','format','jpeg','-Z','1400',g[0],'--out',out],capture_output=True)
    t=T[j['task']]
    items.append(dict(code=j['code'],task=j['task'],role=role,medium='image',file=os.path.abspath(out),request=t['text'],expected_text=t['expected_text'],
        product_photos=[os.path.abspath('refs/%s.jpg'%p) for p in t['products']],avatar_photo=os.path.abspath('refs/%s.jpg'%t['avatar']) if t['avatar'] else None,
        reference_ad=os.path.abspath('refs/%s.jpg'%t['ref']) if t['ref'] else None,note=None))
for j in new:
    item(j,'new'); item(anchor[j['task']],'anchor')
random.seed(41); tasks=sorted({i['task'] for i in items}); random.shuffle(tasks)
for b in range(3):
    part=tasks[b::3]; its=[i for i in items if i['task'] in part]; random.shuffle(its); its.sort(key=lambda i:part.index(i['task']))
    json.dump([{x:i[x] for x in i if x not in ('task','role')} for i in its],open(f'rate_s_image_r1_{b+1}.json','w'),indent=1,ensure_ascii=False); print('batch',b+1,len(its))
json.dump({i['code']:i['role'] for i in items},open('rate_s_roles.json','w'))
print('items',len(items),'skipped',skipped)
