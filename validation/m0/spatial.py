"""Power, folded spectra and aperture variance with simultaneous intervals."""
import csv
import numpy as np
from scipy.stats import t
from common import CACHE,OUT,CASES,SIZE
from theory import covariance


def bands(n):
    f=np.fft.fftfreq(n,d=16/n)
    radius=np.hypot(f[:,None],f)
    return [(radius>0)&(radius>=k/4)&(radius<(k+1)/4) for k in range(n//8)]


def radial(power):
    return np.stack([power[...,mask].mean(-1) for mask in bands(power.shape[-1])],-1)


def predict(cov):
    power=np.fft.fft2(cov).real/64
    if np.min(power)<=0:
        raise ValueError('Nonpositive spectrum')
    result={'radial':radial(power)}
    # Decimation folds all four Nyquist zones. A 2x2 average has a
    # separable cosine-squared power response before folding.
    b=np.cos(np.pi*np.fft.fftfreq(SIZE))**2
    for name,filtered in [('point2',power),('box2',power*b[:,None]*b)]:
        folded=filtered.reshape(2,64,2,64).sum((0,2))
        result[name]=radial(folded)
    vals=[]
    for side in (1,2,4,8,16):
        weight=np.maximum(0,side-abs(np.fft.fftfreq(SIZE)*SIZE))/side**2
        vals.append(weight@cov@weight)
    result['aperture']=np.array(vals)
    return result


def measure(x):
    def spectrum(samples):
        n=samples.shape[-1]
        fft=np.fft.fft2(samples,norm='ortho')
        power=abs(fft)**2
        np.testing.assert_allclose(power.mean((1,2)),(samples**2).mean((1,2)),rtol=2e-13)
        return radial(power)*(16/n)**2
    out={'radial':spectrum(x),'point2':spectrum(x[:,::2,::2])}
    vals=[]
    for side in (1,2,4,8,16):
        blocks=x.reshape(len(x),128//side,side,128//side,side).mean((2,4))
        vals.append((blocks**2).mean((1,2)))
        if side==2:
            out['box2']=spectrum(blocks)
    out['aperture']=np.stack(vals,-1)
    return out


def main():
    with (OUT/'spatial.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case family lower_frequency_or_side n predicted mean sd relative_error halfwidth quadrature_change'.split())
        for c in range(len(CASES)):
            ref=predict(covariance(c,64))
            low=predict(covariance(c,32))
            tiles=np.load(CACHE/f'maps{c}.npy',mmap_mode='r')
            values=[measure(tiles[i:i+64]-.1) for i in range(0,len(tiles),64)]
            for name,target in ref.items():
                data=np.concatenate([v[name] for v in values])
                mean=data.mean(0)
                sd=data.std(0,ddof=1)
                change=abs(low[name]/target-1)
                hw=t.ppf(1-.025/len(target),len(data)-1)*sd/np.sqrt(len(data))/target
                error=mean/target-1
                print(c,name,'max bound',max(abs(error)+hw+change),'quadrature',max(change),flush=True)
                for k in range(len(target)):
                    w.writerow([c,name,2**k if name=='aperture' else k/4,len(data),
                                target[k],mean[k],sd[k],error[k],hw[k],change[k]])
            f.flush()

if __name__=='__main__':
    main()
