"""Compare decoded figure rasters on pp. 3 and 4. PyMuPDF is optional."""
import fitz,hashlib
from data import read
def charts(name):
    doc=fitz.open(stream=read(name),filetype='pdf')
    return {(pg.number+1,i[2],i[3]):hashlib.sha256(fitz.Pixmap(doc,i[0]).samples).hexdigest()
        for pg in list(doc)[2:4] for i in pg.get_images()}
a,b=charts('oldK.pdf'),charts('k.pdf')
for key,value in a.items():print(key,value,b.get(key)==value)
assert len(a)==6 and a==b
