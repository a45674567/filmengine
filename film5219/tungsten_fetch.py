"""Fetch the fixed research inputs after reviewing the linked source terms."""
from pathlib import Path
import json, subprocess, sys
from tungsten import STUDY, checksum


def fetch(directory):
    directory.mkdir(exist_ok=True,parents=True)
    items=list(json.loads((STUDY/"inputs.json").read_text()).values())
    for name,digest in [
        ("LicenseAdobe","8121ecfcf743d850d6b6dbd0744cfb517c4cec189387aa010bf378077de84fcf"),
        ("LicenseAdobeMIT","69f73c481140c40d3a02a15a739da76073de35646108a70bb1dfffadb182af3d")]:
        items.insert(0,dict(name=name,sha256=digest,
                     url=f"https://data.csail.mit.edu/graphics/fivek/legal/{name}.txt"))
    for item in items:
        path=directory/item["name"]
        if not path.exists():
            temp=path.with_suffix(".part")
            subprocess.run(["curl","--retry","2","-fsSL",item["url"],"-o",str(temp)],check=True)
            if checksum(temp)!=item["sha256"]:
                raise ValueError(f"Download changed: {path}")
            temp.rename(path)
        if checksum(path)!=item["sha256"]:
            raise ValueError(f"Input changed: {path}")
        print("Verified",path.name)


if __name__=="__main__":
    fetch(Path(sys.argv[1]))
