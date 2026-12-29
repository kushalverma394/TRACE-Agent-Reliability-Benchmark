"""Publication figures from metric tables."""
import sys
import csv
from pathlib import Path
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import numpy as np

ink, teal, rust = '#122E46','#00796F','#B74625'
plt.rcParams.update({'font.size':12,'text.color':ink,'axes.labelcolor':ink,
                     'xtick.color':ink,'ytick.color':ink,'axes.spines.top':False,
                     'axes.spines.right':False,'axes.spines.left':False})


def chart(root):
    with (root/'summary.csv').open() as f:
        rows = {r['policy']:r for r in csv.DictReader(f)
                if r['variant']=='all' and r['fault']=='False'}
    fig,ax = plt.subplots(figsize=(9,3.65))
    names = ['latest','blind','forest','linear','rule']
    y = np.arange(len(names))
    for off,k,title,c in [(-.19,'decision','Decision correct',rust),
                          (.19,'strict','Full audit passed',teal)]:
        bars = ax.barh(y+off,[100*float(rows[n][k]) for n in names],.33,
                       color=c,label=title)
        ax.bar_label(bars,fmt='%.1f%%',padding=5,fontsize=10)
    ax.set_yticks(y,['Latest','No status','Forest','Logistic','Rule'])
    ax.set_xlim(0,117)
    ax.set_xticks([])
    ax.spines['bottom'].set_visible(False)
    ax.invert_yaxis()
    ax.legend(frameon=False,ncol=2,loc='lower center',bbox_to_anchor=(.5,.98))
    fig.tight_layout()
    fig.savefig(root/'audit.png',dpi=185)
    plt.close(fig)
    with (root/'replication.csv').open() as f:
        rows = list(csv.DictReader(f))
    fig,ax = plt.subplots(figsize=(9,3.65))
    for k,label,color,style in [('ordinal','Order only, audit',teal,'o-'),
                                ('linear_decision','Raw age, decision',rust,'s--'),
                                ('linear','Raw age, audit',ink,'D-')]:
        ax.plot(range(4),[100*float(r[k]) for r in rows],style,color=color,
                linewidth=2.5,label=label,markersize=7)
    ax.set_xticks(range(4),['1×','2×','4×','8×'])
    ax.set_xlabel('Multiplier on days before cutoff')
    ax.set_yticks(range(0,101,25),[f'{i}%' for i in range(0,101,25)])
    ax.set_ylim(-5,106)
    ax.grid(axis='y',alpha=.25)
    ax.legend(frameon=False,bbox_to_anchor=(.5,1),loc='lower center',ncol=3,fontsize=11)
    fig.tight_layout()
    fig.savefig(root/'spacing.png',dpi=185)
    plt.close(fig)


if __name__=='__main__':
    chart(Path(sys.argv[1]))
