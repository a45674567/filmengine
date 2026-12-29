"""Develop a supported Sony A7C II ARW through both negative profiles."""
import argparse, json
from pathlib import Path
import numpy as np
from camera import ROOT,SCENES,load,prepare,projection,display
from engine import render, ScannerLUT

def profiles():
    return {key:dict(np.load(ROOT/file)) for key,file in
            [('original','example_profile.npz'),('public','public_5219.npz')]}
def neutral_curve(profile,anchor,trans,to_rgb):
    """Measure the public profile's neutral axis before the display shoulder.

    Use a luminance-weighted log level as the lookup coordinate. The residual
    has zero weighted mean, so subtracting it preserves this level. Probe flat
    fields separately to exclude mixing between neighboring wedge samples.
    """
    weights=to_rgb@np.array([.2126,.7152,.0722])
    weights/=weights.sum()
    ev=np.linspace(0.,profile['hd'][-1,0],257)
    dens=np.stack([-np.log10(render(np.full((1,1,3),2.**e),profile,grain=False)[0,0])
                   for e in ev])
    loge=(dens-anchor)@trans
    level=loge@weights
    if not np.isfinite(loge).all() or np.any(np.diff(level)<=0):
        raise ValueError('Non-monotone highlight axis')
    return weights,level,loge-level[:,None]

def viewer(ps,inv,kelvin):
    return layer_viewer(ps,np.linalg.inv(projection(kelvin))@inv)

def layer_viewer(ps,to_rgb):
    """Build the same viewer with a supplied layer-to-linear-RGB matrix."""
    # Neutral balance each negative on the same known zero-stop exposure.
    # One shared local density-to-log-exposure matrix for both versions.
    anchors={}
    slopes=[]
    for key,p in ps.items():
        def d(x):
            return -np.log10(render((10.**x)[None,None,:],p,grain=False)[0,0])
        anchors[key]=d(np.zeros(3))
        slopes.append(np.stack([(d(x)-d(-x))/.2 for x in np.eye(3)*.1]))
    trans=np.linalg.inv(np.mean(slopes,axis=0))
    curves={}
    if 'public' in ps:
        curves['public']=neutral_curve(ps['public'],anchors['public'],trans,to_rgb)
    return anchors,trans,to_rgb,curves

def positive(scan,key,view,*,legacy=False):
    anchors,trans,to_rgb=view[:3]
    loge=(-np.log10(np.maximum(scan,1e-8))-anchors[key])@trans
    if not legacy and len(view)>3 and key in view[3]:
        weights,levels,offset=view[3][key]
        level=loge@weights
        for j in range(3):
            loge[...,j]-=np.interp(level,levels,offset[:,j],left=0.)
    x=.18*10**np.clip(loge,-6,4)
    # A soft viewing shoulder above diffuse midtones.
    x=np.where(x>.55,.55+.45*(1-np.exp(-np.maximum(x-.55,0)/.45)),x)
    return x@to_rgb

def gamut(x):
    """Contract out-of-gamut RGB toward neutral at its own display luminance."""
    lum=(x@np.array([.2126,.7152,.0722])).clip(0,1)
    low=lum/np.maximum(1.e-12,lum-x.min(2))
    high=(1-lum)/np.maximum(1.e-12,x.max(2)-lum)
    w=np.minimum(np.minimum(low,high),1.)
    return (x-lum[...,None])*w[...,None]+lum[...,None]

def develop(path,out,frame=None,kelvin=5500,ev=0.,seed=5219,grain=True,negatives=False,*,scanner_lut=False):
    from PIL import Image
    rgb,mask,inv,name=load(path,frame)
    out=Path(out)
    out.mkdir(parents=True,exist_ok=True)
    print('Developing',name,flush=True)
    ref,layers,stats=prepare(rgb,inv,3072,ev,kelvin)
    stats.update(file=name,kelvin=kelvin,ev=ev,seed=seed,grain=grain,
                 saturated_sites_by_cell=mask.mean((0,1)).tolist(),shape=layers.shape)
    Image.fromarray(mask.astype('uint8')*255).resize((layers.shape[1],layers.shape[0]),Image.Resampling.BOX).save(out/'sensor_clip.png')
    display(gamut(ref)).save(out/'raw.png',compress_level=2)
    del ref,mask,rgb
    ps=profiles()
    v=viewer(ps,inv,kelvin)
    stats['gray_anchors_D']={k:a.tolist() for k,a in v[0].items()}
    stats['view_matrix']=v[1].tolist()
    stats['rgb_matrix']=v[2].tolist()
    stats['highlight_correction']='public neutral curve v1'
    stats['public_neutral_curve']={name:a.tolist() for name,a in
        zip(['weights','level','log_offset'],v[3]['public'])}
    for key,p in ps.items():
        table = ScannerLUT(p) if scanner_lut and key == 'public' else None
        stats[key+'_scanner'] = 'density LUT 65' if table is not None else 'spectral integral'
        scan=render(layers,p,seed,grain,scanner_lut=table)
        if not np.isfinite(scan).all():raise ValueError('Non-finite scan')
        if negatives: np.save(out/(key+'_negative.npy'),scan.astype('f'))
        if key=='public':
            before=display(gamut(positive(scan,key,v,legacy=True)))
            before.save(out/'public_before.png',compress_level=2)
        rgb=positive(scan,key,v)
        stats[key+'_outside_display_fraction']=((rgb>1)|(rgb<0)).mean((0,1)).tolist()
        image=display(gamut(rgb))
        image.save(out/(key+'.png'),compress_level=2)
        if key=='original':prev=np.array(image,dtype='int16')
        else:
            difference=abs(np.asarray(before,dtype='int16')-np.asarray(image))
            stats['highlight_mean_abs_srgb8_difference']=difference.mean((0,1)).tolist()
            delta=abs(prev-np.asarray(image))
            stats['mean_abs_srgb8_difference']=delta.mean((0,1)).tolist()
            stats['p95_abs_srgb8_difference']=np.percentile(delta,95,axis=(0,1)).tolist()
        del scan,rgb
    (out/'settings.json').write_text(json.dumps(stats,indent=2)+'\n')
    print('Saved',out,stats['mean_abs_srgb8_difference'],flush=True)

if __name__=='__main__':
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('input',type=Path,help='Sony A7C II ARW or the original DhaliwalX Gold 200 ZIP')
    cli.add_argument('output',type=Path)
    cli.add_argument('--kelvin',type=int,choices=[3200,5500],default=5500)
    cli.add_argument('--ev',type=float,default=0)
    cli.add_argument('--seed',type=int,default=5219)
    cli.add_argument('--clean',action='store_true')
    cli.add_argument('--negatives',action='store_true',help='also save linear negative .npy files')
    cli.add_argument('--scanner-lut',action='store_true',
                     help='Approximate the public scanner integral using a 65-cubed table')
    opts=cli.parse_args()
    for i,frame in enumerate(SCENES if opts.input.suffix.lower()=='.zip' else [None]):
        develop(opts.input,opts.output/frame if frame else opts.output,frame,opts.kelvin,opts.ev,opts.seed+i,not opts.clean,opts.negatives,
                scanner_lut=opts.scanner_lut)
