"""Recheck published patch aggregates and plot observed CPU results."""
import csv
from pathlib import Path

import numpy as np


def read(path):
    with path.open() as f:
        return list(csv.DictReader(f))


def verify(root):
    rows = read(root/"patches.csv")
    summary = read(root/"summary.csv")
    frames = read(root/"frames.csv")
    counts = {"synthetic":48, "Barn":16, "Sunflowers":16, "Gladiolus":16}
    expected = {(s,k) for s in counts for k in ("exact","lut","fno")}
    if (len(summary) != len(expected) or {(r["source"],r["method"]) for r in summary} != expected
            or len(rows) != 3*sum(counts.values()) or len(frames) != 3
            or {r["scene"] for r in frames} != set(counts)-{"synthetic"}):
        raise ValueError("Incomplete reference tables")
    for row in summary:
        s, k = row["source"], row["method"]
        group = [r for r in rows if r["source"] == s and r["method"] == k]
        if sorted(int(r["patch"]) for r in group) != list(range(counts[s])):
            raise ValueError("Incomplete patch coverage")
        ms = [float(r["ms"]) for r in group]
        worst = max(float(r["p95_D"]) for r in group)
        means = np.mean([float(r["mae_D"]) for r in group])
        np.testing.assert_allclose([float(row[key]) for key in
            ("patches","median_ms","p95_ms","mae_D","worst_patch_p95_D")],
            [counts[s], np.median(ms), np.percentile(ms,95), means, worst], rtol=1e-9)
        if not min(ms)>0 or row["within_0_005_D"] != str(worst<=.005):
            raise ValueError("Inconsistent benchmark result")
    for r in frames:
        if not (0 < float(r["lut_s"]) and 0 < float(r["exact_s"])
                and 0 <= float(r["p95_D"]) <= float(r["max_D"]) <= .005):
            raise ValueError("Full frame check failed")
    return summary, frames


def plot(root):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    summary, frames = verify(root)
    ink, green, copper = "#163249","#00766a","#b54b20"
    plt.rcParams.update({"font.size":10, "text.color":ink, "axes.labelcolor":ink,
                         "xtick.color":ink,"ytick.color":ink,"axes.edgecolor":"#c3cbd1"})
    fig,(a,b) = plt.subplots(1,2,figsize=(11,4.65))
    fig.subplots_adjust(left=.114,right=.96,top=.73,bottom=.23,wspace=.42)
    fig.text(.04,.89,"5219 preview   /   Three Sony RAW scenes",weight="bold",fontsize=17)
    fig.text(.04,.81,"Patch accuracy uses a clean scan. Full frames use identical grain seeds and 3072 px on the long side.", fontsize=10)
    names = [r["scene"] for r in frames]
    y = np.arange(3)
    for method,color,label in [("fno",copper,"Fourier model"),("lut",green,"Scanner LUT")]:
        power = [float(next(r["worst_patch_p95_D"] for r in summary
                       if r["source"] == n and r["method"] == method)) for n in names]
        a.scatter(power,y,color=color,label=label,s=55,zorder=3)
    a.axvline(.005,c=ink,ls="--",label="Limit")
    a.set(xscale="log",xlim=(1e-5,.3),xlabel="Worst patch p95 error (optical density)")
    for offset,key,label,color in [(0,"exact_s","Spectral",ink),(.30,"lut_s","Scanner LUT",green)]:
        bars=b.barh(y+offset-.15,[float(r[key]) for r in frames],height=.26,color=color,label=label)
        b.bar_label(bars,fmt="%.2f",padding=4,color=ink)
    b.set(xlim=(0,15.8),xlabel="Full-frame render time (seconds)")
    for ax in a,b:
        ax.spines[["top","right","left"]].set_visible(False)
        ax.set_axisbelow(True)
        ax.grid(axis="x",color="#dfe7ec")
        ax.set_yticks(y,names)
        ax.set_ylim(2.46,-.46)
        ax.legend(loc="upper center",bbox_to_anchor=(.5,-.23),ncols=3,frameon=False,fontsize=9)
    fig.savefig(root/"comparison.png",dpi=140)


if __name__ == "__main__":
    plot(Path(__file__).resolve().parents[1]/"research/performance/physicsnemo")
