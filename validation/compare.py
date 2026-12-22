"""CML diagnostics. Every measurement stays in delivered 10-bit code units."""
from data import read
import csv,numpy as np
def frame(name):
    b=read(name+'.dpx')
    assert b[:4]==b'SDPX' and b[800:808]==bytes.fromhex('3201020a00010000')
    assert int.from_bytes(b[768:770],'big')==0
    width,height=np.frombuffer(b,offset=772,count=2,dtype='>u4')
    assert (width,height)==(1920,1080)
    offset=int.from_bytes(b[808:812],'big')
    assert offset==int.from_bytes(b[4:8],'big')==8192
    v=np.frombuffer(b,offset=offset,count=1920*1080,dtype='>u4').reshape(1080,1920)
    return np.stack([(v>>k)&1023 for k in (22,12,2)],-1).astype(float)
def texture(a):
    hh=(a[::2,::2]+a[1::2,1::2]-a[::2,1::2]-a[1::2,::2])/2
    return np.std(hh,axis=(0,1),ddof=1)
# Centers in a quarter-size preview, measured separately in each chart.
charts={'5219-scanity00086552':(49,150,50,110),
        'alexa-prores00086793':(42,146,50,111),
        'epic-3-100087051':(25,136,49,115)}
rows=[]
def measure(name,a,x,y,w,h):
    crop=a[y:y+h,x:x+w]
    rows.append([name,x,y,w,h,*crop.mean((0,1)),*texture(crop),((crop==0)|(crop==1023)).mean()])
def run():
    patches=[]
    for name,(x0,x1,y0,y1) in charts.items():
        a=frame(name)
        measure(name,a,700,160,160,192)
        p=[]
        for y in np.rint(4*np.linspace(y0,y1,4)).astype(int):
            for x in np.rint(4*np.linspace(x0,x1,6)).astype(int):
                p.append(a[y-16:y+16,x-16:x+16].mean((0,1)))
        patches.append(np.stack(p))
    target=patches[0]
    assert all(np.all(np.diff(p[-6:].mean(1))<0) for p in patches)
    # Baseline trained exclusively on row 4. Report on rows 1 through 3.
    for name,x in zip(list(charts)[1:],patches[1:]):
        pred=np.stack([np.polyval(np.polyfit(channel[-6:],y[-6:],1),channel[:18])
                       for channel,y in zip(x.T,target.T)],-1)
        for label,out in [('as delivered',x[:18]),('neutral affine',pred)]:
            print(name,label,'18-patch mean absolute code difference',round(np.abs(out-target[:18]).mean(),3))
    # Lower forehead on each pose, apart from eyebrows and hair.
    for i,(x,y) in enumerate([(228,64),(239,76),(228,64),(239,76),(233,67),(233,67)],1):
        name='skin-'+str(i)
        measure(name,frame(name),4*x-48,4*y-20,96,40)
    with open('texture.csv','w') as f:
        w=csv.writer(f)
        w.writerow('frame x y width height mean_R mean_G mean_B HH_R HH_G HH_B endpoint_fraction'.split())
        w.writerows(rows)
    for line in rows:print(line[0],np.round(line[5:],3))
if __name__=='__main__':run()
