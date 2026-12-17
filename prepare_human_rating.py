#!/usr/bin/env python3
"""Builds the blind rating kit for human raters in human_rating/.

The kit is a folder that works offline: open human_rating/index.html in a browser. It holds copies of
the generated results under their random codes, the reference photos, and items.js with what a rater
needs to see (request, required text, references, applicable criteria). It holds nothing that says
which model or approach made a result.

Run: python3 prepare_human_rating.py      (needs Pillow; the thesis venv has it)
"""
import json, glob, shutil, pathlib
from PIL import Image

ROOT = pathlib.Path(__file__).parent
KIT = ROOT / 'human_rating'; MEDIA = KIT / 'media'
d = json.loads((ROOT / 'tasks.json').read_text()); T = {t['id']: t for t in d['tasks']}
jobs = json.loads((ROOT / 'jobs_all.json').read_text())
rec = {}
for f in glob.glob(str(ROOT / 'records/*.json')):
    r = json.loads(pathlib.Path(f).read_text()); rec[r['code']] = r
sample_tasks = set()
for f in ('r2_sample_image.json', 'r2_sample_image_b2.json', 'r2_sample_video.json'):
    sample_tasks |= set(json.loads((ROOT / f).read_text()))

if MEDIA.exists(): shutil.rmtree(MEDIA)
(MEDIA / 'refs').mkdir(parents=True)
def jpeg(src, dst, side):
    im = Image.open(src).convert('RGB'); im.thumbnail((side, side), Image.LANCZOS); im.save(dst, quality=90)
for f in sorted((ROOT / 'refs').glob('*.jpg')): jpeg(f, MEDIA / 'refs' / f.name, 1400)

items = []
for j in sorted(jobs, key=lambda j: j['code']):
    code = j['code']; r = rec.get(code)
    if not r or r['status'] != 'completed': continue          # the one failed job has nothing to rate
    t = T[j['task']]
    src = next(iter(sorted((ROOT / 'outputs').glob(code + '.*'))), None)
    if src is None: raise SystemExit(f'no output file for {code}')
    if t['medium'] == 'video':
        name = code + '.mp4'; shutil.copy(src, MEDIA / name)
    else:
        name = code + '.jpg'; jpeg(src, MEDIA / name, 1800)
    crit = ['C1']
    if t['products']: crit.append('C2')
    if t['avatar']: crit.append('C3')
    if t['expected_text']: crit.append('C4')
    crit.append('C5')
    if t['need'] == 'sound': crit.append('C6')
    items.append(dict(code=code, medium=t['medium'], file='media/' + name, request=t['text'], format=t['aspect_ratio'],
                      expected_text=t['expected_text'], products=['media/refs/%s.jpg' % p for p in t['products']],
                      avatar='media/refs/%s.jpg' % t['avatar'] if t['avatar'] else None,
                      reference='media/refs/%s.jpg' % t['ref'] if t['ref'] else None,
                      criteria=crit, sample=t['id'] in sample_tasks))
(KIT / 'items.js').write_text('window.ITEMS = ' + json.dumps(items, ensure_ascii=False, indent=0) + ';\n')
size = sum(f.stat().st_size for f in KIT.rglob('*') if f.is_file()) / 1e6
print(f'{len(items)} results ({sum(i["medium"] == "video" for i in items)} videos), {sum(i["sample"] for i in items)} in the sample set, kit size {size:.0f} MB')
