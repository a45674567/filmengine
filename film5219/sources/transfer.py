"""Comparison of camera-to-film projection models, with measured spectra and simulated exposures."""
import csv,numpy as np
from data import get
from ref_traces import film_sens,table,jan
nm=np.arange(400.,701.,5.)
def reflectances(key):
    rows=get('data_standards_reflectance_'+key+'.json')
    return np.array([np.interp(nm,row['wl_start']+np.arange(len(row['values']))*row['wl_step'],row['values'])
        for row in rows.values()])
def response(spd,sens):
    q=spd[:,None]*sens
    q[[0,-1]]*=.5
    return q/q.sum(0)
def light(k):
    return nm**-5/np.expm1(1.4387769e7/(k*nm))
def rp(x):
    r,g,b=x.T
    return np.column_stack((x,np.sqrt(r*g),np.sqrt(g*b),np.sqrt(b*r)))
def main():
    sony=get('data_cameras_Sony_ILCE-7CM2_ssf.json')
    ssf=np.stack([np.interp(nm,sony['ssf_bands'],sony[k+'_ssf']) for k in ('red','green','blue')],-1)
    train=reflectances('munsell_matt')
    test=reflectances('nist_skin')
    print('Munsell training',len(train),'NIST testing',len(test))
    out=[]
    for source,logs in [('Owl',film_sens(nm)),('Lohse',table(nm,jan['log_sensitivity']))]:
        fs=np.nan_to_num(10**logs)
        for k in (3200,5500):
            ill=light(k)
            cam=response(ill,ssf)
            film=response(ill,fs)
            x=train@cam
            y=train@film
            u=test@cam
            v=test@film
            for label,fn in [('white_only',None),('matrix',lambda x:x),('root_polynomial',rp)]:
                if fn is None:pred=u
                else:
                    coef=np.linalg.lstsq(fn(x),y,rcond=None)[0]
                    pred=fn(u)@coef
                    if source=='Owl':
                        np.savetxt(f'sony_{label}_{k}.csv',coef,delimiter=',',fmt='%.10g')
                assert np.all(pred>0) and np.all(v>0)
                ae=abs(np.log2(pred/v))
                row=[source,k,label,*ae.mean(0),ae.mean(),np.percentile(ae.max(1),95),ae.max()]
                print(source,k,label,np.round(row[3:],5))
                out.append(row)
    with open('transfer.csv','w') as f:
        w=csv.writer(f)
        w.writerow('source kelvin method MAE_R_EV MAE_G_EV MAE_B_EV MAE_all_EV P95_subject_worst_EV maximum_EV'.split())
        w.writerows(out)
if __name__=='__main__':main()
