"""Fit a scan profile from a data file, or render from an existing profile."""
import argparse
import numpy as np
from demo import calibrate
from engine import render, ScannerLUT

cli=argparse.ArgumentParser(description=__doc__)
cmd=cli.add_subparsers(dest='cmd',required=True)
fit=cmd.add_parser('fit')
fit.add_argument('measurements')
fit.add_argument('profile')
scan=cmd.add_parser('scan')
scan.add_argument('profile')
scan.add_argument('input')
scan.add_argument('output')
scan.add_argument('--seed',type=int,default=0)
scan.add_argument('--ev',type=float,default=0.)
scan.add_argument('--clean',action='store_true')
scan.add_argument('--scanner-lut', action='store_true',
                  help='Use an approximate 65 cubed dye-to-scanner table')
if __name__=='__main__':
    args=cli.parse_args()
    if args.cmd=='fit':
        with np.load(args.measurements,allow_pickle=False) as m:
            np.savez_compressed(args.profile,**calibrate(m))
    else:
        with np.load(args.profile,allow_pickle=False) as p:
            print(p['generation'],p['provenance'])
            profile = dict(p)
            lut = ScannerLUT(profile) if args.scanner_lut else None
            data = np.load(args.input, allow_pickle=False)
            np.save(args.output, render(data, profile, args.seed, not args.clean,
                                        args.ev, scanner_lut=lut))
