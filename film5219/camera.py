"""A half-resolution, linear Bayer decoder for these Sony ILCE-7CM2 ARWs."""
import io, zipfile
from pathlib import Path
import numpy as np
from PIL import Image

ROOT=Path(__file__).parent
SCENES={'13':'Barn','17':'Sunflowers','18':'Gladiolus'}
def load(path,frame=None):
    import rawpy
    if frame:
        with zipfile.ZipFile(path) as z:
            name,=[n for n in z.namelist() if '/digital/frame'+frame+'-' in n and n.endswith('.ARW')]
            path=io.BytesIO(z.read(name))
    else:
        name=str(path)
        path=name  # rawpy expects a filename string for single-file inputs.
    with rawpy.imread(path) as r:
        if (r.color_desc!=b'RGBG' or not np.array_equal(r.raw_pattern,[[0,1],[3,2]])
                or r.raw_image_visible.shape!=(4688,7028)
                or not np.allclose(r.rgb_xyz_matrix[0],[.746,-.2365,-.0588],atol=.002)):
            raise ValueError('Only the tested Sony A7C II Bayer layout and calibration are supported')
        raw=r.raw_image_visible[8:4680,12:7020]
        planes=[]
        sat=[]
        for j,i in [(0,0),(0,1),(1,1),(1,0)]:
            v=raw[j::2,i::2]
            sat.append(v>=r.white_level)
            black=r.black_level_per_channel[r.raw_pattern[j,i]]
            planes.append((v.astype('f')-black)/(r.white_level-black))
        planes[1]=(planes[1]+planes[3])/2
        sat[1]|=sat[3]
        rgb=np.stack(planes[:3],-1)
        wb=np.array(r.camera_whitebalance[:3],float)
        rgb*=wb/wb[1]
        rot={0:0,3:2,5:1,6:-1}[r.sizes.flip]
        # D65 XYZ-to-camera matrix from LibRaw. Normalize white in camera space.
        to_cam=r.rgb_xyz_matrix[:3]@np.array([[.4124564,.3575761,.1804375],
            [.2126729,.7151522,.072175],[.0193339,.119192,.9503041]])
        inv=np.linalg.inv(to_cam/to_cam.sum(1,keepdims=True)).T
    return np.rot90(rgb,rot),np.rot90(np.stack(sat[:3],-1),rot),inv,Path(name).name

def resize(rgb,length):
    size=tuple(round(length*x/max(rgb.shape[:2])) for x in rgb.shape[:2][::-1])
    return np.stack([np.asarray(Image.fromarray(np.asarray(x,dtype='f')).resize(size,Image.Resampling.LANCZOS))
                     for x in rgb.transpose(2,0,1)],-1)
def projection(kelvin):
    if kelvin not in (3200,5500):raise ValueError('Use the 3200 or 5500 K fit')
    m=np.loadtxt(ROOT/'sources'/f'sony_matrix_{kelvin}.csv',delimiter=',')
    return m/m.sum(0)
def prepare(rgb,inv,length=3072,ev=0.,kelvin=5500):
    cam=resize(rgb,length).clip(min=0)
    ref=cam@inv
    white=np.percentile(ref@np.array([.2126,.7152,.0722]),99.8)
    gain=.95*2.**ev/max(white,1e-6)
    layers=cam@projection(kelvin)
    stats=dict(gain=float(gain),negative_projection_fraction=(layers<0).mean((0,1)).tolist())
    return ref*gain,(layers*gain/.18).clip(min=0),stats

def srgb(x):
    x=np.clip(x,0,1)
    return np.where(x<.0031308,12.92*x,1.055*x**(1/2.4)-.055)
def display(x):
    return Image.fromarray(np.rint(255*srgb(x)).astype('uint8'))
