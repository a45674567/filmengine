"""Build a clearly synthetic scanner dataset and exercise the fit and render path."""
import numpy as np
from scipy.ndimage import gaussian_filter
from engine import TUNGSTEN, PROXY, HD, spatial, fit_impulse, fit_grain, render

def inputs(seed=699):
    rng=np.random.default_rng(seed)
    weights=np.array([[.62,.31,.05,.02],[.65,.32,.025,.005],[.63,.35,.018,.002]])
    point=np.zeros((161,161,3))
    point[80,80]=1
    psf=spatial(point,weights,8)
    pairs=[]
    for d,scale in [(.3,.012),(.8,.019),(1.3,.023),(1.9,.015)]:
        latent=gaussian_filter(rng.normal(size=(256,256,3)),(.85,.85,0))
        latent=latent/latent.std((0,1))@np.array([[1,.42,.14],[.2,1,.23],[.12,.24,1]])
        flat=10**(-d-latent*scale)
        pairs.append(flat+1e-5*rng.normal(size=(2,*flat.shape)))
    return dict(psf=psf,flat_pairs=np.array(pairs),pitch_um=8.,
                scanner_sigma_um=6.,scanner=PROXY,mix=np.eye(3),hd=HD,
                generation='AHU',provenance='synthetic fixture with approximate Kodak H&D')

def calibrate(m):
    return dict(weights=fit_impulse(m['psf'],m['pitch_um']),
                **{k:m[k] for k in ('pitch_um','scanner_sigma_um','scanner','mix',
                                      'hd','generation','provenance')},
                **fit_grain(m['flat_pairs']))

def demo():
    from matplotlib import pyplot as plt
    from matplotlib.ticker import MaxNLocator
    m=inputs()
    p=calibrate(m)
    np.savez_compressed('example_profile.npz',**p)
    steps=np.linspace(-8,8,321)
    wedge=np.broadcast_to((2**steps[:,None])*TUNGSTEN,(16,321,31))
    y=render(wedge,p,grain=False)
    z=render(np.ones((512,512,3)),p,seed=506)
    corr=np.corrcoef(-np.log10(z.reshape(-1,3)).T)
    print('Recovered PSF weights\n',p['weights'],'\nScan density correlations\n',corr)
    fig,axs=plt.subplots(1,3,figsize=(12,4.25))
    fig.subplots_adjust(top=.72,bottom=.22,left=.063,right=.98,wspace=.34)
    fig.text(.018,.91,'5219   /   Negative scan prototype',fontsize=17,weight='bold',color='#102939')
    fig.text(.018,.83,'Approximate Kodak sensitometry   •   Synthetic spatial kernels, scanner and grain   •   8 µm sample pitch',fontsize=10,color='#415565')
    colors=['#c9412e','#078169','#2069ae']
    for j,c in enumerate(colors):
        axs[0].plot(HD[:,0],HD[:,1+j],color=c,lw=2)
        axs[1].semilogy(np.arange(58)*8,m['psf'][80,80:138,j],color=c,lw=2)
        axs[2].plot(steps,-np.log10(y[8,:,j]),color=c,lw=2)
    for ax,title,xlab in zip(axs,['01   Published H&D traces','02   Test impulse response','03   Predicted scan density'],
                                ['Camera stops','Distance from center (µm)','Camera stops']):
        ax.set_title(title,loc='left',fontsize=11,color='#102939',weight='bold',pad=12)
        ax.set_xlabel(xlab,fontsize=9)
        ax.xaxis.set_major_locator(MaxNLocator(5))
        ax.tick_params(labelsize=8)
        ax.spines[['top','right']].set_visible(False)
        ax.grid(alpha=.15)
    axs[1].set_ylim(1e-10,1)
    fig.text(.018,.04,'Curves show red, green and blue channels. The scan simulation uses approximate dye amounts and an illustrative lamp and sensor response.',fontsize=8,color='#415565')
    fig.savefig('diagnostics.png',dpi=155)
if __name__=='__main__':
    demo()
