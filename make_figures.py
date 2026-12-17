"""Render real per-run results and one prespecified pose illustration."""
import argparse
import csv
from pathlib import Path
import json
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
from rdkit import Chem
from pilot import coords_by_model,pdb_xyz

def main():
    p=argparse.ArgumentParser(); p.add_argument('run',type=Path); p.add_argument('output',type=Path); args=p.parse_args()
    args.output.mkdir(parents=True,exist_ok=True)
    d=args.run; groups={a:{} for a in ('A','B')}
    for row in csv.DictReader((d/'run_summary.csv').open()):
        groups[row['arm']][int(row['seed'])]=row
    plt.rcParams.update({'font.family':'DejaVu Sans','font.size':11,'axes.spines.top':False,'axes.spines.right':False})
    colors=['#007c83','#6752a3','#b07729','#2763a0','#a53c5b','#5c7740','#646289','#855440']
    fig,axs=plt.subplots(1,3,figsize=(11.6,4.45),layout='constrained')
    for ax,(col,title,unit) in zip(axs,[('top1_rmsd_A','İlk sıradaki poz','RMSD (Å)'),('best_rmsd_A','Kristale en yakın poz','RMSD (Å)'),('seconds','Hesaplama süresi','Süre (s)')]):
        for color,(seed,row) in zip(colors,sorted(groups['A'].items())):
            a,b=[float(groups[arm][seed][col]) for arm in ('A','B')]
            ax.plot([0,1],[a,b],marker='o',markersize=4,color=color,lw=1.45,alpha=.82)
        ax.set(xticks=[0,1],xticklabels=['A · 4','B · 16'],xlim=(-.2,1.2),title=title,ylabel=unit)
        ax.grid(axis='y',alpha=.15)
        if col!='seconds': ax.axhline(2,ls='--',lw=1,color='#555',label='2 Å eşiği');ax.set_ylim(bottom=0);ax.legend(loc='upper right',fontsize=8,frameon=False)
    fig.suptitle('Aynı sekiz tohumla iki arama bütçesi',color='#10243c',fontsize=16,weight='bold')
    fig.savefig(args.output/'paired.png',dpi=205,facecolor='#f9fbfc'); plt.close(fig)

    prep=d/'prepared'; refmol=Chem.SDMolSupplier(str(prep/'crystal_aba.sdf'))[0]
    ref=refmol.GetConformer().GetPositions()
    pairs=[]
    for l in (prep/'input_aba.pdbqt').read_text().splitlines():
        if l.startswith('REMARK INDEX MAP'):
            n=list(map(int,l.split()[3:])); pairs.extend(zip(n[::2],n[1::2]))
    order={j-1:k for j,k in pairs if j<=len(ref)}
    selected=11
    poses=[coords_by_model(d/a/str(selected)/'poses.pdbqt',order)[0] for a in ('A','B')]
    rec=[l for l in (prep/'protein.pdb').read_text().splitlines() if l.startswith('ATOM  ')]
    xyz=np.array([pdb_xyz(l) for l in rec]); contacts=np.linalg.norm(xyz[:,None,:]-ref[None,:,:],axis=2).min(axis=1)<=4
    close_res={rec[i][17:26].strip() for i,c in enumerate(contacts) if c}
    nearby=xyz[contacts]
    mean=ref.mean(axis=0); _,_,basis=np.linalg.svd(ref-mean,full_matrices=False)
    plot_proj=lambda arr:(arr-mean)@basis[:2].T
    limits=plot_proj(np.vstack([ref,*poses,nearby])); low=limits.min(axis=0)-1.1; high=limits.max(axis=0)+1.1
    bonds=[(b.GetBeginAtomIdx(),b.GetEndAtomIdx()) for b in refmol.GetBonds()]
    fig,axs=plt.subplots(1,2,figsize=(10.8,4.6),layout='constrained',sharex=True,sharey=True)
    for ax,arm,pose in zip(axs,('A','B'),poses):
        proj=plot_proj(nearby);ax.scatter(proj[:,0],proj[:,1],s=12,color='#afbac8',alpha=.45,label='Kristal ABA’ya ≤4 Å protein atomları')
        for coords,color,label in [(ref,'#007c83','Kristal ABA'),(pose,'#bd542c','Vina ilk poz')]:
            q=plot_proj(coords)
            for a,b in bonds: ax.plot(q[[a,b],0],q[[a,b],1],c=color,lw=2,alpha=.77)
            ax.scatter(q[:,0],q[:,1],s=12,c=color,label=label)
        v=float(groups[arm][selected]['top1_rmsd_A'])
        ax.set(title=f'{arm} · Tohum 11 · RMSD {v:.2f} Å',xlabel='İzdüşüm X (Å)',xlim=(low[0],high[0]),ylim=(low[1],high[1]),aspect='equal')
        ax.grid(alpha=.16);ax.legend(loc='upper right',frameon=False,fontsize=7)
    axs[0].set_ylabel('İzdüşüm Y (Å)')
    fig.suptitle('Aynı protein çerçevesinde kristal ve tahmin edilen pozlar',color='#10243c',fontsize=15,weight='bold')
    fig.savefig(args.output/'poses.png',dpi=205,facecolor='#f9fbfc'); plt.close(fig)

if __name__=='__main__': main()
