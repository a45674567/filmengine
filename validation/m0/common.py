"""Shared configuration for the Milestone 0 validation runs."""
import ctypes as ct
import itertools
from pathlib import Path
import numpy as np
from scipy.integrate import quad
from scipy.special import ndtr
from scipy.stats import t

HERE = Path(__file__).resolve().parent
OUT = HERE/'results_m0'
CACHE = HERE/'cache'
CASES = list(itertools.product((0.,1.,2.72356), (False,True)))
DENSITIES = [.2,1.,2.,3.]
SIZE = 128
MARGINS = np.array([.005,.02,.002])
PILOT = 2048


def area(tau,variable):
    s=.35
    a,b=np.log([.4,2])/s
    r2=.16*ndtr(a)+np.exp(2*s*s)*(ndtr(b-2*s)-ndtr(a-2*s))+4*ndtr(-b)
    return np.pi*(r2 if variable else 1.)*absorption(tau,1)


def absorption(tau,n):
    if not tau:
        return 1.
    return quad(lambda u:(-np.expm1(-tau*np.exp(-2.5*u)))**n,0,1)[0]


def parameters(case,density):
    tau,variable=CASES[case]
    return 256*np.log(10)*density/area(tau,variable),int(variable),tau


def load():
    lib=ct.CDLL(str(CACHE/'fields.so'))
    real=ct.c_double
    buf=np.ctypeslib.ndpointer(dtype=np.float64,flags='C_CONTIGUOUS')
    lib.fields.argtypes=[ct.c_uint64,ct.c_int,real,ct.c_int,real,buf,buf,ct.c_int]
    lib.fields.restype=None
    lib.events.argtypes=[ct.c_uint64,real,ct.c_int,buf,ct.c_int]
    lib.events.restype=ct.c_int
    return lib


def run(case,density,seed,n,keep=0):
    if not 0<=keep<=n:
        raise ValueError('Invalid field count')
    stats=np.empty((n,3))
    fields=np.empty((keep,SIZE,SIZE))
    load().fields(seed,n,*parameters(case,density),stats,fields,keep)
    return stats,fields


def metrics(case,density,stats):
    tau,_=CASES[case]
    x,y,z=stats.T
    m=x.mean()
    v=10**(-2*density)*np.expm1(density*np.log(10)*absorption(tau,2)/absorption(tau,1))
    errors=np.array([-np.log10(m)-density,(y.mean()-m*m)/v-1,np.log10(z.mean()/m)])
    influence=np.array([-x/m/np.log(10),(y-2*m*x)/v,(z/z.mean()-x/m)/np.log(10)])
    half=t.ppf(.975,len(x)-1)*influence.std(axis=1,ddof=1)/np.sqrt(len(x))
    return errors,half
