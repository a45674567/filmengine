"""Sample the two half-planes with independent Poisson counts and PCG64."""
import csv
import ctypes as ct
import numpy as np
from scipy.stats import t
from common import CASES, OUT, CACHE, area
from theory import step

X=np.array([-2.,-1.,-.5,-.25,0.,.25,.5,1.,2.])
BATCH=256


def events(rng,case,n):
    peak,variable=CASES[case]
    # A four-by-twenty rectangle on either side includes all possible contributors.
    counts=rng.poisson(80*np.log(10)/area(peak,variable)*np.array([.2,1.]),(n,2))
    ends=np.r_[0,counts.sum(1).cumsum()]
    grains=rng.random((ends[-1],3))
    grains[:,0]=4*(grains[:,0]-np.repeat(np.tile([1.,0.],n),counts.ravel()))
    grains[:,1]=20*grains[:,1]-2
    grains[:,2]=np.clip(np.exp(.35*rng.normal(size=len(grains))),.4,2.) if variable else 1.
    return grains,ends


def raster(case,grains,ends,x=X,y0=0.,ny=128):
    buf=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    idx=np.ctypeslib.ndpointer(dtype=np.int64,flags='C_CONTIGUOUS')
    fn=ct.CDLL(str(CACHE/'edge.so')).raster
    fn.argtypes=[buf,idx,ct.c_int,ct.c_double,buf,ct.c_int,ct.c_double,ct.c_int,buf]
    fn.restype=None
    out=np.empty((len(ends)-1,len(x),ny))
    fn(grains,ends,len(out),CASES[case][0],x,len(x),y0,ny,out)
    return out


def collect(case,seed,n):
    rng=np.random.Generator(np.random.PCG64(seed))
    data=[]
    for _ in range(n//BATCH):
        g,ends=events(rng,case,BATCH)
        data.append(raster(case,g,ends).mean(2))
    return np.concatenate(data)


def intervals(data):
    n=len(data)
    mean=data.mean(0)
    sd=data.std(0,ddof=1)
    hw=t.ppf(1-.025/len(X),n-1)*sd/np.sqrt(n)/mean/np.log(10)
    return mean,sd,hw


def main():
    with (OUT/'step.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case x pilot_seed pilot_n pilot_hw seed n theory mean_T sd_T density_error halfwidth quadrature_change'.split())
        for case in range(len(CASES)):
            seed=420000000+case
            pilot=collect(case,seed,2048)
            ph=intervals(pilot)[2]
            n=max(8192,int(np.ceil(2048/BATCH*(ph.max()/.002)**2))*BATCH)
            print(case,'main n',n,flush=True)
            theory=step(case,X)
            change=abs(theory-step(case,X,32))
            data=collect(case,seed+100,n)
            mean,sd,hw=intervals(data)
            err=-np.log10(mean)-theory
            print(case,'edge bound',max(abs(err)+hw+change),flush=True)
            for j,x in enumerate(X):
                w.writerow([case,x,seed,2048,ph[j],seed+100,n,theory[j],mean[j],sd[j],err[j],hw[j],change[j]])
            f.flush()

if __name__=='__main__':
    main()
