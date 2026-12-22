"""Independent, fixed-size replication of the case 1 aperture family."""
import csv
import numpy as np
from scipy.stats import t
from common import run, OUT
from theory import covariance
from spatial import predict

SEED=500000000
N=32768

def main():
    sides=(1,2,4,8,16)
    target=predict(covariance(1,64))['aperture']
    change=abs(predict(covariance(1,32))['aperture']/target-1)
    rows=[]
    for k in range(0,N,256):
        _,tiles=run(1,1.,SEED+k,256,256)
        x=tiles-.1
        rows.append(np.stack([(x.reshape(256,128//s,s,128//s,s).mean((2,4))**2).mean((1,2))
                              for s in sides],-1))
    data=np.concatenate(rows)
    mean=data.mean(0)
    sd=data.std(0,ddof=1)
    hw=t.ppf(1-.025/5,N-1)*sd/np.sqrt(N)/target
    err=mean/target-1
    with (OUT/'confirmation.csv').open('w') as f:
        w=csv.writer(f,lineterminator='\n')
        w.writerow('case family lower_frequency_or_side n predicted mean sd relative_error halfwidth quadrature_change seed'.split())
        for i,s in enumerate(sides):
            w.writerow([1,'aperture',s,N,target[i],mean[i],sd[i],err[i],hw[i],change[i],SEED])
    print('Independent aperture bounds',abs(err)+hw+change)

if __name__=='__main__':
    main()
