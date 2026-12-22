"""Render the density edge and the independent variance replication."""
import csv
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from common import OUT
from theory import step


def read(name):
    with (OUT/(name+'.csv')).open() as f:
        return list(csv.DictReader(f))


def column(rows,key):
    return np.array([float(r[key]) for r in rows])


def main():
    ink,teal,orange='#152b3c','#007a76','#b94819'
    plt.rcParams.update({'font.size':10,'text.color':ink,'axes.labelcolor':ink,
                         'xtick.color':ink,'ytick.color':ink,'axes.edgecolor':'#afbbc2'})
    fig,(left,right)=plt.subplots(1,2,figsize=(12,4.8))
    fig.subplots_adjust(left=.075,right=.968,top=.77,bottom=.21,wspace=.29)
    fig.text(.075,.91,'Milestone 0    /    How grain changes an edge',fontsize=18,weight='bold')
    fig.text(.075,.837,'Opaque disks with clamped log-normal radii    •    FP64 simulations    •    95% simultaneous intervals within each family',fontsize=10)
    for ax in left,right:
        ax.spines[['top','right']].set_visible(False)
        ax.grid(axis='y',color='#dee6eb',linewidth=.75)
        ax.set_axisbelow(True)
    x=np.linspace(-2,2,201)
    rows=[r for r in read('step') if r['case']=='1']
    left.step([-2,0,2],[.2,1.,1.],where='post',c='#7e909b',ls='--',label='Input density')
    left.plot(x,step(1,x),c=teal,lw=2,label='Predicted density')
    left.errorbar(column(rows,'x'),-np.log10(column(rows,'mean_T')),yerr=column(rows,'halfwidth'),
                  fmt='o',color=ink,ms=5,label='Simulated density')
    left.set(xlabel='Distance from step (nominal radii)',ylabel='Optical density',ylim=(.12,1.1))
    left.legend(loc='upper left',frameon=False,fontsize=9)
    right.axhspan(-2,2,color='#e6f3f0')
    for threshold in (-2,2):
        right.axhline(threshold,c=teal,ls='--',lw=1)
    right.axhline(0,c='#9eaeb7',lw=.9)
    for name,offset,color,label in [('spatial',-.10,orange,'First run · 8,192'),('confirmation',.10,teal,'Replication · 32,768')]:
        rows=[r for r in read(name) if r['family']=='aperture' and r['case']=='1']
        right.errorbar(np.arange(5)+offset,100*column(rows,'relative_error'),yerr=100*column(rows,'halfwidth'),
                       fmt='o',ms=5,color=color,capsize=4,label=label)
    right.set(xlabel='Square aperture side (samples)',ylabel='Variance error (%)',ylim=(-2.5,2.5))
    right.set_xticks(np.arange(5),['1','2','4','8','16'])
    right.legend(loc='upper left',bbox_to_anchor=(0,.9),frameon=False,ncol=2,fontsize=9)
    fig.text(.075,.045,'Left   •   The predicted density reaches 0.6 at the boundary.       Right   •   All five replication intervals fall inside the ±2% band.',fontsize=10)
    fig.savefig(OUT/'edge_and_aperture.png',dpi=150)


if __name__=='__main__':
    main()
