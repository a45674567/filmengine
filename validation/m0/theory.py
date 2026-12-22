"""Independent continuous lens and half-plane integrals, sampled only at the end."""
import numpy as np
from scipy.special import ndtr,roots_legendre
from scipy.interpolate import CubicSpline
from common import CASES, area, SIZE


def rule(n):
    x,w=roots_legendre(n)
    return (1+x)/2,w/2


def kernel(tau,u):
    if not tau:
        return np.ones_like(u)
    return -np.expm1(-tau*np.exp(-2.5*u))


def lens(tau,n):
    # Two unit disks, center separation h. Reflect their common quadrant
    # about y=0 and x=h/2. Substitute x=1-(1-h/2)t² at the circular rim.
    h=np.linspace(0.,2.,4097)
    if not tau:
        value=2*np.arccos(h/2)-h*np.sqrt(1-h*h/4)
    else:
        t,w=rule(n)
        value=[]
        for a in np.array_split(h,65):
            d=a[:,None,None]
            x=1-(1-d/2)*t[None,:,None]**2
            ymax=np.sqrt(1-x*x)
            y=ymax*t
            jac=2*(1-d/2)*t[None,:,None]*ymax
            q=kernel(tau,x*x+y*y)*kernel(tau,(x-d)**2+y*y)
            value.extend(4*((q*jac)@w)@w)
    return CubicSpline(h,value)


def average(distance,variable,limit,integral,n):
    # Integrals scale as r². Split where the domain first becomes non-empty.
    if not variable:
        return integral(np.minimum(distance,limit))
    t,w=rule(n)
    lower=np.log(np.clip(distance/limit,.4,2))/.35
    upper=np.log(2)/.35
    z=lower[:,None]+(upper-lower)[:,None]*t
    r=np.exp(.35*z)
    pdf=np.exp(-z*z/2)/np.sqrt(2*np.pi)
    val=(upper-lower)*((pdf*r*r*integral(np.minimum(distance[:,None]/r,limit)))@w)
    for radius,prob in [(.4,ndtr(np.log(.4)/.35)),(2.,ndtr(-upper))]:
        val+=prob*radius**2*integral(np.minimum(distance/radius,limit))
    return val


def covariance(case,n=48):
    tau,variable=CASES[case]
    lag=np.fft.fftfreq(SIZE)*SIZE/8
    dist,indices=np.unique(np.hypot(lag[:,None],lag),return_inverse=True)
    overlap=average(dist,variable,2,lens(tau,n),n)
    return (.01*np.expm1(np.log(10)*overlap/area(tau,variable)))[indices.reshape(SIZE,SIZE)]


def step(case,x,n=64):
    # Integrate the part of each circular shell across the step.
    tau,variable=CASES[case]
    t,w=rule(n)
    def segment(a):
        u=a[...,None]+(1-a[...,None])*t**2
        angle=np.arccos(np.clip(a[...,None]/u,0,1))
        return (4*angle*u*kernel(tau,u*u)*t*(1-a[...,None]))@w
    fraction=average(abs(x),variable,1,segment,n)/area(tau,variable)
    return .2+.8*np.where(x>0,1-fraction,fraction)
