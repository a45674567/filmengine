"""Paired backend, translation, threading and independent tile tests."""
import csv
import ctypes as ct
import hashlib
import numpy as np
from common import CASES, DENSITIES, OUT, load, parameters, run, area
from edge import raster

THREADS=ct.CDLL('libgomp.so.1')
THREADS.omp_set_dynamic(0)
N=8


def digest(*arrays):
    h=hashlib.sha256()
    for a in arrays:
        h.update(a.tobytes())
    return h.hexdigest()


def numpy_periodic(grains,peak,phase):
    # Direct squared distances and scatter-add, without the C++ separable factors.
    extent=int(np.ceil(grains[:,2].max()))
    offsets=np.arange(-extent,extent+1)
    out=np.zeros((128,128))
    for start in range(0,len(grains),128):
        x,y,r=grains[start:start+128].T[:,:,None]
        i=np.floor(x-phase).astype(int)+offsets
        j=np.floor(y-phase).astype(int)+offsets
        u=((i+phase-x)[:,None,:]**2+(j+phase-y)[:,:,None]**2)/r[:,:,None]**2
        g,row,col=np.nonzero(u<1)
        index=(j[g,row]%128,i[g,col]%128)
        if not peak:
            out[index]=1.
        else:
            np.add.at(out,index,peak*np.exp(-2.5*u[g,row,col]))
    return np.exp(-out) if peak else 1-out


def paired(case,d):
    seed=600000000+1000*case+100*DENSITIES.index(d)
    results=[]
    for threads in (1,4,4):
        THREADS.omp_set_num_threads(threads)
        stats,images=run(case,d,seed,N,N)
        results.append(digest(stats,images))
    if len(set(results))!=1:
        raise ValueError('Replay mismatch')
    count,variable,peak=parameters(case,d)
    buf=np.empty((8192,3))
    delta=np.zeros((N,4))
    for i in range(N):
        k=load().events(seed+i,count,variable,buf,len(buf))
        if not 0<k<=len(buf):
            raise ValueError('Event count out of range')
        full=numpy_periodic(buf[:k],peak,0.)
        shifted=numpy_periodic(buf[:k],peak,.5)
        delta[i,0]=abs(full-images[i]).max()
        delta[i,1:]=np.array([full.mean(),(full**2).mean(),shifted.mean()])-stats[i]
    return [case,d,seed,N,*results,*np.max(abs(delta),axis=0)]


def tile(case,seed,i,j,w,h,halo,phase):
    """Regenerate contributors per crop using deterministic world cells."""
    peak,variable=CASES[case]
    x=(np.arange(i,i+w)-32+phase)/8
    y=(np.arange(j,j+h)+phase)/8
    cells=[]
    # One-unit cells offset from the density step. Thin the crossing cell
    # point by point. Keys never depend on the requested output rectangle.
    low=np.floor([x[0]-halo-.375,y[0]-halo-.375]).astype(int)
    high=np.floor([x[-1]+halo-.375,y[-1]+halo-.375]).astype(int)
    for cy in range(low[1],high[1]+1):
        for cx in range(low[0],high[0]+1):
            rng=np.random.Generator(np.random.Philox([seed,cx+100,cy+100]))
            n=rng.poisson(np.log(10)/area(peak,variable))
            events=rng.random((n,4))
            events[:,:2]+=[cx+.375,cy+.375]
            events[:,2]=np.clip(np.exp(.35*rng.normal(size=n)),.4,2.) if variable else 1.
            keep=events[:,3]<np.where(events[:,0]<0,.2,1.)
            cells.append(events[keep,:3])
    g=np.concatenate(cells)
    return raster(case,g,np.array([0,len(g)],dtype=np.int64),x,y[0],h)[0]


def seams(case,phase):
    seed=700000000+case
    whole=tile(case,seed,0,0,64,64,2,phase)
    cuts=[0,11,32,51,64]
    parts=[(i,j,s-i,t-j) for i,s in zip(cuts,cuts[1:]) for j,t in zip(cuts,cuts[1:])]
    def stitch(halo):
        field=np.empty_like(whole)
        for i,j,w,h in reversed(parts):
            field[i:i+w,j:j+h]=tile(case,seed,i,j,w,h,halo,phase)
        return field
    valid=stitch(2)
    broken=stitch(0)
    return [case,phase,seed,len(parts),digest(whole),digest(valid),
            np.count_nonzero(whole!=valid),np.count_nonzero(whole!=broken)]


def main():
    with (OUT/'replay.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case D seed n serial parallel repeat max_pixel max_mean max_second max_shifted_mean'.split())
        for case in range(len(CASES)):
            for d in DENSITIES:
                row=paired(case,d)
                w.writerow(row)
                if max(row[7:])>1e-12:
                    raise ValueError(row)
            print('paired',case,flush=True)
    with (OUT/'seams.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case phase seed tiles whole assembled changed missing_halo_changed'.split())
        for case in range(len(CASES)):
            for phase in (0.,.5):
                row=seams(case,phase)
                w.writerow(row)
                if row[4]!=row[5] or row[-1]==0:
                    raise ValueError(row)
            print('seams',case,flush=True)

if __name__=='__main__':
    main()
