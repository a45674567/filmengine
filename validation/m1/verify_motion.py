"""Offline consistency and optional replay checks for the two motion studies."""
import argparse
import csv
from pathlib import Path

import numpy as np
from motion import ROOT

OUT = ROOT.parents[1]/'research'/'validation'/'motion'
COUNTS = dict(delivery=240, grids=3, identity=1, geometry=144, patches=23,
              spectrum=1035, scores=286)


def read(base, name):
    with (base/(name+'.csv')).open() as stream:
        rows = list(csv.DictReader(stream))
    np.testing.assert_equal(len(rows), COUNTS[name])
    return rows


def array(rows, field):
    return np.array([float(r[field]) for r in rows])


def verify(replay=None):
    data = {name: read(OUT, name) for name in COUNTS}
    delivery = data['delivery']
    for field in ['frame', 'closest_4k']:
        np.testing.assert_array_equal(array(delivery, field), np.arange(240))
    np.testing.assert_array_less(array(delivery, 'other_max_r'), .031)
    np.testing.assert_array_less(.997, array(delivery, 'matched_r'))
    for row in data['grids']:
        np.testing.assert_allclose(array(delivery, row['grid']+'_rms').mean(),
                                   float(row['mean_spatial_rms']), rtol=1e-6)
    geo = data['geometry']
    np.testing.assert_array_equal(array(geo, 'frame'), np.arange(96, 240))
    detail = array(geo, 'dpx_detail_r')
    np.testing.assert_array_equal(np.flatnonzero(detail > .95)+96, [152])
    np.testing.assert_allclose(detail.max(), float(data['identity'][0]['detail_r']))
    np.testing.assert_array_less(np.hypot(array(geo, 'dx'), array(geo, 'dy')), .457)
    np.testing.assert_array_equal(array(data['patches'], 'patch'), np.arange(1, 24))
    power = data['spectrum']
    np.testing.assert_array_equal(array(power, 'patch'), np.repeat(np.arange(1, 24), 45))
    np.testing.assert_array_equal([r['channel'] for r in power], list('R'*15+'G'*15+'B'*15)*23)
    np.testing.assert_array_less(0, array(power, 'power_code2'))
    for prefix, sign in [('alexa', 1), ('epic', -1)]:
        rows = [r for r in data['scores'] if r['source'].startswith(prefix)]
        np.testing.assert_array_equal(array(rows, 'frame'), np.delete(np.arange(96, 240), 56))
        np.testing.assert_allclose(array(rows, 'fixed_affine_mae')-array(rows, 'delivered_mae'),
                                   array(rows, 'change'))
        for field in ['change', 'clipped_change']:
            np.testing.assert_array_less(0, sign*array(rows, field))
    print('Verified 240 presentation pairs, 144 chart frames, 23 patches and 286 comparisons.')
    if replay:
        for name, records in data.items():
            new = read(replay, name)
            for field in records[0]:
                if field in ('source', 'grid', 'channel'):
                    np.testing.assert_array_equal([r[field] for r in records], [r[field] for r in new])
                else:
                    np.testing.assert_allclose(array(new, field), array(records, field),
                                               atol=1e-6, rtol=2e-6, err_msg=f'{name}/{field}')
        print('All seven motion tables agree with the replay.')


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--replay', type=Path)
    verify(parser.parse_args().replay)
