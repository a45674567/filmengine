"""Numerical chart consistency only. Optional path is a pinned Spektrafilm JSON."""
import numpy as np
from scipy.ndimage import convolve
from engine import aperture_kernels,chart_noise,render
from build_public import ROOT,manifest
import json,hashlib,sys
from pathlib import Path

def check(profile):
    a,_=aperture_kernels(8.,48.,5.)
    for i,ev in enumerate([-4.,0.,3.]):
        hd=profile['hd']
        d=np.array([np.interp(ev,hd[:,0],col) for col in hd[:,1:].T])
        target=np.array([np.interp(z,x,y) for z,x,y in zip(d,profile['grain_density'],profile['grain_rms'])])
        noise=chart_noise(np.broadcast_to(d,(1024,1024,3)),profile,5219+i)
        values=-np.log10(convolve(10**(-noise),a[...,None],mode='reflect')[10:-10,10:-10])
        measured=values.std((0,1))
        print(f'EV {ev:+.0f} | target',target,'| measured',measured,'| relative %',(measured/target-1)*100)
        np.testing.assert_allclose(measured,target,rtol=.035)

def reference(profile,filename):
    b=Path(filename).read_bytes()
    if hashlib.sha256(b).hexdigest()!=manifest['spektrafilm_kodak_vision3_500t.json']['sha256']:
        raise ValueError('Unknown Spektrafilm revision')
    data=json.loads(b)['data']
    for k,name in [('base_density','base'),('midscale_neutral_density','midscale_target')]:
        x=np.interp(profile['wavelength_nm'],data['wavelengths'],np.array(data[k],float))
        print('Spektrafilm comparison',k,'overlap count',np.isfinite(x).sum(),'MAE D',np.nanmean(abs(profile[name]-x)))
if __name__=='__main__':
    p=dict(np.load(ROOT/'public_5219.npz'))
    check(p)
    if len(sys.argv)>1:reference(p,sys.argv[1])
