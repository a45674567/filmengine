"""Verified, opt-in video inputs and native code extraction for M1."""
import argparse
import csv
import hashlib
import json
from pathlib import Path
import subprocess
import tempfile
import urllib.request

import numpy as np

ROOT = Path(__file__).resolve().parent
CLIPS = json.loads((ROOT/'motion.json').read_text())


def check(path, entry):
    if path.stat().st_size != entry['bytes']:
        raise ValueError(f'Wrong length for {path}')
    with path.open('rb') as stream:
        if hashlib.file_digest(stream, 'sha256').hexdigest() != entry['sha256']:
            raise ValueError(f'Wrong digest for {path}')


def clip(key, fetch=False):
    entry = CLIPS[key]
    dest = ROOT / 'cache' / entry['name']
    if not dest.exists() and fetch:
        dest.parent.mkdir(exist_ok=True)
        with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
            path = Path(tmp)/dest.name
            with urllib.request.urlopen(entry['url'], timeout=120) as src, path.open('wb') as out:
                while data := src.read(1024*1024):
                    out.write(data)
                    if out.tell() > entry['bytes']:
                        raise ValueError('Oversize download')
            check(path, entry)
            path.rename(dest)
    else:
        check(dest, entry)
    return dest


def decode(key, box, start, count, y_only=True):
    """Extract Y′ or planar Y′CbCr samples on a 10-bit scale."""
    path = clip(key)
    fields = ['codec_name', 'pix_fmt', 'width', 'height', 'r_frame_rate']
    info = json.loads(subprocess.check_output([
        'ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries',
        'stream='+','.join(fields), '-of', 'json', str(path)]))['streams'][0]
    if [info[k] for k in fields] != CLIPS[key]['format']:
        raise ValueError('Video format changed')
    x, y, w, h = box
    if (min(w, h, count) <= 0 or min(x, y, start) < 0 or
            x+w > info['width'] or y+h > info['height']):
        raise ValueError('Invalid video selection')
    filters = f'trim=start_frame={start}:end_frame={start+count},crop={w}:{h}:{x}:{y}'
    if y_only:
        filters += ',extractplanes=y'
    elif info['pix_fmt'] != 'yuv444p10le':
        raise ValueError('Planar color extraction requires 10-bit 4:4:4')
    raw = subprocess.check_output([
        'ffmpeg', '-nostdin', '-v', 'error', '-xerror', '-threads', '3', '-i', str(path),
        '-map', '0:v:0', '-vf', filters, '-frames:v', str(count), '-fps_mode', 'passthrough',
        '-f', 'rawvideo', '-'])
    shape = (count, h, w) if y_only else (count, 3, h, w)
    if len(raw) != np.prod(shape)*2:
        raise ValueError('Incomplete frame sequence')
    return np.frombuffer(raw, '<u2').reshape(shape).astype('f') / (
        4 if info['pix_fmt'] == 'yuv444p12le' else 1)


def unit_vectors(stack):
    pixels = stack.reshape(len(stack), -1).astype('f')
    pixels -= pixels.mean(1, keepdims=True)
    norm = np.linalg.norm(pixels, axis=1, keepdims=True)
    if not np.all(norm > 0):
        raise ValueError('Missing spatial detail')
    return pixels / norm


def save(dest, name, rows):
    dest.mkdir(parents=True, exist_ok=True)
    with (dest/(name+'.csv')).open('w', newline='') as out:
        writer = csv.DictWriter(out, rows[0].keys(), lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--fetch', action='store_true', help='Download missing clips')
    parser.add_argument('keys', nargs='+', choices=list(CLIPS))
    args = parser.parse_args()
    for key in args.keys:
        print(clip(key, args.fetch).name, 'verified')
