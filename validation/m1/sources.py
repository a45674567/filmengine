"""Verify pinned M1 sources in the local cache. Network access requires --fetch."""
import argparse
import hashlib
import json
from pathlib import Path
import urllib.request

ROOT = Path(__file__).resolve().parent
MANIFEST = json.loads((ROOT / 'manifest.json').read_text())


def verified(name, fetch=False):
    entry = MANIFEST[name]
    path = ROOT / 'cache' / name
    if path.exists():
        data = path.read_bytes()
    elif fetch:
        with urllib.request.urlopen(entry['url'], timeout=90) as response:
            data = response.read(entry['bytes'] + 1)
    else:
        raise FileNotFoundError(f'Missing {name}. Run sources.py --fetch')
    if len(data) != entry['bytes'] or hashlib.sha256(data).hexdigest() != entry['sha256']:
        raise ValueError(f'Unexpected content for {name}. Check the source and cache')
    if not path.exists():
        path.parent.mkdir(exist_ok=True)
        path.write_bytes(data)
    return path


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='download missing files')
    args = parser.parse_args()
    for name in MANIFEST:
        print(verified(name, args.fetch).name, 'OK')
