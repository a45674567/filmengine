"""Compare annular mean power with sampled covariance, independent tiles as units."""
import numpy as np
from scipy.signal import fftconvolve
from scipy.integrate import quad
from scipy.stats import t
from audit import cloud

maps=np.memmap("maps.bin",mode="r",shape=(4096,128,128),dtype=np.float64)
# Continuous kernel overlap by fine-grid quadrature, sampled at pixel lags.
sub=32
step=1/(8*sub)
x=(np.arange(-8*sub,8*sub)+.5)*step
r2=x[:,None]**2+x**2
q=cloud(r2)*(r2<1)
b=fftconvolve(q,q[::-1,::-1],mode="full")[sub-1::sub,sub-1::sub]*step**2
area=np.pi*quad(cloud,0,1)[0]
lag=np.zeros((128,128))
lag[49:80,49:80]=.01*np.expm1(np.log(10)*b/area)
theory=np.fft.fft2(np.fft.ifftshift(lag)).real/64
f=np.fft.fftfreq(128,d=.125)
r=np.hypot(f[:,None],f)
bands=np.arange(0,4,.25)
masks=[(r>=lo)&(r<lo+.25)&(r>0) for lo in bands]
powers=[]
for tile in maps:
    nps=abs(np.fft.fft2(tile-.1,norm='ortho'))**2/64
    powers.append([nps[mask].mean() for mask in masks])
powers=np.array(powers)
ref=np.array([theory[mask].mean() for mask in masks])
error=(powers/ref-1)*100
ci=t.ppf(1-.025/len(masks),len(maps)-1)*error.std(0,ddof=1)/np.sqrt(len(maps))
import sys
print('lower_cycles_per_radius,upper_exclusive,theory,mean,relative_error_pct,bonferroni_95_halfwidth_pct')
np.savetxt(sys.stdout,np.column_stack([bands,bands+.25,ref,powers.mean(0),error.mean(0),ci]),delimiter=',',fmt='%.9g')
