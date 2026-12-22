import numpy as np
from scipy.stats import t
from audit import cloud
from scipy.integrate import quad
area=quad(cloud,0,1)[0]
ratio=quad(lambda u:cloud(u)**2,0,1)[0]/area
data=np.loadtxt('tiles.csv',delimiter=',',skiprows=1)
print("D   n  density error ±95%    half-shift difference ±95%     variance relative error % ±95%")
for d in np.unique(data[:,0]):
    x,y,z=data[data[:,0]==d,2:].T
    m=x.mean()
    n=len(x)
    def hw(influence):
        return t.ppf(.975,n-1)*np.std(influence,ddof=1)/np.sqrt(n)
    v=10**(-2*d)*np.expm1(np.log(10)*d*ratio)
    print(f"{d:.1f} {n:5d}  {-np.log10(m)-d:+.6f} ±{hw(x/m)/np.log(10):.6f}       {np.log10(m/z.mean()):+.7f} ±{hw(x/m-z/z.mean())/np.log(10):.7f}       {100*((y.mean()-m*m)/v-1):+.3f} ±{100*hw(y-2*m*x)/v:.3f}")
