"""Reproduce the before/after wedge and compare the three actual camera results."""
import csv, json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from camera import srgb, SCENES
from develop import profiles, viewer, positive, gamut, render

def ramp(ps,v):
    # Independent of the 257 levels used to construct the correction.
    stops=np.linspace(0.,5.,501)
    scans=np.array([render(np.full((1,1,3),2.**ev),ps['public'],grain=False)[0,0] for ev in stops])[:,None,:]
    before,after=[255*srgb(gamut(positive(scans,'public',v,legacy=legacy)))[:,0] for legacy in (True,False)]
    return stops,before,after

def run(root,previous=None):
    from camera import projection
    ps=profiles()
    settings=json.loads((root/'18/settings.json').read_text())
    inv=projection(settings['kelvin'])@np.array(settings['rgb_matrix'])
    for k in [3200,5500]:
        v=viewer(ps,inv,k)
        stops,a,b=ramp(ps,v)
        np.savetxt(root/f'wedge_{k}.csv',np.c_[stops,a,b],delimiter=',',fmt='%.7f',
                   header='EV,R_before,G_before,B_before,R_after,G_after,B_after',comments='')
        print(k,'K max neutral RGB spread in 8-bit units',np.ptp(a,axis=1).max(),np.ptp(b,axis=1).max())
        print('+2 EV',a[200],b[200])
        assert np.ptp(b,axis=1).max()<.04
        assert np.all(np.diff(b,axis=0)>=-1.e-7)
    areas={'13':(1980,80,2400,280),'17':(945,690,1320,840),'18':(1500,950,1990,1080)}
    with (root/'regions.csv').open('w') as f:
        writer=csv.writer(f)
        writer.writerow(['frame','x0','y0','x1','y1','render','R','G','B','mean_8bit_Yprime'])
        for n in SCENES:
            if previous:
                for new,old in [('raw.png','raw.png'),('public_before.png','public.png'),('original.png','original.png')]:
                    with Image.open(root/n/new) as x, Image.open(previous/n/old) as y:
                        assert np.array_equal(np.asarray(x),np.asarray(y)), (n,new)
                assert np.array_equal(np.load(root/n/'public_negative.npy',mmap_mode='r'),
                                      np.load(previous/n/'public_negative.npy',mmap_mode='r'))
                print(n,'matched archived RAW view, original, before and linear public negative')
            for key in ['raw','public_before','public']:
                with Image.open(root/n/(key+'.png')) as img:
                    mean=np.asarray(img.crop(areas[n])).mean((0,1))
                yp=mean@[.2126,.7152,.0722]
                print(n,key,np.round(mean,2),'Yprime',round(yp,2))
                writer.writerow([n,*areas[n],key,*mean,yp])
if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]) if len(sys.argv)>2 else None)
