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

def spatial(a, weights, pitch, bands=BANDS):
    """Linear layer exposures. Each row of weights has unit sum."""
    return sum(gaussian_filter(a, (s/pitch,s/pitch,0), mode='reflect')*w
               for s,w in zip(bands,weights.T) if w.any())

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

def aperture_kernels(pitch,diameter,grain_sigma):
    """Area-sampled circular aperture and correlated density-noise kernel."""
    from scipy.signal import convolve2d
    if min(pitch,diameter,grain_sigma)<=0:
        raise ValueError('Invalid physical scale')
    r=diameter/(2*pitch)
    n=int(np.ceil(r+.5))
    u=np.arange(-n,n+1)[:,None]+(np.arange(32)+.5)/32-.5
    a=(u[:,None,:,None]**2+u[None,:,None,:]**2<=r*r).mean((2,3))
    a/=a.sum()
    width=grain_sigma/pitch
    n=int(4*width+.5)
    k=np.exp(-.5*(np.arange(-n,n+1)/width)**2)
    k/=k.sum()
    scale=np.linalg.norm(convolve2d(a,np.outer(k,k)))
    return a,scale

def chart_noise(absolute,profile,seed):
    """Effective density perturbation. Chart sigma is specified at 48 um."""
    pitch=float(profile['pitch_um'])
    size=float(profile['grain_sigma_um'])
    _,scale=aperture_kernels(pitch,float(profile['aperture_um']),size)
    z=gaussian_filter(np.random.default_rng(seed).standard_normal(absolute.shape),
                      (size/pitch,size/pitch,0),mode='reflect')
    for i,(d,s) in enumerate(zip(profile['grain_density'],profile['grain_rms'])):
        z[...,i]*=np.interp(absolute[...,i],d,s)/scale
    return z

def _scanner_parameters(profile):
    nm = profile.get('wavelength_nm', NM)
    scanner = profile['scanner'].copy()
    if (scanner.shape != (len(nm), 3) or not np.isfinite(scanner).all()
            or (scanner < 0).any() or (scanner.sum(0) <= 0).any()):
        raise ValueError('Scanner responses must be finite, nonnegative with nonzero sums')
    scanner[[0, -1]] *= .5
    return profile.get('base', BASE), profile.get('dye_basis', DYES), scanner/scanner.sum(0)


def _integrate(dyes, base, basis, scanner):
    out = np.empty_like(dyes)
    for i in range(0, len(out), 32):
        density = base + dyes[i:i+32] @ basis.T
        transmission = 10**(-np.maximum(density, 0))
        out[i:i+32] = transmission @ scanner
    return out


class ScannerLUT:
    """Approximate only the dye-to-scan integral with trilinear density interpolation."""
    def __init__(self, profile, size=65):
        if not isinstance(size, int) or not 2 <= size <= 129:
            raise ValueError('Use an integer table size between 2 and 129')
        self.params = tuple(x.copy() for x in _scanner_parameters(profile))
        # Include headroom for the public profile's stochastic dye excursions.
        self.low, self.high = -.5, 3.
        axis = np.linspace(self.low, self.high, size)
        samples = np.stack(np.meshgrid(axis, axis, axis, indexing='ij'), -1)
        scan = _integrate(samples.reshape(-1, size, 3), *self.params)
        self.table = -np.log10(scan.reshape(samples.shape))

    def evaluate(self, dyes, params):
        from scipy.ndimage import map_coordinates
        if not all(np.array_equal(a, b) for a, b in zip(params, self.params)):
            raise ValueError('Scanner LUT was built for different spectral data')
        scale = (len(self.table)-1) / (self.high-self.low)
        coords = np.moveaxis((dyes-self.low)*scale, -1, 0)
        result = np.empty_like(dyes)
        for j in range(3):
            result[..., j] = 10**(-map_coordinates(self.table[..., j], coords,
                                                   order=1, mode='nearest'))
        outside = ((dyes < self.low) | (dyes > self.high)).any(-1)
        if outside.any():
            result[outside] = _integrate(dyes[outside], *params)
        return result


def render(data,profile,seed=0,grain=True,ev=0.,*,scanner_lut=None):
    """Relative film-layer exposures, or spectral samples spanning 400–700 nm.
    Both versions accept 31 samples. The public profile also accepts 61.
    Return linear scanner transmission, without a positive viewing transform.
    """
    a=np.asarray(data,dtype=float)
    nm=profile.get('wavelength_nm',NM)
    if a.ndim!=3 or a.shape[-1] not in (3,len(NM),len(nm)) or not a.size or not np.isfinite(a).all() or a.min()<0:
        raise ValueError('Expected nonnegative finite H x W x 3 or compatible spectral grid')
    if a.shape[-1]!=3:
        n=a.shape[-1]
        step=(len(nm)-1)//(n-1)
        w=nm[::step]
        q=profile.get('sensitivity',SENS)[::step].copy()
        q[[0,-1]]*=.5
        lamp=w**-5/np.expm1(1.4387769e7/(3200*w))
        a=(a@q)/((lamp/lamp.max())@q)
    weights=profile['weights']
    pitch=float(profile['pitch_um'])
    bands=profile.get('bands_um',BANDS)
    if pitch<=0 or weights.shape!=(3,len(bands)) or (weights<0).any() or not np.allclose(weights.sum(1),1):
        raise ValueError('Invalid spatial profile')
    if 'mtf_pitch_um' in profile and pitch!=float(profile['mtf_pitch_um']):
        raise ValueError('Refit the discrete MTF basis for this pitch')
    stops=np.log2(spatial(a,weights,pitch,bands).clip(min=1e-15))+ev
    curves=profile.get('hd',HD)
    net=np.stack([PchipInterpolator(curves[:,0],v)(s.clip(curves[0,0],curves[-1,0]))-v[0]
                  for s,v in zip(stops.transpose(2,0,1),curves[:,1:].T)],-1)
    chart='grain_rms' in profile
    if chart and grain:
        net+=chart_noise(net+curves[0,1:],profile,seed)
    dyes=net@profile['mix']
    if not chart or not grain:
        np.maximum(dyes,0,out=dyes)
    params = _scanner_parameters(profile)
    out = _integrate(dyes, *params) if scanner_lut is None else scanner_lut.evaluate(dyes, params)
    sigma=float(profile['scanner_sigma_um'])/pitch
    out=gaussian_filter(out,(sigma,sigma,0))
    return scanner_grain(out,profile,seed) if grain and not chart else out
