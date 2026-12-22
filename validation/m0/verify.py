"""Recompute confidence intervals and reference values from the compact M0 records."""
import csv
from itertools import product
import numpy as np
from scipy.stats import t
from common import OUT, CASES, DENSITIES, MARGINS, absorption
from theory import covariance, step
from spatial import predict
from edge import X

ALL=set(product(range(6),DENSITIES))


def require(test,message):
    if not test:
        raise ValueError(message)


def read(name,keys,expected):
    with (OUT/(name+'.csv')).open() as f:
        rows=list(csv.DictReader(f))
    data={tuple(row[k] if k=='family' else float(row[k]) for k in keys):row for row in rows}
    require(len(rows)==len(data) and set(data)==expected, f'{name}: missing, duplicate or extra cases')
    return data


def vals(row,names):
    return np.array([float(row[key]) for key in names.split()])


def close(a,b):
    np.testing.assert_allclose(a,b,atol=2e-10,rtol=1e-9,equal_nan=False)


def check_moments():
    plan=read('pilot',['case','D'],ALL)
    data=read('moments',['case','D'],ALL)
    bounds=[]
    for (case,d),row in data.items():
        p=plan[case,d]
        j=DENSITIES.index(d)
        idx=4*case+j
        ph=vals(p,'density_hw variance_hw shift_hw')
        floor=[4096,8192,20000,120000][j]
        n=max(floor,int(np.ceil(2*(ph/MARGINS/.4).max()**2))*1024)
        seed=100000000+idx*10000000
        close(vals(p,'pilot_seed pilot_n main_seed main_n'),[20000000+idx*10000,2048,seed,n])
        close(vals(row,'seed n'),[seed,n])
        tau=CASES[int(case)][0]
        variance=10**(-2*d)*np.expm1(d*np.log(10)*absorption(tau,2)/absorption(tau,1))
        means=vals(row,'x y z')/n
        m,second,z=means
        cross=np.empty((3,3))
        ii=np.triu_indices(3)
        cross[ii]=vals(row,'xx xy xz yy yz zz')
        cross[ii[::-1]]=cross[ii]
        cov=(cross/n-np.outer(means,means))/(n-1)
        gradient=np.array([[-1/(m*np.log(10)),0.,0.],[-2*m/variance,1/variance,0.],
                           [-1/(m*np.log(10)),0.,1/(z*np.log(10))]])
        half=t.ppf(.975,n-1)*np.sqrt(np.diag(gradient@cov@gradient.T))
        errors=np.array([-np.log10(m)-d,(second-m*m)/variance-1,np.log10(z/m)])
        close(errors,vals(row,'density_error variance_error shift_error'))
        close(half,vals(row,'density_hw variance_hw shift_hw'))
        bounds.append(abs(errors)+half)
    worst=np.max(bounds,axis=0)
    require(np.all(worst<MARGINS),f'Unresolved moment bounds {worst}')
    print('24 conditions, density / variance fraction / grid bounds',worst)
    return data


def check_spatial():
    sizes={'radial':np.arange(16)/4,'point2':np.arange(8)/4,
           'box2':np.arange(8)/4,'aperture':[1,2,4,8,16]}
    keys=['case','family','lower_frequency_or_side']
    expected={(c,f,v) for c in range(6) for f,ls in sizes.items() for v in ls}
    first=read('spatial',keys,expected)
    repeat=read('confirmation',keys,{(1,'aperture',v) for v in sizes['aperture']})
    unresolved=[]
    for c in range(6):
        target=predict(covariance(c,64))
        coarse=predict(covariance(c,32))
        for family,levels in sizes.items():
            for i,v in enumerate(levels):
                key=(c,family,v)
                ref=target[family][i]
                change=abs(coarse[family][i]/ref-1)
                for series in ([first,repeat] if key in repeat else [first]):
                    row=series[key]
                    n=8192 if series is first else 32768
                    if series is repeat:
                        require(int(row['seed'])==500000000,'Unexpected replication seed')
                    close(vals(row,'predicted n quadrature_change'),[ref,n,change])
                    mean,sd=vals(row,'mean sd')
                    require(sd>0 and ref>0,'Invalid power or standard deviation')
                    err=mean/ref-1
                    hw=t.ppf(1-.025/len(levels),n-1)*sd/np.sqrt(n)/ref
                    close(vals(row,'relative_error halfwidth'),[err,hw])
                    limit=.02 if family=='aperture' else .05
                    if abs(err)+hw+change>=limit:
                        require(series is first and key in repeat and abs(err)-hw<limit,
                                f'Failed or unconfirmed spatial interval {key}')
                        unresolved.append(key)
    print('222 spatial checks and five independent confirmations. First-run inconclusive:',unresolved)


def check_step(moments):
    data=read('step',['case','x'],set(product(range(6),X)))
    bounds=[]
    differences=[]
    for c in range(6):
        target=step(c,X)
        changes=abs(target-step(c,X,32))
        ph=max(float(data[c,x]['pilot_hw']) for x in X)
        n=max(8192,int(np.ceil(8*(ph/.002)**2))*256)
        close(target[[0,4,8]],[.2,.6,1.])
        for x,ref,change in zip(X,target,changes):
            row=data[c,x]
            close(vals(row,'pilot_seed pilot_n seed n theory quadrature_change'),
                  [420000000+c,2048,420000100+c,n,ref,change])
            m,sd=vals(row,'mean_T sd_T')
            require(sd>0 and 0<m<1,'Invalid edge measurements')
            se=sd/(m*np.log(10)*np.sqrt(n))
            hw=t.ppf(1-.025/len(X),n-1)*se
            err=-np.log10(m)-ref
            close(vals(row,'density_error halfwidth'),[err,hw])
            bounds.append(abs(err)+hw+change)
            if abs(x)==2:
                other=moments[c,ref]
                k=int(other['n'])
                se2=float(other['density_hw'])/t.ppf(.975,k-1)
                # Independent plateau estimates, Welch approximation, 12 contrasts.
                df=(se**2+se2**2)**2/(se**4/(n-1)+se2**4/(k-1))
                diff=err-float(other['density_error'])
                differences.append(abs(diff)+t.ppf(1-.025/12,df)*np.hypot(se,se2))
    require(max(bounds)<.005 and max(differences)<.005,'Edge or backend mismatch')
    print('54 step positions and 12 independent plateau contrasts:',max(bounds),max(differences))


def check_replay():
    rows=read('replay',['case','D'],ALL)
    for (c,d),r in rows.items():
        close(vals(r,'seed n'),[600000000+1000*c+100*DENSITIES.index(d),8])
        require(len(r['serial'])==64 and r['serial']==r['parallel']==r['repeat'],'Thread mismatch')
        errors=vals(r,'max_pixel max_mean max_second max_shifted_mean')
        require(np.all((errors>=0)&(errors<=1e-12)),'NumPy parity')
    rows=read('seams',['case','phase'],set(product(range(6),[0.,.5])))
    for (c,_),r in rows.items():
        close(vals(r,'seed tiles changed'),[700000000+c,16,0])
        require(r['whole']==r['assembled'] and len(r['whole'])==64,'Tile seam')
        require(int(r['missing_halo_changed'])>0,'Insensitive control')
    print('192 paired fields, 12 full/tiled comparisons and negative controls verified')


if __name__=='__main__':
    check_spatial()
    check_replay()
    check_step(check_moments())
