"""Minimal trace access for reconstructing the published Sony projection."""
import ast
import numpy as np
from data import get,read
node=next(x for x in ast.walk(ast.parse(read('spectral_film_lut_kodak_5219.py'))) if isinstance(x,ast.Call))
jan={item.arg:ast.literal_eval(item.value) for item in node.keywords}
sens=get('film-scan-calibration_Vision3_500T_spectral_sensitivity.json')
def interp(x,xp,yp):
    xp,yp=np.asarray(xp,float),np.asarray(yp,float)
    ok=np.isfinite(yp)
    return np.interp(x,xp[ok],yp[ok],left=np.nan,right=np.nan)
def table(x,d):
    return np.stack([interp(x,list(v),list(v.values())) for v in d],-1)
def film_sens(nm):
    return np.stack([interp(nm,sens['wavelength_nm'],sens['log_sensitivity'][c]) for c in ('cyan','magenta','yellow')],-1)
