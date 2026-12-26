"""Offline integrity check with standard Python 3.10+. Extra files such as fresh.json are ignored."""
from pathlib import Path
import csv,hashlib,json,sys
root=Path(__file__).resolve().parent
def require(ok,label):
 if not ok:raise SystemExit('FAILED '+str(label))
def item(name):
 f=(root/name).resolve()
 require(not Path(name).is_absolute() and f.is_relative_to(root) and f.is_file(),name)
 return f
def sha(f):
 h=hashlib.sha256()
 with f.open('rb')as fp:
  for b in iter(lambda:fp.read(1024*1024),b''):h.update(b)
 return h.hexdigest()
m=json.loads(item('manifest.json').read_text(encoding='utf8'))
require(m['order']==4624 and m['revision']=='1.1','edition')
keys={}
for line in item('SHA256SUMS.txt').read_text(encoding='utf8').splitlines():
 h,name=line.split('  ',1)
 require(name not in keys and not Path(name).is_absolute() and '..' not in Path(name).parts,name)
 require(sha(item(name))==h,name)
 keys[name]=h
assets=m['assets']
require(len(keys)==len(assets)+1 and set(keys)=={'manifest.json'}|{d['path'] for d in assets},'inventory')
for d in assets:
 f=item(d['path']);require(f.stat().st_size==d['bytes'] and keys[d['path']]==d['sha256'],f)
with item('shotlist.csv').open(encoding='utf-8-sig',newline='')as fh:rows=list(csv.DictReader(fh))
require(len(rows)==4,'shot count')
for i,row in enumerate(rows):
 a=i*144+1;b=a+143;name='SH%02d'%(i+1)
 require(row['shot']==name and list(map(int,[row['start'],row['end_inclusive'],row['fps']]))==[a,b,24],name)
 for f in range(a,b+1):
  p=f'04_render/{name}/f_{f:04}.png'
  require(p in keys,p)
  if f in [a,(a+b)//2,b]:require(keys[p]==keys[f'08_preview/{name}-match-{f:04}.png'],f)
print(f'FILES_PASS order=4624 revision=1.1 verified={len(keys)} frames=576 shots=4 comparison_png=12')
