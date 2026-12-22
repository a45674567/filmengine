"""Create labeled panels at presentation size and a 1:1 detail sheet."""
import base64,io,json,sys
from pathlib import Path
from PIL import Image,ImageDraw,ImageFont
from camera import SCENES,ROOT
labels=['RAW development','Before correction','After correction']
keys=['raw','public_before','public']
ink='#eeece7'
accent='#fac474'
def font(size,bold=False):
    return ImageFont.truetype('DejaVuSans'+('-Bold' if bold else '')+'.ttf',size)
def title(im,title,sub,w):
    d=ImageDraw.Draw(im)
    d.text((24,18),title,font=font(29,True),fill=ink)
    d.text((25,60),sub,font=font(17),fill='#bbbdbe')
    for i,label in enumerate(labels):
        d.text((24+(w+10)*i,101),label,font=font(20,True),fill=accent if i==2 else ink)
def footer(im):
    ImageDraw.Draw(im).text((24,im.height-34),'Source photographs by DhaliwalX  /  CC BY-SA 4.0     •     Digital captures only     •     Rendered comparisons',font=font(15),fill='#b3b5b8')
def make(out):
    info={}
    centers={'13':(1145,316),'17':(1110,740),'18':(1440,1080)}
    cw,ch=460,292
    crop=Image.new('RGB',(cw*3+68,136+3*(ch+10)+36),'#17191c')
    title(crop,'Detail comparison','Native render pixels    /    Barn, sunflowers and gladiolus    /    Identical regions across each row',cw)
    for j,(n,scene) in enumerate(SCENES.items()):
        stats=json.loads((out/n/'settings.json').read_text())
        w=510 if j else 610
        h=round(w*stats['shape'][0]/stats['shape'][1])
        panel=Image.new('RGB',(w*3+68,h+136+46),'#17191c')
        title(panel,scene+'    /    '+stats['file'].split('-')[-1],f"Sony A7C II    /    {stats['kelvin']} K projection    /    Identical negative and grain",w)
        entry={'label':scene,'file':stats['file'],'images':[],'ratio':stats['shape'][1]/stats['shape'][0]}
        x,y=centers[n]
        for i,k in enumerate(keys):
            with Image.open(out/n/(k+'.png')) as full:
                panel.paste(full.resize((w,h),Image.Resampling.LANCZOS),(24+i*(w+10),136))
                crop.paste(full.crop((x-cw//2,y-ch//2,x+cw//2,y+ch//2)),(24+i*(cw+10),136+j*(ch+10)))
                b=io.BytesIO()
                full.save(b,format='JPEG',quality=95,subsampling=0,optimize=True)
                entry['images'].append('data:image/jpeg;base64,'+base64.b64encode(b.getvalue()).decode())
        info[n]=entry
        footer(panel)
        panel.save(out/(scene+'.jpg'),quality=96,subsampling=0)
    footer(crop)
    crop.save(out/'Details.png')
    pairs(out)
    (out/'Compare.html').write_text((ROOT/'gallery.template').read_text().replace('__PHOTOS__',json.dumps(info)))
def pairs(out):
    # Direct PNG-derived crops, applying the same downsample to each side.
    crops={'18':(910,545,2048,1305),'13':(775,0,1913,760),'17':(660,475,1798,1235)}
    w,h=650,330
    canvas=Image.new('RGB',(2*w+58,120+3*(h+12)+42),'#17191c')
    d=ImageDraw.Draw(canvas)
    d.text((24,16),'5219    /    Highlight comparison',font=font(28,True),fill=ink)
    d.text((24,56),'Gladiolus sky, barn siding and sunflower petals    /    Same negative in each pair',font=font(17),fill='#bbbdbe')
    for i,k in enumerate(['public_before','public']):
        left=24+i*(w+10)
        d.text((left,88),['Before','After'][i],font=font(20,True),fill=[ink,accent][i])
        for j,(n,box) in enumerate(crops.items()):
            x,y,r,b=box
            center=(y+b)//2
            half=round((r-x)*h/w/2)
            with Image.open(out/n/(k+'.png')) as im:
                tile=im.crop((x,center-half,r,center+half)).resize((w,h),Image.Resampling.LANCZOS)
                canvas.paste(tile,(left,120+j*(h+12)))
    footer(canvas)
    canvas.save(out/'Highlights.png')

if __name__=='__main__':make(Path(sys.argv[1]))
