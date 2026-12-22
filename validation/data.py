"""Use local files or explicitly download one group after reviewing rights."""
import sys, json, hashlib, subprocess
from pathlib import Path
manifest=json.loads(Path('manifest.json').read_text())
cache=Path('cache')
def read(name):
    row=manifest[name]
    root=Path('sources') if row['group']=='included' else cache
    b=(root/name).read_bytes()
    if hashlib.sha256(b).hexdigest()!=row['sha256']:
        raise ValueError('Changed input: '+name)
    return b
def get(name):
    return json.loads(read(name))
if __name__=='__main__':
    for name,row in manifest.items():
        if row['group']!='included':
            if row['group'] not in sys.argv[1:]:continue
            cache.mkdir(exist_ok=True)
            dest=cache/name
            if not dest.exists():
                body=subprocess.check_output(['curl','-fsSL','--retry','2',row['url']])
                if hashlib.sha256(body).hexdigest()!=row['sha256']:raise ValueError(name)
                dest.write_bytes(body)
        print(name,len(read(name)))
