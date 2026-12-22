"""Use a disjoint pilot to size each run before evaluating it."""
import numpy as np
import csv
from common import PILOT, OUT, CASES, DENSITIES, MARGINS, metrics, run

def main():
    OUT.mkdir(exist_ok=True)
    with (OUT/'pilot.csv').open('w') as f:
        writer=csv.writer(f,lineterminator='\n')
        writer.writerow(['case','D','pilot_seed','pilot_n','density_hw','variance_hw','shift_hw','main_seed','main_n'])
        for c in range(len(CASES)):
            for j,d in enumerate(DENSITIES):
                idx=4*c+j
                pilot_seed=20000000+idx*10000
                stats,_=run(c,d,pilot_seed,PILOT)
                _,half=metrics(c,d,stats)
                # Aim for individual 95% intervals below 40% of each margin.
                # Floors guard against rare events in the densest fields.
                floor=[4096,8192,20000,120000][j]
                n=max(floor, int(np.ceil(PILOT*(half/MARGINS/.4).max()**2/1024))*1024)
                if n>=10000000:
                    raise ValueError('Seed range exhausted')
                row=[c,d,pilot_seed,PILOT,*half,100000000+idx*10000000,n]
                writer.writerow(row)
                f.flush()
                print(c,d,n,flush=True)

if __name__=='__main__':
    main()
