"""5219 negative scan research model. Arrays are float64, channels last."""
from pathlib import Path
import numpy as np
from scipy.ndimage import gaussian_filter
from scipy.optimize import nnls
from scipy.interpolate import PchipInterpolator

ROOT = Path(__file__).parent
DATA = np.genfromtxt(ROOT/'curves.csv', delimiter=',', skip_header=1)
HD = np.loadtxt(ROOT/'hd.csv', delimiter=',', skiprows=1)
NM = DATA[:,0]
SENS = np.nan_to_num(10**DATA[:,1:4])
DYES = DATA[:,4:7]
BASE = DATA[:,7]
BANDS = np.array([0., 12., 45., 130.])  # candidate Gaussian sigmas, micrometers
# Flat-lamp illustrative scanner. Replace with lamp times measured sensor responses.
PROXY = np.exp(-.5*((NM[:,None]-[670,540,450])/[22,18,20])**2)
QUAD = np.ones(len(NM))
QUAD[[0,-1]] = .5
TUNGSTEN = NM**-5/np.expm1(1.4387769e7/(3200*NM))
TUNGSTEN /= TUNGSTEN.max()

def spatial(a, weights, pitch):
    """Linear layer exposures. Each row of weights has unit sum."""
    return sum(gaussian_filter(a, (s/pitch,s/pitch,0), mode='reflect')*w
               for s,w in zip(BANDS,weights.T) if w.any())

def fit_impulse(psf, pitch):
    """Fit centered, background-subtracted layer impulse images, before scanner blur."""
    h,w,c = psf.shape
    if h%2==0 or w%2==0 or c!=3 or pitch<=0 or np.any(psf.sum((0,1))<=0):
        raise ValueError('Need odd dimensions, positive pitch and positive PSF energy')
    point = np.zeros((h,w))
    point[h//2,w//2]=1.
    A = np.array([gaussian_filter(point,s/pitch).ravel() for s in BANDS]).T
    out=[]
    for band in psf.transpose(2,0,1):
        fit=nnls(A,band.ravel()/band.sum())[0]
        if fit.sum()<=0:
            raise ValueError('No positive fit')
        out.append(fit/fit.sum())
    return np.array(out)

def freq(shape):
    h,w=shape
    return np.hypot(np.fft.fftfreq(h)[:,None],np.fft.rfftfreq(w))

def fit_grain(flat_pairs, bins=16):
    """Flat pairs in linear scanner units, shape (levels,2,H,W,3), registered.
    Estimate a real radial cross-spectrum from the common signal in two scans.
    """
    levels, factors, reads=[], [], []
    for first,second in flat_pairs:
        h,w,c=first.shape
        if c!=3 or h<32 or w<32 or (np.minimum(first,second)<=0).any():
            raise ValueError('Need positive RGB flats at least 32x32')
        levels.append(-np.log10((first+second).mean()/2))
        reads.append(((first-second)/np.sqrt(2)).std((0,1)))
        def transform(a):
            a=-np.log10(a)
            return np.fft.fft2(a-a.mean((0,1)),axes=(0,1),norm='ortho')
        a,b=transform(first),transform(second)
        radius=np.hypot(np.fft.fftfreq(h)[:,None],np.fft.fftfreq(w))
        which=np.minimum((radius*np.sqrt(2)*bins).astype(int),bins-1)
        roots=[]
        for j in range(bins):
            mask=(which==j)&(radius>0)
            if not mask.any():
                raise ValueError('Reduce bin count or use larger flats')
            mat=(a[mask].conj().T@b[mask]).real/mask.sum()
            val,vec=np.linalg.eigh((mat+mat.T)/2)
            roots.append((vec*np.sqrt(val.clip(min=0)))@vec.T)
        factors.append(roots)
    order=np.argsort(levels)
    if len(order)<2 or np.any(np.diff(np.sort(levels))<1e-7):
        raise ValueError('Use at least two distinct flat densities')
    return dict(levels=np.array(levels)[order],roots=np.array(factors)[order],
                noise=np.array(reads)[order])

def scanner_grain(scan,profile,seed):
    # The estimated grain is already filtered by this scanner. Do not blur it again.
    rng=np.random.default_rng(seed)
    h,w,_=scan.shape
    d=-np.log10(scan.mean(-1).clip(min=1e-12))
    levels=profile['levels']
    x=np.interp(d,levels,np.arange(len(levels)))
    z=np.fft.rfft2(rng.standard_normal(scan.shape),axes=(0,1),norm='ortho')
    z[0,0]=0
    roots=profile['roots']
    k=np.minimum((freq((h,w))*np.sqrt(2)*roots.shape[1]).astype(int),roots.shape[1]-1)
    delta=np.zeros_like(scan)
    noise=np.zeros_like(scan)
    for j,(root,sd) in enumerate(zip(roots,profile['noise'])):
        weight=np.maximum(0,1-np.abs(x-j))[...,None]
        if not weight.any():
            continue
        # Mix the same whitened field across adjacent density levels.
        y=np.empty_like(z)
        for b,m in enumerate(root):
            mask=k==b
            y[mask]=z[mask]@m
        delta+=weight*np.fft.irfft2(y,s=(h,w),axes=(0,1),norm='ortho')
        noise+=weight*sd
    return scan*10**(-delta)+noise*rng.standard_normal(scan.shape)

def render(data,profile,seed=0,grain=True,ev=0.):
    """Input is relative linear layer exposure (3) or spectral exposure (31).
    Returns linear negative scan, with no display inversion or tone mapping.
    """
    a=np.asarray(data,dtype=float)
    if a.ndim!=3 or a.shape[-1] not in (3,len(NM)) or not np.isfinite(a).all() or a.min()<0:
        raise ValueError('Expected nonnegative finite H x W x 3 or H x W x 31')
    if a.shape[-1]==len(NM):
        q=SENS*QUAD[:,None]
        a=(a@q)/(TUNGSTEN@q)
    weights=profile['weights']
    pitch=float(profile['pitch_um'])
    if pitch<=0 or weights.shape!=(3,len(BANDS)) or (weights<0).any() or not np.allclose(weights.sum(1),1):
        raise ValueError('Invalid spatial profile')
    stops=np.log2(spatial(a,weights,pitch).clip(min=1e-15))+ev
    curves=profile.get('hd',HD)
    net=np.stack([PchipInterpolator(curves[:,0],v)(s.clip(curves[0,0],curves[-1,0]))-v[0]
                  for s,v in zip(stops.transpose(2,0,1),curves[:,1:].T)],-1)
    # Effective mapping from net channel densities to dye amounts, not microscopic DIR.
    dyes=(net@profile['mix']).clip(min=0)
    scanner=profile['scanner']*QUAD[:,None]
    if (scanner<0).any() or (scanner.sum(0)<=0).any():
        raise ValueError('Scanner responses must be nonnegative with nonzero sums')
    scanner=scanner/scanner.sum(0)
    out=np.empty_like(dyes)
    # Bound temporary spectral memory.
    for i in range(0,len(out),32):
        transmission=10**(-(BASE+dyes[i:i+32]@DYES.T))
        out[i:i+32]=transmission@scanner
    sigma=float(profile['scanner_sigma_um'])/pitch
    out=gaussian_filter(out,(sigma,sigma,0))
    return scanner_grain(out,profile,seed) if grain else out
