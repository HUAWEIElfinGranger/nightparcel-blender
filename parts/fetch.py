"""Download the public v1.1 volumes, check each SHA-256 and reassemble without GitHub login."""
import concurrent.futures as futures
import hashlib
import json
from pathlib import Path
import subprocess
import sys
import time
import urllib.request

ROOT = Path(__file__).resolve().parent
URL = 'https://github.com/HUAWEIElfinGranger/nightparcel-blender/releases/download/v1.1/'
SHA = '1fc341325ce48c494a6019c7c5cb05595fbeaf8fd7d759de7090ed73504a9c4c'
FILE = 'NightParcel-1.1.zip'

def matches(path, item):
    if not path.is_file() or path.stat().st_size != item['bytes']:
        return False
    h = hashlib.sha256()
    with path.open('rb') as src:
        for block in iter(lambda: src.read(1024 * 1024), b''):
            h.update(block)
    return h.hexdigest() == item['sha256']

def fetch(item):
    name = item['name']
    part = ROOT / name
    if part.exists():
        if matches(part, item):
            print('VERIFIED', name, flush=True)
            return
        raise ValueError('Move the incorrect file out of this directory first: ' + name)
    tmp = ROOT / (name + '.partial')
    if tmp.is_symlink():
        raise ValueError('Unexpected symlink: ' + tmp.name)
    for attempt in range(5):
        try:
            with urllib.request.urlopen(URL + name, timeout=120) as response, tmp.open('wb') as stream:
                if response.status != 200:
                    raise OSError('HTTP ' + str(response.status))
                size = 0
                while True:
                    block = response.read(1024 * 1024)
                    if not block:
                        break
                    size += len(block)
                    if size > item['bytes']:
                        raise ValueError('Too many bytes: ' + name)
                    stream.write(block)
            if not matches(tmp, item):
                raise OSError('Incomplete or mismatched volume')
            tmp.rename(part)
            print('DOWNLOADED', name, size, item['sha256'], flush=True)
            return
        except (OSError, EOFError) as err:
            if attempt == 4:
                raise
            print('RETRY', name, type(err).__name__, flush=True)
            time.sleep(3 * (attempt + 1))

if __name__ == '__main__':
    index = json.loads((ROOT / 'index.json').read_text(encoding='utf-8'))
    if (index['file'], index['sha256'], len(index['parts'])) != (FILE, SHA, 33):
        raise ValueError('Unexpected archive')
    if any(item['name'] != FILE + '.%03d' % i for i, item in enumerate(index['parts'], 1)):
        raise ValueError('Unexpected filename')
    if (ROOT / FILE).exists():
        if matches(ROOT / FILE, index):
            print('ARCHIVE_VERIFIED', FILE, SHA)
            sys.exit(0)
        raise FileExistsError(FILE)
    with futures.ThreadPoolExecutor(max_workers=4) as pool:
        list(pool.map(fetch, index['parts']))
    subprocess.run([sys.executable, str(ROOT / 'join.py')], check=True)
