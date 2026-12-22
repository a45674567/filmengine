"""Build the public 5219 research profile. No downloaded Python is executed."""
import ast, hashlib, json
from pathlib import Path
import numpy as np
from scipy.optimize import minimize,nnls
from scipy.ndimage import gaussian_filter1d

ROOT=Path(__file__).parent
SRC=ROOT/'sources'
manifest=json.loads((SRC/'manifest.json').read_text())
def read(name):
    b=(SRC/name).read_bytes()
    if hashlib.sha256(b).hexdigest()!=manifest[name]['sha256']:
        raise ValueError('Modified input '+name)
    return b
def owl(name):
    return json.loads(read('film-scan-calibration_'+name+'.json'))
def interpolate(x,u,v):
    u,v=np.array(u,float),np.array(v,float)
    ok=np.isfinite(u)&np.isfinite(v)
    return np.interp(x,u[ok],v[ok],left=np.nan,right=np.nan)
def at(x,d):
    return interpolate(x,list(d),list(d.values()))

def mtf_fit(pitch):
    m=owl('V3500T_mtf')['curves']
    f=np.arange(5,61,5)
    target=np.stack([interpolate(f,m[c]['cycles_per_mm'],m[c]['response_pct']) for c in 'RGB'],-1)/100
    bands=np.array([0.,3.,5.,8.,13.])
    x=np.arange(-100,101)
    point=(x==0).astype(float)
    kernels=np.stack([gaussian_filter1d(point,s/pitch) if s else point for s in bands],-1)
    basis=np.cos(2*np.pi*f[:,None]*x*pitch/1000)@kernels
    out=[]
    for col in target.T:
        fit=minimize(lambda w:np.sum((basis[1::2]@w-col[1::2])**2),np.ones(5)/5,
          method='SLSQP',bounds=[(0,1)]*5,constraints={'type':'eq','fun':lambda w:w.sum()-1},tol=1e-12)
        if not fit.success: raise RuntimeError(fit.message)
        out.append(fit.x)
    print('Held-out MTF RMSE',np.mean((basis[::2]@np.array(out).T-target[::2])**2)**.5)
    return bands,np.array(out)

def build():
    node=next(n for n in ast.walk(ast.parse(read('spectral_film_lut_kodak_5219.py'))) if isinstance(n,ast.Call))
    jan={k.arg:ast.literal_eval(k.value) for k in node.keywords}
    of=json.loads(read('OpenFilm_kodak-5219-type.json'))
    nm=np.arange(400.,701.,5.)
    s=owl('Vision3_500T_spectral_sensitivity')
    # Prefer the finer trace, then use Lohse within its own support.
    logs=np.stack([interpolate(nm,s['wavelength_nm'],s['log_sensitivity'][c])
                   for c in ('cyan','magenta','yellow')],-1)
    other=np.stack([at(nm,v) for v in jan['log_sensitivity']],-1)
    sens=np.nan_to_num(10**np.where(np.isfinite(logs),logs,other))
    print('Log sensitivity MAE on overlap',np.nanmean(abs(logs-other),0))
    h=owl('V3500T_datasheet_curves')['char_curves']
    u=np.asarray(h['log_exposure'])
    y=np.array([h['density'][c] for c in 'RGB'],float).T
    use=np.isfinite(y).all(1)
    y=np.maximum.accumulate(y[use],axis=0)
    ev=(u[use]-of['midGreyLogExposure'])/np.log10(2.)
    hd=np.c_[ev,y]
    mid=np.array([np.interp(0,ev,c) for c in y.T])
    d=owl('Vision3_500T_dye_density')
    def trace(section,k,alt):
        obj=d[section]
        row=interpolate(nm,obj['wavelength_nm'],obj[k])
        # The plotted curves begin around 402 nm. Fill the edge from a second trace.
        return np.where(np.isfinite(row),row,np.interp(nm,list(alt),list(alt.values())))
    basis=np.stack([trace('shared_full_curves',k,alt)
                     for k,alt in zip(('cyan','magenta','yellow'),jan['spectral_density'])],-1)
    base=trace('minimum_density','density',jan['d_min_sd'])
    ref=trace('midscale_neutral','density',jan['d_ref_sd'])
    amounts,_=nnls(basis,ref-base)
    mix=np.diag(amounts/(mid-y[0]))
    print('Neutral spectral fit RMS D',np.mean((base+basis@amounts-ref)**2)**.5,'dye scales',mix.diagonal())
    # Two digitizations of the same granularity plot. Average only on overlap.
    gx,gs=[],[]
    for i,c in enumerate(('red','green','blue')):
        x=np.linspace(.025,4.975,601)
        dn=at(x,jan['rms_density'][i])
        rms=at(x,jan['rms_curve'][i])
        du,ix=np.unique(np.maximum.accumulate(dn),return_index=True)
        grid=np.linspace(du.min(),du.max(),256)
        a=np.interp(grid,du,rms[ix])
        b=interpolate(grid,*np.asarray(of['granularity'][c]).T)
        print(c,'48 um trace MAE',np.nanmean(abs(a-b)))
        gx.append(grid)
        gs.append(np.where(np.isfinite(b),(a+b)/2,a))
    bands,weights=mtf_fit(8.)
    p=dict(wavelength_nm=nm,sensitivity=sens,hd=hd,base=base,dye_basis=basis,mix=mix,
           midscale_target=ref,weights=weights,bands_um=bands,pitch_um=8.,mtf_pitch_um=8.,
           scanner=np.exp(-.5*((nm[:,None]-[670,540,450])/[22,18,20])**2),
           scanner_sigma_um=6.,grain_density=np.array(gx),grain_rms=np.array(gs),
           grain_sigma_um=5.,aperture_um=float(of['granularity']['apertureUm']),
           generation='unspecified',provenance='5219 ECN-2 published curves, proxy scanner, assumed texture shape')
    if not all(np.isfinite(v).all() for v in p.values() if not isinstance(v,str)):raise ValueError('Nonfinite profile')
    return p
if __name__=='__main__':
    np.savez_compressed(ROOT/'public_5219.npz',**build())
