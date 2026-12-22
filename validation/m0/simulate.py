"""Regenerate the FP64 fields, cached tile statistics and auditable sufficient statistics."""
import csv
import numpy as np
from common import CACHE, OUT, run, metrics, MARGINS

def main():
    with (OUT/'pilot.csv').open() as f:
        plan=list(csv.DictReader(f))
    with (OUT/'moments.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case D seed n x y z xx xy xz yy yz zz density_error density_hw variance_error variance_hw shift_error shift_hw'.split())
        # Finish D=1 first for Fourier analysis while denser cases run.
        for row in sorted(plan,key=lambda r:abs(float(r['D'])-1)):
            c,d=int(row['case']),float(row['D'])
            seed,n=int(row['main_seed']),int(row['main_n'])
            stats,images=run(c,d,seed,n,8192 if d==1 else 0)
            if d==1:
                np.save(CACHE/f'maps{c}.npy',images)
            del images
            np.save(CACHE/f'stats{c}_{d}.npy',stats)
            err,hw=metrics(c,d,stats)
            cross=(stats.T@stats)[np.triu_indices(3)]
            w.writerow([c,d,seed,n,*stats.sum(0),*cross,*np.column_stack([err,hw]).ravel()])
            f.flush()
            print(c,d,n,'bounds',np.round((abs(err)+hw)/MARGINS,4),flush=True)

if __name__=='__main__':
    main()
