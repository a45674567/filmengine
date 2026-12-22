"""Develop the fixed CML portrait bracket and MIT–Adobe FiveK night selection."""
from pathlib import Path
import argparse, hashlib, json, zipfile
import numpy as np
from PIL import PngImagePlugin
from camera import ROOT, display, resize
from develop import profiles, layer_viewer, positive, gamut, render

STUDY = ROOT.parent / "research/03-camera/tungsten"
NAMES = ["raw", "previous", "updated"]


def checksum(path):
    with path.open("rb") as stream:
        return hashlib.file_digest(stream, "sha256").hexdigest()


def projection(profile, cache):
    """Fit display-linear RGB of D65 surfaces to relative 3200 K film responses."""
    import colour
    name = "data_standards_reflectance_munsell_matt.json"
    record = json.loads((ROOT/"sources/manifest.json").read_text())[name]
    if checksum(cache/name) != record["sha256"]:
        raise ValueError(name)
    nm = profile["wavelength_nm"]
    surfaces = json.loads((cache/name).read_text()).values()
    patches = np.array([np.interp(nm, s["wl_start"]+s["wl_step"]*np.arange(len(s["values"])),
                                  s["values"]) for s in surfaces])
    shape = colour.SpectralShape(400, 700, 5)
    obs = colour.MSDS_CMFS["CIE 1931 2 Degree Standard Observer"].copy().align(shape).values
    d65 = colour.SDS_ILLUMINANTS["D65"].copy().align(shape).values
    human = (d65[:, None]*obs) @ colour.RGB_COLOURSPACES["sRGB"].matrix_XYZ_to_RGB.T
    lamp = nm**-5.0/np.expm1(1.4387769e7/(3200*nm))
    film = lamp[:, None]*profile["sensitivity"]
    for q in (human, film):
        q[[0, -1]] *= .5
        q /= q.sum(0)
    m = np.linalg.lstsq(patches@human, patches@film, rcond=None)[0]
    return m/m.sum(0)


def unpack(data):
    """Only the 2880 × 1620 packed 12-bit CML Alexa 3200 K files."""
    if (len(data) != 7002496 or data[:8] != b'ARRI\x124Vx' or
            tuple(np.frombuffer(data, '<u4', 2, 20)) != (2880,1620) or
            int.from_bytes(data[92:96], 'little') != 3200):
        raise ValueError("Unexpected format or white balance")
    buf = np.frombuffer(data, np.uint8, offset=4096)
    a,b,c = buf.reshape(-1,4)[:,::-1].reshape(-1,3).astype(np.uint16).T
    raw = np.stack([a*16+b//16, b%16*256+c], 1).reshape(810,2,1440,2)
    return raw.transpose(0,2,1,3).reshape(810,1440,4)


def response(means):
    """Infer a monotone inverse response from bracketed observations of fixed patches."""
    # Add a smooth correction to a linear toe in log exposure. Each patch and
    # Bayer plane has an unknown radiance, eliminated by subtracting its mean.
    from scipy.interpolate import PchipInterpolator
    knots = np.arange(256,3841,256)
    z = means.reshape(17,-1)
    ev = (8-np.arange(17))[:,None]*.5
    basis = np.maximum(0,1-abs(z[...,None]-knots)/256)
    toe = np.log2(np.maximum(1,z-256))
    y = ev-toe
    A = (basis-basis.mean(0)).reshape(-1,len(knots))
    rhs = (y-y.mean(0)).ravel()
    penalty = np.diff(np.eye(len(knots)),2,axis=0)
    fit = np.linalg.lstsq(np.vstack([A,2*penalty]),np.r_[rhs,np.zeros(len(penalty))],rcond=None)[0]
    codes = np.arange(4096)
    lut = np.maximum(codes-256.,0)*np.exp2(PchipInterpolator(knots,fit)(codes))
    if np.any(np.diff(lut)<0):
        raise ValueError("Nonmonotone response")
    return lut,float(np.sqrt(np.mean((A@fit-rhs)**2)))


def demosaic(sites):
    """Bilinear reconstruction on the native RGGB grid, normalized at borders."""
    from scipy.ndimage import convolve
    h,w,_ = sites.shape
    pixels = sites.reshape(h,w,2,2).transpose(0,2,1,3).reshape(h*2,w*2)
    cfa = np.tile([[0,1],[1,2]], (h,w))
    rgb = np.empty((*pixels.shape,3))
    for i in range(3):
        kernel = np.array([[0,1,0],[1,4,1],[0,1,0]]) if i==1 else np.outer([1,2,1],[1,2,1])
        mask = (cfa==i).astype(float)
        rgb[...,i] = convolve(pixels*mask,kernel,mode="mirror")/convolve(mask,kernel,mode="mirror")
    return rgb


def portraits(path):
    import colour
    with zipfile.ZipFile(path) as archive:
        means = []
        for i in range(140,157):
            name = f"00100000{i}.0000025.ari"
            data = archive.read(name)
            bayer = unpack(data)
            means.append(bayer[647:663,795:1035].reshape(16,8,30,4)[:,:,10:20].mean((0,2)))
            if i == 148:
                frame = bayer
                wb = np.frombuffer(data,'<f4',3,100).astype(float)
                source = name
    lut, residual = response(np.array(means))
    rgb = demosaic(lut[frame])
    if not np.all(np.isfinite(wb) & (wb>0)):
        raise ValueError('Invalid camera white balance')
    # Use the bright neutral patch as a common white. AWG3 is an approximation.
    white = rgb[1294:1326,1610:1630].mean((0,1))
    xyz = colour.RGB_COLOURSPACES["ARRI Wide Gamut 3"].matrix_RGB_to_XYZ
    m = (colour.RGB_COLOURSPACES["sRGB"].matrix_XYZ_to_RGB @ xyz).T
    rgb = (rgb/white) @ (m/m.sum(0)) * .90
    return rgb, dict(source=source, camera="ARRI Alexa", wb=wb.tolist(),
                     white=white.tolist(), fit_rms_ev=residual, kelvin=3200)


def white(path):
    """Estimate as-shot CCT from two DNG illuminants. This cannot identify lamps."""
    import tifffile, colour
    with tifffile.TiffFile(path) as f:
        tags = f.pages[0].tags
        def vals(k):
            a = np.array(tags[k].value,float).reshape(-1,2)
            return a[:,0]/a[:,1]
        if tuple(tags[k].value for k in (50778,50779)) != (17,21):
            raise ValueError("Expected Standard Light A and D65")
        a,b = [vals(k).reshape(3,3) for k in (50721,50722)]
        n = vals(50728)
        t = 4000
        for _ in range(10):
            w = np.clip((1/t-1/6504)/(1/2856-1/6504),0,1)
            x,y,z = np.linalg.solve(w*a+(1-w)*b,n)
            t,duv = colour.temperature.uv_to_CCT_Robertson1968(np.array([4*x,6*y])/(x+15*y+3*z))
        return dict(camera=tags[272].value, kelvin=round(float(t)), duv=float(duv))


def night(path):
    import rawpy
    with rawpy.imread(str(path)) as raw:
        image = raw.postprocess(use_camera_wb=True,no_auto_bright=True,
                                output_color=rawpy.ColorSpace.sRGB,output_bps=16,gamma=(1,1))
    return resize(image,2048)/65535., dict(source=path.name,**white(path))


def main(inputs, cache, output):
    ps = profiles()
    m = projection(ps["public"],cache)
    view = layer_viewer(ps,np.linalg.inv(m))
    print("RGB to film",m,flush=True)
    output.mkdir(exist_ok=True,parents=True)
    records = {}
    for i,(key,item) in enumerate(json.loads((STUDY/"inputs.json").read_text()).items()):
        path = inputs/item["name"]
        if checksum(path) != item["sha256"]:
            raise ValueError(path)
        license_text = (inputs/item["license"]).read_text() if item.get("license") else item["credit"]
        if item.get("license"):
            (output/item["license"]).write_text(license_text)
        rgb,info = portraits(path) if key=="studio" else night(path)
        rgb = rgb * 2.**item["ev"]
        layers = rgb@m/.18
        seed = 5219+i
        scan = render(layers.clip(min=0),ps["public"],seed,True)
        assert np.isfinite(scan).all()
        outputs = [display(gamut(rgb))] + [display(gamut(positive(scan,"public",view,legacy=old)))
                                         for old in (True,False)]
        for label,box in item.get("crops",{key:None}).items():
            target = output/label
            target.mkdir(exist_ok=True)
            images = [x.crop(box) if box else x for x in outputs]
            meta = PngImagePlugin.PngInfo()
            meta.add_itxt("Copyright",license_text)
            meta.add_itxt("Source",item["url"])
            for image,name in zip(images,NAMES):
                image.save(target/(name+".png"),pnginfo=meta,compress_level=2)
            before,previous,after = [np.array(x,dtype=float) for x in images]
            records[label] = dict(**info,ev=item["ev"],seed=seed,crop=box,size=images[0].size,
                input=key,negative_layer_fraction=(layers<0).mean((0,1)).tolist(),
                raw_to_updated_mae=float(abs(before-after).mean()),
                previous_to_updated_mae=float(abs(previous-after).mean()))
            print(label,records[label],flush=True)
        (output/"measurements.json").write_text(json.dumps(dict(matrix=m.tolist(),scenes=records),indent=2)+"\n")


if __name__=="__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    for key in ["inputs","cache","output"]:
        cli.add_argument(key,type=Path)
    main(**vars(cli.parse_args()))
