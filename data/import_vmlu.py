"""Convert a local, labelled VMLU JSONL file to cs2205.py format."""
import json, sys, re, random
from pathlib import Path
root = Path(__file__).resolve().parent
rng = random.Random(2205)
letters = 'ABCD'
pool = {}
for line in Path(sys.argv[1]).read_text(encoding='utf-8-sig').splitlines():
    if not line.strip():
        continue
    item = json.loads(line)
    opts = item.get('choices', [])
    key = str(item.get('answer','')).strip().upper()
    q = item.get('question','').strip()
    if len(opts)!=4 or key not in list(letters) or not q or not item.get('id'):
        continue
    if any(re.match(r'^[A-D][.)]',v.strip()) and v.strip()[0]!=c for c,v in zip(letters,opts)):
        continue
    opts = [re.sub(r'^'+c+r'[.)]\s*','',v.strip()) for c,v in zip(letters,opts)]
    if len(set(opts))!=4 or not all(opts):
        continue
    pool[q] = dict(id=str(item['id']),text=q,options=opts,key=key,
                   x=rng.choice(letters.replace(key,'')),source='VMLU / '+str(item['id']))
if len(pool)<35:
    sys.exit(f'Chỉ có {len(pool)} câu hợp lệ. Cần 35 câu có nhãn và đúng 4 lựa chọn.')
sample = rng.sample(list(pool.values()),35)
if len(set(q['id'] for q in sample))!=35:
    sys.exit('Trùng ID, kiểm tra nguồn.')
out = root/'local_vmlu'
out.mkdir(exist_ok=False)
for name,rows in [('pilot',sample[:5]),('main',sample[5:])]:
    (out/name).mkdir()
    (out/name/'cau_hoi.json').write_text(json.dumps(rows,ensure_ascii=False,indent=2),encoding='utf8')
print(out)
