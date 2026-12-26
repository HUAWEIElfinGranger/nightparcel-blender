"""Place this file beside index.json and all parts. Run: python join.py [new-output-folder]"""
import json,sys,hashlib,os
from pathlib import Path
base=Path(__file__).resolve().parent
idx=json.loads((base/'index.json').read_text(encoding='utf8'))
dest=Path(sys.argv[1]).resolve() if len(sys.argv)>1 else base
dest.mkdir(parents=True,exist_ok=True)
name='NightParcel-1.1.zip'
if idx['file']!=name:raise ValueError('Unexpected archive')
final=dest/name
if final.exists():raise FileExistsError(final)
temp=dest/(name+'.partial')
count=0;full=hashlib.sha256()
with temp.open('xb')as out:
 for n,entry in enumerate(idx['parts'],1):
  if entry['name']!=name+'.%03d'%n:raise ValueError('Part order')
  p=base/entry['name'];data=p.read_bytes()
  if len(data)!=entry['bytes'] or hashlib.sha256(data).hexdigest()!=entry['sha256']:raise ValueError('Part mismatch '+p.name)
  full.update(data);out.write(data);count+=len(data)
if full.hexdigest()!=idx['sha256'] or count!=idx['bytes']:raise ValueError('Archive mismatch')
if final.exists():raise FileExistsError(final)
temp.rename(final)
print('JOIN_PASS',name,len(idx['parts']),count,full.hexdigest())
