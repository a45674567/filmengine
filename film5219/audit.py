"""Independent FP64 checks of the pasted report. Run with Python, NumPy and SciPy."""
import numpy as np
from scipy.special import ndtr
from scipy.integrate import quad
from scipy.signal import fftconvolve

def cloud(u):
    return -np.expm1(-2.72356*np.exp(-2.5*u))

def moment(s=.35,lo=.4,hi=2):
    # Winsorized, not rejection-truncated, log-normal
    a,b=np.log([lo,hi])/s
    return lo*lo*ndtr(a)+np.exp(2*s*s)*(ndtr(b-2*s)-ndtr(a-2*s))+hi*hi*ndtr(-b)

def check():
    area=np.pi*quad(cloud,0,1)[0]
    print(f"E[r^2] = {moment():.7f}, E[A_eff] = {area*moment():.7f}, fixed = {area:.7f}")
    print("critical-angle displacement in micrometers")
    for t,n in [(127,1.48),(132,1.5),(120,1.65)]:
        print(t,n,round(2*t/np.sqrt(n*n-1),3))
    for sub in (8,16,32):
        # Integrate q*q on a much finer grid than the 0.125-spaced pixel centers.
        step=1/(8*sub)
        x=(np.arange(-8*sub,8*sub)+.5)*step
        r2=x[:,None]**2+x**2
        q=cloud(r2)*(r2<1)
        b=fftconvolve(q,q[::-1,::-1],mode="full")[sub-1::sub,sub-1::sub]*step**2
        print(f"subsamples per axis {sub}")
        print("D     S(0)      95% halfwidth at 24 and 250    tiles for ±.005   box ratio")
        for d in (.2,1,2,3):
            mean=10**(-d)
            cov=mean**2*np.expm1(d*np.log(10)*b/area)
            s0=cov.sum()/64
            hw=1.96*np.sqrt(s0/256)/(np.log(10)*mean)
            ratio=(cov[15,15]+2*cov[15,16]+cov[16,16])/(4*cov[15,15])
            print(f"{d:.1f}   {s0:.8f}   {hw/np.sqrt(24):.6f}   {hw/np.sqrt(250):.6f}    {int(np.ceil((hw/.005)**2)):7d}   {ratio:.6f}")
if __name__=='__main__':
    check()
