"""Exploratory ABA-free PYL2 cross-docking, separate from the holo A/B pilot."""
import argparse, hashlib, subprocess, sys, time
from pathlib import Path
import numpy as np
from spyrmsd.rmsd import symmrmsd
from vina import Vina
from pilot import prepare, pdb_xyz, coords_by_model, write_csv, dump, BOX

def atoms(path, chain):
    return [l for l in path.read_text().splitlines() if l.startswith('ATOM  ') and l[21]==chain and l[16]==' ']

def ca(rows):
    return {l[17:20]+l[22:27]:pdb_xyz(l) for l in rows if l[12:16].strip()=='CA'}

def fit(mobile,reference):
    m=mobile.mean(0); r=reference.mean(0)
    u,s,v=np.linalg.svd((mobile-m).T@(reference-r))
    if np.linalg.det(u@v)<0: u[:,-1]*=-1
    rot=u@v
    transform=lambda p:(p-m)@rot+r
    rmsd=float(np.sqrt(np.mean(np.sum((transform(mobile)-reference)**2,axis=1))))
    return transform,rmsd

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs',required=True,type=Path);parser.add_argument('--out',required=True,type=Path)
    args=parser.parse_args(); src=args.inputs; dest=args.out; dest.mkdir()
    prep=dest/'prepared';prep.mkdir()
    ref,order,elem,adj,_,_,center=prepare(src,prep)
    holo=ca(atoms(src/'3KB0.pdb','A')); apo_atoms=atoms(src/'3KAZ.pdb','C'); apo=ca(apo_atoms)
    ids=sorted(holo.keys()&apo.keys()); assert len(ids)>150
    transform,ca_rmsd=fit(np.array([apo[k] for k in ids]),np.array([holo[k] for k in ids]))
    aligned=[]
    for line in apo_atoms:
        p=transform(np.array(pdb_xyz(line)))
        aligned.append(line[:30]+''.join(f'{z:8.3f}' for z in p)+line[54:])
    (prep/'apo_aligned.pdb').write_text('\n'.join(aligned+['TER','END'])+'\n')
    subprocess.run([sys.executable,str(Path(sys.executable).with_name('mk_prepare_receptor.py')),
       '--read_pdb',str(prep/'apo_aligned.pdb'),'-p',str(prep/'apo_aligned.pdbqt')],check=True)
    dump(dest/'apo_protocol.json',{'mobile':'3KAZ chain C, selected for chain completeness before docking; protein ATOM records only; BU2 and waters omitted',
      'reference':'3KB0 chain A','matched_CA':len(ids),'CA_alignment_RMSD_A':ca_rmsd,
      'same_holo_center_A':center,'box_A':BOX,'seeds':[11,22,33],'exhaustiveness':4,
      'sha256_3KAZ_pdb':hashlib.sha256((src/'3KAZ.pdb').read_bytes()).hexdigest(),
      'interpretation':'exploratory cross-docking; no ABA-bound experimental pose in 3KAZ. Comparison is against holo 3KB0 ABA after aligning proteins.'})
    rows=[]
    for seed in (11,22,33):
        v=Vina(sf_name='vina',cpu=1,seed=seed,verbosity=0)
        v.set_receptor(str(prep/'apo_aligned.pdbqt'));v.set_ligand_from_file(str(prep/'input_aba.pdbqt'))
        v.compute_vina_maps(center=center,box_size=BOX,spacing=0.375)
        t=time.perf_counter();v.dock(exhaustiveness=4,n_poses=9,min_rmsd=1);dt=time.perf_counter()-t
        file=dest/f'apo_seed{seed}.pdbqt';v.write_poses(str(file),n_poses=9,energy_range=5)
        scores=v.energies(n_poses=9,energy_range=5)
        coords=coords_by_model(file,order)
        assert len(coords)==len(scores)>0
        for i,(c,e) in enumerate(zip(coords,scores),1):
            value=float(symmrmsd(ref,c,elem,elem,adj,adj,center=False,minimize=False))
            rows.append({'seed':seed,'rank':i,'rmsd_to_holo_reference_A':value,'score_kcal_mol':float(e[0]),'seconds':dt})
    write_csv(dest/'apo_metrics.csv',rows)
if __name__=='__main__':main()
