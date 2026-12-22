"""Offline regression tests for the bundled measurements. Run with assertions enabled."""
import csv
import numpy as np
from scipy.stats import t
from scipy.integrate import quad
from audit import cloud
from data import read,manifest
from sheets import candidate_render
for name,item in manifest.items():
    if item['group']=='included':read(name)
def rows(stem):
    return np.loadtxt(stem+'.csv',delimiter=',',skiprows=1)
tiles=rows('tiles')
assert len(tiles)==len(np.unique(tiles[:,1]))==265500
ratio=quad(lambda u:cloud(u)**2,0,1)[0]/quad(cloud,0,1)[0]
for d,n in zip([.2,1.,2.,3.],[2000,6500,32000,225000]):
    x,y,z=tiles[tiles[:,0]==d,2:].T
    assert len(x)==n
    m=x.mean()
    v=10**(-2*d)*np.expm1(np.log(10)*d*ratio)
    def hw(vals):
        return t.ppf(.975,n-1)*vals.std(ddof=1)/np.sqrt(n)
    assert abs(-np.log10(m)-d)+hw(x/m)/np.log(10)<.005
    assert abs(np.log10(m/z.mean()))+hw(x/m-z/z.mean())/np.log(10)<.002
    assert abs((y.mean()-m*m)/v-1)+hw(y-2*m*x)/v<.02
for key,n,margin in [('spectrum',16,5),('aperture',5,2)]:
    r=rows(key)
    assert len(r)==n and np.all(abs(r[:,-2])+r[:,-1]<margin)
m=rows('mtf')
v=m[m[:,1]==0]
assert len(v)==6
loss=lambda a: np.mean((a-v[:,2:5])**2)**.5
assert loss(v[:,8:11])<.064<loss(v[:,5:8])
k=np.load('mtf_candidate.npz')
assert np.all(k['weights']>=0) and np.allclose(k['weights'].sum(1),1)
p=dict(np.load('prototype/example_profile.npz'))
assert np.isfinite(candidate_render(np.ones((64,64,3)),p)).all()
for name,n in [('gold_control',21),('texture',9),('transfer',12),('granularity',19)]:
    with open(name+'.csv') as f:assert len(list(csv.DictReader(f)))==n
print('Verified input hashes, 265500 trials, all spectrum and aperture intervals, spatial fit, and summary row counts.')
