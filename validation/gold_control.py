"""Separate ingestion test for the CC BY-SA Gold 200 release. Never fits 5219."""
import rawpy,zipfile,io,sys,csv,hashlib
from pathlib import Path
import numpy as np
from data import manifest
def main(path):
    with open(path,'rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==manifest['gold.zip']['sha256']
    archive=zipfile.ZipFile(path)
    files=[p for p in archive.namelist() if p.lower().endswith('.arw')]
    assert len(files)==15
    def load(key):
        name,=[p for p in files if key in p]
        with rawpy.imread(io.BytesIO(archive.read(name))) as r:
            assert r.color_desc==b'RGBG' and np.array_equal(r.raw_pattern,[[0,1],[3,2]])
            assert r.raw_image_visible.shape==(4688,7028)
            raw=r.raw_image_visible
            out=[]
            clip=[]
            for j,i in [(0,0),(0,1),(1,1),(1,0)]:
                v=raw[j::2,i::2]
                clip.append((v>=r.white_level).mean())
                out.append(v.astype('f')-r.black_level_per_channel[r.raw_pattern[j,i]])
            out[1]=(out[1]+out[3])/2
            clip[1]=(clip[1]+clip[3])/2
        return Path(name).name,out[:3],clip[:3]
    rows=[]
    for frame,num in [(13,2715),(17,2735),(18,2736)]:
        name,planes,clips=load(f'UPS0{num}')
        for i,c in enumerate('RGB'):
            rows.append([frame,'digital',name,c,clips[i],'','',np.median(planes[i])])
    for i,led in enumerate(['red','green','blue']):
        name,planes,clips=load('clear-base-'+led)
        flat=planes[i]
        med=np.median(flat)
        rows.append(['all','flat',name,led,clips[i],'','',med])
        shape=flat/med
        for frame in [13,17,18]:
            name,planes,clips=load(f'frame{frame}-{led}')
            # Exposure-independent shape correction. Reject near-black flat pixels.
            corr=planes[i]/np.where(shape>.1,shape,np.nan)
            # Estimate each clear border from the upper plateau of column medians.
            cols=np.nanmedian(corr[250:-250],axis=0)
            left,right=[np.percentile(v,90) for v in [cols[6:145],cols[-145:-6]]]
            ref=(left+right)/2
            center=corr[250:-250,250:-250]
            d=-np.log10(np.nanmedian(center)/ref)
            print(frame,led,'border DN',round(left),round(right),'median effective D',round(d,4),'clip%',round(clips[i]*100,4))
            rows.append([frame,'negative',name,led,clips[i],left,right,d])
    with open('gold_control.csv','w') as f:
        w=csv.writer(f)
        w.writerow('frame kind file channel saturated_fraction left_DN right_DN median_DN_or_negative_D'.split())
        w.writerows(rows)
if __name__=='__main__':main(sys.argv[1] if len(sys.argv)>1 else 'cache/gold.zip')
