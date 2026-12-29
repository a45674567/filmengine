"""Check the published records offline. Optionally compare a fresh repeat run."""
import argparse
import csv
from collections import Counter
from pathlib import Path

import numpy as np
from sources import MANIFEST, ROOT

STUDY = ROOT.parents[1] / 'research' / 'validation'
SCAN = STUDY / 'scanner' / 'public'
REG = STUDY / 'registration'


def rows(base, name, length):
    with (base / (name + '.csv')).open() as stream:
        records = list(csv.DictReader(stream))
    if len(records) != length:
        raise ValueError(f'Unexpected row count for {name}')
    return records


def check(replay=None):
    if len(set(r['sha256'] for r in MANIFEST.values())) != 16:
        raise ValueError('Unexpected source inventory')
    np.testing.assert_equal(sorted(Counter(r['group'] for r in MANIFEST.values()).values()),
                            [2, 3, 3, 4, 4])
    counts = dict(levels=36, alignment=8, spectra=540, offsets=126, covariance=36)
    tables = {k: rows(SCAN, k, v) for k, v in counts.items()}
    for r in tables['alignment']:
        a, b = (MANIFEST[r[name]]['group'] for name in ('scan', 'reference'))
        np.testing.assert_equal(a, b)
        if float(r['disagreement_px']) > .018 or float(r['min_ecc']) < .9996:
            raise ValueError('Unexpected scan geometry')
    def key(row):
        return row['group'], row['center_y'], row['channel']
    levels = {key(r): r for r in tables['levels']}
    np.testing.assert_equal(len(levels), 36)
    for k, row in levels.items():
        offsets = [r for r in tables['offsets'] if key(r) == k]
        scans = sorted(n for n, r in MANIFEST.items() if r['group'] == k[0])
        np.testing.assert_equal(sorted(r['scan'] for r in offsets), scans)
        drift = [float(r['offset_DN']) for r in offsets]
        np.testing.assert_allclose(np.mean(drift), 0, atol=1e-9)
        np.testing.assert_allclose(np.ptp(drift), float(row['drift_range_DN']))
        bands = [r for r in tables['spectra'] if key(r) == k]
        if (len(bands) != 15 or not np.all(np.diff([float(r['cycles_per_mm']) for r in bands]) > 0)
                or not all(0 <= float(r['power_DN2_mm2']) < np.inf for r in bands)):
            raise ValueError(f'Invalid spectrum {k}')
        if not float(row['pair_min_DN']) <= float(row['rms_DN']) <= float(row['pair_max_DN']):
            raise ValueError(f'Pair RMS disagreement {k}')
    for r in tables['covariance']:
        i, j = (float(levels[r['group'], r['center_y'], c]['rms_DN']) for c in r['pair'])
        np.testing.assert_allclose(float(r['covariance_DN2'])/(i*j), float(r['correlation']))
    for r in rows(REG, 'photos', 3):
        if float(r['p95_px']) >= 1.5 or int(r['held_cells']) < 3:
            raise ValueError('Unexpected photo result')
    charts = rows(REG, 'chart', 48)
    for r in rows(REG, 'cml', 2):
        group = [p for p in charts if p['source'] == r['source']]
        np.testing.assert_equal(Counter(p['subset'] for p in group), dict(train=11, held=12, weak=1))
        errors = [float(p['error_px']) for p in group if p['subset'] == 'held']
        if np.percentile(errors, 95) >= 1 or float(r['p95_px']) < 100:
            raise ValueError('Recheck local versus global registration')
    direction = [np.sign(float(r['affine_mae'])-float(r['as_delivered_mae'])) for r in rows(REG, 'neutral', 2)]
    np.testing.assert_equal(direction, [1, -1])
    for r in rows(REG, 'gold', 6):
        np.testing.assert_equal(r['status'], 'insufficient' if r['group']=='gold_original' else 'measured')
    print('M1 records verified across 16 inputs, 36 channel regions and 8 image pairs.')
    if replay:
        for name, reference in tables.items():
            fresh = rows(replay, name, len(reference))
            for a, b in zip(reference, fresh):
                for field, value in a.items():
                    if field in {'group', 'scan', 'reference', 'channel', 'pair'}:
                        np.testing.assert_equal(value, b[field])
                    else:
                        np.testing.assert_allclose(float(value), float(b[field]), rtol=2e-6, atol=1e-6)
        print('All five repeat tables agree with the supplied run.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', type=Path)
    check(parser.parse_args().replay)
