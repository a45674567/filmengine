"""Test printed-curve transcription and build an optional spatial benchmark."""
import ast, csv
import numpy as np
from scipy.ndimage import gaussian_filter1d,gaussian_filter
from scipy.optimize import minimize
from data import read,get
from prototype import engine

# Read literal data only. No third-party module is executed.
node=next(x for x in ast.walk(ast.parse(read('spectral_film_lut_kodak_5219.py'))) if isinstance(x,ast.Call))
jan={item.arg:ast.literal_eval(item.value) for item in node.keywords}
owl=get('film-scan-calibration_V3500T_mtf.json')['curves']
sens=get('film-scan-calibration_Vision3_500T_spectral_sensitivity.json')
char=get('film-scan-calibration_V3500T_datasheet_curves.json')['char_curves']
def interp(x,xp,yp):
    xp,yp=np.asarray(xp,float),np.asarray(yp,float)
    ok=np.isfinite(yp)
    assert (np.diff(xp[ok])>0).all()
    return np.interp(x,xp[ok],yp[ok],left=np.nan,right=np.nan)
def table(x,d):
    return np.stack([interp(x,list(v),list(v.values())) for v in d],-1)
def film_sens(nm):
    return np.stack([interp(nm,sens['wavelength_nm'],sens['log_sensitivity'][c]) for c in ('cyan','magenta','yellow')],-1)
def sheet_mtf(f):
    return np.stack([interp(f,owl[c]['cycles_per_mm'],owl[c]['response_pct']) for c in 'RGB'],-1)/100
def tf(freq,sigmas,pitch):
    x=np.arange(-100,101)
    basis=np.stack([gaussian_filter1d((x==0).astype(float),s/pitch) if s else (x==0) for s in sigmas],-1)
    return np.cos(2*np.pi*freq[:,None]*x*pitch/1000)@basis
def fit_mtf():
    p=dict(np.load('prototype/example_profile.npz'))
    pitch=float(p['pitch_um'])
    f=np.arange(5,61,5)
    train=f%10==0
    target=sheet_mtf(f)
    old=tf(f,engine.BANDS,pitch)@p['weights'].T
    choices=np.array([0.,3.,5.,8.,13.])
    basis=tf(f,choices,pitch)
    weights=[]
    for curve in target.T:
        fit=minimize(lambda w:np.sum((basis[train]@w-curve[train])**2),np.ones(5)/5,method='SLSQP',
          constraints={'type':'eq','fun':lambda w:w.sum()-1},bounds=[(0,1)]*5,tol=1e-12)
        assert fit.success
        weights.append(fit.x)
    new=basis@np.array(weights).T
    np.savez('mtf_candidate.npz',sigmas_um=choices,weights=weights,pitch_um=pitch)
    np.savetxt('mtf.csv',np.c_[f,train,target,old,new],delimiter=',',fmt='%.7g',
               header='cycles_mm,train,sheet_R,sheet_G,sheet_B,orig_R,orig_G,orig_B,candidate_R,candidate_G,candidate_B',comments='')
    for name,v in [('original',old),('candidate',new)]:
        e=v[~train]-target[~train]
        print('MTF',name,'interleaved RMSE total and RGB',np.sqrt((e**2).mean()),np.sqrt((e**2).mean(0)))
    print('MTF 60 sheet, original, candidate',target[-1],old[-1],new[-1])
    other=table(f,jan['mtf'])
    print('Lohse MTF vs Owl RMSE direct, reversed',*[np.sqrt(np.mean((v-target)**2)) for v in (other,other[:,::-1])])
def candidate_render(layers,profile,**kwargs):
    """Same pipeline with only the layer blur replaced. Input is linear relative RGB layer exposure."""
    a=np.asarray(layers,float)
    p=dict(profile)
    k=np.load('mtf_candidate.npz')
    if a.ndim!=3 or a.shape[-1]!=3 or not np.isfinite(a).all() or a.min()<0 or float(p['pitch_um'])!=float(k['pitch_um']):
        raise ValueError('Require 8 um pitch and nonnegative linear layer exposures')
    filtered=sum(gaussian_filter(a,(s/float(k['pitch_um']),)*2+(0,),mode='reflect')*w
                 for s,w in zip(k['sigmas_um'],k['weights'].T) if w.any())
    p['weights']=np.tile([1.,0,0,0],(3,1))
    return engine.render(filtered,p,**kwargs)
def main():
    fit_mtf()
    nm=engine.NM
    for name,curves in [('Owl',film_sens(nm)),('Lohse',table(nm,jan['log_sensitivity']))]:
        diff=np.abs(curves-engine.DATA[:,1:4])
        print(name,'log sensitivity overlap count, MAE, max',np.isfinite(diff).sum(0),np.nanmean(diff,0),np.nanmax(diff,0))
    hd=engine.HD[1:-1]
    for zero in (-1.5,char['camera_stops_zero_logH']):
        logH=zero+np.log10(2)*hd[:,0]
        y=np.stack([interp(logH,char['log_exposure'],char['density'][c]) for c in 'RGB'],-1)
        print('H&D zero',zero,'MAE RGB and max',abs(y-hd[:,1:]).mean(0),abs(y-hd[:,1:]).max())
    # Granularity chart has its own relative exposure scale and aperture.
    x=np.arange(.25,4.76,.25)
    ref=np.c_[x,table(x,jan['rms_density']),table(x,jan['rms_curve'])]
    assert np.isfinite(ref).all()
    np.savetxt('granularity.csv',ref,delimiter=',',fmt='%.7g',comments='',header='chart_log_relative_E,D_R,D_G,D_B,sigma_D_R,sigma_D_G,sigma_D_B')
    print('48um chart at 2.5',ref[9])
    p=dict(np.load('prototype/example_profile.npz'))
    a=np.ones((64,64,3))
    assert np.allclose(candidate_render(a,p,grain=False),engine.render(a,p,grain=False))
    a[32,32]=9
    assert not np.allclose(candidate_render(a,p,grain=False),engine.render(a,p,grain=False))
if __name__=='__main__':main()
