import json, os, subprocess, random, glob, sys
MED=sys.argv[1]
d=json.load(open('tasks.json')); T={t['id']:t for t in d['tasks']}
jobs=json.load(open('jobs_all.json'))
os.makedirs('rate',exist_ok=True)
items=[]; audio={}
for j in jobs:
    rec='records/%s.json'%j['code']
    if not os.path.exists(rec) or j['medium']!=MED: continue
    r=json.load(open(rec))
    if r.get('status')!='completed' or not r.get('file'): continue
    src=r['file'] if os.path.exists(r['file']) else glob.glob('outputs/%s.*'%j['code'])[0]
    out='rate/%s.jpg'%j['code']
    if j['medium']=='image':
        if not os.path.exists(out): subprocess.run(['sips','-s','format','jpeg','-Z','1400',src,'--out',out],capture_output=True)
    else:
        if not os.path.exists(out):
            subprocess.run(['ffmpeg','-loglevel','error','-y','-i',src,'-vf','fps=6/5,scale=420:-1,tile=3x2','-frames:v','1',out])
        p=subprocess.run(['ffprobe','-v','error','-select_streams','a','-show_entries','stream=codec_name','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip()
        vol=None
        if p:
            e=subprocess.run(['ffmpeg','-i',src,'-af','volumedetect','-f','null','-'],capture_output=True,text=True).stderr
            for line in e.splitlines():
                if 'mean_volume' in line: vol=float(line.split('mean_volume:')[1].split('dB')[0])
        dur=subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',src],capture_output=True,text=True).stdout.strip()
        audio[j['code']]=dict(has_audio=bool(p),mean_volume_db=vol,duration=float(dur) if dur else None)
    t=T[j['task']]
    items.append(dict(code=j['code'],task=j['task'],medium=j['medium'],file=os.path.abspath(out),request=t['text'],expected_text=t['expected_text'],
        product_photos=[os.path.abspath('refs/%s.jpg'%p) for p in t['products']],avatar_photo=os.path.abspath('refs/%s.jpg'%t['avatar']) if t['avatar'] else None,
        reference_ad=os.path.abspath('refs/%s.jpg'%t['ref']) if t['ref'] else None,
        note='Video: the file is a contact sheet of six frames in time order (left to right, top to bottom). Do not score C6.' if j['medium']=='video' else None))
if MED=='video': json.dump(audio,open('audio.json','w'),indent=1)
# batches by task so that all outputs of a task are rated together
random.seed(11); tasks=sorted({i['task'] for i in items}); random.shuffle(tasks)
def write(prefix,tasklist,n):
    k=0
    for b in range(n):
        part=tasklist[b::n]; its=[i for i in items if i['task'] in part]; random.shuffle(its)
        its.sort(key=lambda i:part.index(i['task']))  # grouped by task, random order within
        k+=1; json.dump([{x:i[x] for x in i if x!='task'} for i in its],open(f'{prefix}_{k}.json','w'),indent=1,ensure_ascii=False)
        print(prefix,k,len(its))
write(f'rate_{MED}_r1',tasks,4 if MED=='image' else 1)
random.seed(23); sample=random.sample(tasks,12 if MED=='image' else 3)
write(f'rate_{MED}_r2',sample,2 if MED=='image' else 1)
json.dump(sample,open(f'r2_sample_{MED}.json','w'))
print('items',len(items),'audio',audio)
