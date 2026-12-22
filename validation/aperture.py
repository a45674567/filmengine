"""Finite square integration on the simulated D=1 tiles. Variance is about the known ensemble mean."""
from scipy.signal import fftconvolve
from scipy.stats import t
from scipy.integrate import quad
from audit import cloud
import numpy as np
maps=np.memmap('maps.bin',mode='r',shape=(4096,128,128),dtype=np.float64)
x=(np.arange(-256,256)+.5)/256
r=x[:,None]**2+x**2
q=cloud(r)*(r<1)
overlap=fftconvolve(q,q[::-1,::-1],mode='full')[31::32,31::32]/256**2
cov=.01*np.expm1(np.log(10)*overlap/(np.pi*quad(cloud,0,1)[0]))
print('side_samples,theory_variance,observed_variance,error_pct,bonferroni_95_halfwidth_pct')
for n in (1,2,4,8,16):
    w=np.maximum(0,n-abs(np.arange(-15,16)))/n**2
    true=w@cov@w
    def var(tile):
        m=tile.reshape(128//n,n,128//n,n).mean((1,3))
        return np.mean((m-.1)**2)
    vals=np.array([var(tile) for tile in maps])
    ci=100*t.ppf(1-.025/5,len(vals)-1)*vals.std(ddof=1)/np.sqrt(len(vals))/true
    print(f'{n},{true:.9g},{vals.mean():.9g},{100*(vals.mean()/true-1):.6g},{ci:.6g}')
