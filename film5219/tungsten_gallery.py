"""Build the self-contained study viewer and paired PNGs from rendered files."""
import base64, html, io, json, sys
from pathlib import Path
from PIL import Image, ImageDraw, PngImagePlugin
from gallery import font, ink, accent
from tungsten import NAMES, ROOT, STUDY

LABELS = dict(left="Portrait A", right="Portrait B", dancers="Dancers", street="Storefront",
              sign="Las Vegas", dinner="Dinner", lanterns="Lanterns")


def preview(im):
    data=io.BytesIO()
    im.save(data,format="JPEG",quality=94,subsampling=0)
    return "data:image/jpeg;base64,"+base64.b64encode(data.getvalue()).decode()


def panel(out,keys,name,title,credit,width):
    rows=[]
    licenses=set()
    for key in keys:
        pair=[]
        for which in ("raw","updated"):
            with Image.open(out/key/(which+".png")) as im:
                licenses.add(str(im.info["Copyright"]))
                pair.append(im.resize((width,round(width*im.height/im.width)),Image.Resampling.LANCZOS))
        rows.append(pair)
    sheet=Image.new("RGB",(2*width+48,136+sum(row[0].height+10 for row in rows)),"#16181b")
    draw=ImageDraw.Draw(sheet)
    draw.text((20,15),title,fill=ink,font=font(26,True))
    draw.text((20,62),"RAW development",fill="#cbced0",font=font(19,True))
    draw.text((28+width,62),"Updated 5219",fill=accent,font=font(19,True))
    y=94
    for l,r in rows:
        sheet.paste(l,(20,y))
        sheet.paste(r,(28+width,y))
        y+=l.height+10
    draw.text((20,y+4),credit,fill="#c0c0c0",font=font(15))
    metadata=PngImagePlugin.PngInfo()
    metadata.add_itxt("Copyright","\n\n".join(sorted(licenses)))
    sheet.save(out/(name+".png"),pnginfo=metadata)


def make(out):
    measures=json.loads((out/"measurements.json").read_text())["scenes"]
    data={}
    for key,s in measures.items():
        width,height=s["size"]
        images=[]
        for which in NAMES:
            with Image.open(out/key/(which+".png")) as im:
                assert list(im.size)==s["size"]
                images.append(preview(im))
        light={"studio":"controlled tungsten","sign":"incandescent border and mixed lighting"}.get(
                s["input"],"as-shot estimate, lamps unconfirmed")
        note=f'{s["camera"]}  /  {s["kelvin"]} K · {light}  /  {width} × {height}  /  {s["ev"]:+g} EV'
        data[key]=dict(label=LABELS[key],width=width,ratio=width/height,note=note,images=images)
    notes=(STUDY/"README.md").read_text().split("## Reproduction")[0]
    notes+="\n\n"+(out/"LicenseAdobe").read_text()+"\n"+(out/"LicenseAdobeMIT").read_text()
    notes='<pre style="white-space:pre-wrap">'+html.escape(notes)+'</pre>'
    page=(ROOT/"tungsten.template").read_text().replace('__NOTES__',notes).replace('__PHOTOS__',json.dumps(data))
    (out/"Compare.html").write_text(page)
    panel(out,["left","right"],"Portraits","Studio portraits   /   3200 K",
          "CML / CMIR UWE Camera Tests, 2015    ·    Two crops from one Alexa frame",470)
    panel(out,["dancers","sign"],"Night","After dark   /   Stage lights and the Las Vegas sign",
          "MIT–Adobe FiveK    ·    Mixed lighting    ·    Noncommercial research",620)
    panel(out,["dinner"],"Dinner","Interior portrait   /   Evening",
          "MIT–Adobe FiveK    ·    Lamp type unverified    ·    Noncommercial research",600)
    panel(out,["street","lanterns"],"Street","Street lighting   /   Storefront and lanterns",
          "MIT–Adobe FiveK    ·    Lamp types unverified    ·    Noncommercial research",470)

if __name__=="__main__":
    make(Path(sys.argv[1]))
