"""Existence examples using a synthetic camera and approximate Kodak sensitivities.
Independent extreme pairs for each channel. No natural-scene probability model.
"""
import numpy as np
from scipy.optimize import linprog
from engine import NM, SENS, QUAD

camera=np.exp(-.5*((NM[:,None]-[605,540,460])/[42,34,30])**2)
print("Temperature K,maximum 10 nm reflectance step,channel,max camera residual,range in stops")
for temp in (3200,5500):
    light=QUAD*NM**-5/np.expm1(1.4387769e7/(NM*temp))
    def weighted(a):
        p=a*light[:,None]
        return (p/p.sum(0)).T
    C=weighted(camera)
    F=weighted(SENS)
    for step in (.03,1.):
        diff=np.diff(np.eye(len(NM)),axis=0)
        for name,f in zip('RGB',F):
            def solve(c):
                sol=linprog(c,A_eq=C,b_eq=np.full(3,.18),A_ub=np.vstack((diff,-diff)),
                            b_ub=np.full(2*len(diff),step),bounds=(0,1),method='highs')
                assert sol.success
                return sol.x
            a,b=solve(f),solve(-f)
            print(f'{temp},{step},{name},{np.abs(C@(a-b)).max():.3g},{np.log2((f@b)/(f@a)):.4f}')
