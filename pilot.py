"""Run one preregistered fixed-receptor PYL2–ABA redocking design."""
import argparse, csv, hashlib, json, subprocess, sys, time
from pathlib import Path
from importlib.metadata import version
import gemmi
import numpy as np
from meeko import MoleculePreparation, PDBQTWriterLegacy
from rdkit import Chem
from rdkit.Chem import AllChem
from spyrmsd.rmsd import symmrmsd
from vina import Vina

SEEDS = [11,22,33,44,55,66,77,88]
ARMS = {"A":4,"B":16}
BOX = [20.0]*3
LIMIT = 2.0

def dump(path, value):
    path.write_text(json.dumps(value,indent=2,ensure_ascii=False)+"\n")

def pdb_xyz(line):
    return [float(line[i:i+8]) for i in (30,38,46)]

def prepare(source, directory):
    lines=(source/'3KB0.pdb').read_text().splitlines()
    rec=[l for l in lines if l.startswith('ATOM  ') and l[21]=='A' and l[16]==' ']
    crystal={l[12:16].strip():pdb_xyz(l) for l in lines if l.startswith('HETATM') and l[17:20]=='A8S' and l[21:26]=='A 189'}
    assert len(rec)==1395 and len(crystal)==19
    (directory/'protein.pdb').write_text("\n".join(rec+['TER','END'])+'\n')
    subprocess.run([sys.executable,str(Path(sys.executable).with_name('mk_prepare_receptor.py')),
         '--read_pdb',str(directory/'protein.pdb'),'-p',str(directory/'protein.pdbqt')],check=True)
    table=gemmi.cif.read_file(str(source/'A8S.cif')).sole_block().find('_chem_comp_atom.',[
        'atom_id','type_symbol','pdbx_model_Cartn_x_ideal','pdbx_model_Cartn_y_ideal','pdbx_model_Cartn_z_ideal'])
    ideal=[(r[0],r[1],np.array([float(t) for t in list(r)[2:]])) for r in table if r[1]!='H']
    base=Chem.SDMolSupplier(str(source/'A8S_ideal.sdf'),removeHs=True)[0]
    assert base is not None and base.GetNumAtoms()==19
    ids=[]
    for i, p in enumerate(base.GetConformer().GetPositions()):
        candidates=[name for name,symbol,q in ideal if symbol==base.GetAtomWithIdx(i).GetSymbol() and np.linalg.norm(p-q)<0.002]
        assert len(candidates)==1, (i,candidates)
        ids.append(candidates[0])
    assert set(ids)==set(crystal)
    ref=np.array([crystal[n] for n in ids])
    coord=Chem.Conformer(len(ids)); coord.Set3D(True)
    for i, p in enumerate(ref): coord.SetAtomPosition(i,tuple(p))
    refmol=Chem.Mol(base); refmol.RemoveAllConformers(); refmol.AddConformer(coord)
    writer=Chem.SDWriter(str(directory/'crystal_aba.sdf')); writer.write(refmol); writer.close()
    acid=base.GetSubstructMatches(Chem.MolFromSmarts('[CX3](=[OX1])[OX2H1]'))
    assert len(acid)==1
    rw=Chem.RWMol(base)
    ox=rw.GetAtomWithIdx(acid[0][2]); ox.SetFormalCharge(-1); ox.SetNumExplicitHs(0); ox.SetNoImplicit(True)
    ligand=rw.GetMol(); Chem.SanitizeMol(ligand); ligand.RemoveAllConformers(); ligand=Chem.AddHs(ligand)
    assert Chem.GetFormalCharge(ligand)==-1
    embedding=AllChem.ETKDGv3(); embedding.randomSeed=2026
    assert AllChem.EmbedMolecule(ligand,embedding)==0
    assert AllChem.MMFFOptimizeMolecule(ligand,maxIters=1000)==0
    writer=Chem.SDWriter(str(directory/'input_aba.sdf')); writer.write(ligand); writer.close()
    setup,=MoleculePreparation().prepare(ligand)
    lqt,ok,err=PDBQTWriterLegacy.write_string(setup,add_index_map=True)
    if not ok: raise ValueError(err)
    (directory/'input_aba.pdbqt').write_text(lqt)
    pairs=[]
    for l in lqt.splitlines():
        if l.startswith('REMARK INDEX MAP'):
            n=list(map(int,l.split()[3:])); pairs.extend(zip(n[::2],n[1::2]))
    order={j-1:k for j,k in pairs if j<=len(ids)}
    assert len(order)==len(ids) and len(set(order.values()))==len(ids)
    elements=np.array([base.GetAtomWithIdx(i).GetAtomicNum() for i in range(len(ids))])
    adj=Chem.GetAdjacencyMatrix(base)
    rec_atoms=[l for l in rec if l[76:78].strip() not in ('H','D')]
    xyz=np.array([pdb_xyz(l) for l in rec_atoms]); residues=[l[17:26].strip() for l in rec_atoms]
    center=[round(float(v),3) for v in ref.mean(axis=0)]
    dump(directory/'inputs.json',{'source':'3KB0 chain A and A8S chain A author residue 189','center_A':center,
        'box_A':BOX,'atom_names':ids,'heavy_atom_count':len(ids),'seed_embedding':2026,'ligand_charge':-1,
        'sha256':{p:hashlib.sha256((source/p).read_bytes()).hexdigest() for p in ('3KB0.pdb','A8S.cif','A8S_ideal.sdf')}})
    return ref, order, elements,adj,xyz,residues,center

def coords_by_model(path, atom_order):
    result=[]
    for block in path.read_text().split('ENDMDL'):
        atoms={int(l[6:11]):pdb_xyz(l) for l in block.splitlines() if l.startswith(('ATOM  ','HETATM'))}
        if atoms: result.append(np.array([atoms[atom_order[i]] for i in range(len(atom_order))]))
    return result

def contacts(positions, protein, residues, cutoff=4.0):
    distance=np.linalg.norm(protein[:,None,:]-positions[None,:,:],axis=2)
    return {s for i,s in enumerate(residues) if any(distance[i]<=cutoff)}

def write_csv(path,rows):
    with path.open('w',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0])); w.writeheader(); w.writerows(rows)

def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--inputs',type=Path,required=True)
    parser.add_argument('--out',type=Path,required=True)
    args=parser.parse_args(); dest=args.out; dest.mkdir(parents=True,exist_ok=False)
    inp=dest/'prepared'; inp.mkdir()
    ref,order,elem,adj,prot,res,center=prepare(args.inputs,inp)
    getr=lambda p: float(symmrmsd(ref,p,elem,elem,adj,adj,center=False,minimize=False))
    assert getr(ref)<1e-12 and abs(getr(ref+[5,0,0])-5)<1e-12
    ref_contacts=contacts(ref,prot,res)
    dump(dest/'protocol.json',{'seeds':SEEDS,'arms':ARMS,'rmsd_cutoff_A':LIMIT,'contact_cutoff_A':4,
         'cpu':1,'spacing_A':0.375,'n_poses_max':9,'energy_range_kcal_mol':5,
         'min_rmsd_A':1,'timed':'dock() only (map generation excluded)',
         'software':{p:version(p) for p in ('vina','meeko','rdkit','spyrmsd','gemmi','numpy')},
         'python':sys.version,'crystal_contacts':sorted(ref_contacts)})
    all_rows=[]; per=[]
    for k,seed in enumerate(SEEDS):
        for arm in ('AB' if k%2==0 else 'BA'):
            root=dest/arm/str(seed); root.mkdir(parents=True)
            v=Vina(sf_name='vina',cpu=1,seed=seed,verbosity=0)
            v.set_receptor(str(inp/'protein.pdbqt')); v.set_ligand_from_file(str(inp/'input_aba.pdbqt'))
            v.compute_vina_maps(center=center,box_size=BOX,spacing=0.375)
            start=time.perf_counter()
            v.dock(exhaustiveness=ARMS[arm],n_poses=9,min_rmsd=1)
            secs=time.perf_counter()-start
            path=root/'poses.pdbqt'; v.write_poses(str(path),n_poses=9,energy_range=5)
            scores=v.energies(n_poses=9,energy_range=5)
            positions=coords_by_model(path,order)
            assert len(positions)==len(scores)>0
            rows=[]
            for i,(p,e) in enumerate(zip(positions,scores),1):
                observed=contacts(p,prot,res); jc=len(observed&ref_contacts)/len(observed|ref_contacts)
                rows.append({'seed':seed,'arm':arm,'rank':i,'score_kcal_mol':float(e[0]),'rmsd_A':getr(p),
                    'contact_jaccard':jc,'contact_residues':';'.join(sorted(observed))})
            all_rows+=rows
            top=rows[0]; close=min(rows,key=lambda r:r['rmsd_A'])
            per.append({'seed':seed,'arm':arm,'exhaustiveness':ARMS[arm],'top1_rmsd_A':top['rmsd_A'],
              'best_rmsd_A':close['rmsd_A'],'seconds':secs,'top1_score':top['score_kcal_mol'],
              'top1_contact_jaccard':top['contact_jaccard'],'positions_returned':len(rows),'best_rank':close['rank']})
            write_csv(root/'metrics.csv',rows)
            print(arm,seed,round(top['rmsd_A'],3),round(close['rmsd_A'],3),round(secs,3),flush=True)
    write_csv(dest/'pose_metrics.csv',all_rows); write_csv(dest/'run_summary.csv',per)
    split={a:{r['seed']:r for r in per if r['arm']==a} for a in ARMS}
    med=lambda v: float(np.median(v))
    groups={}
    for arm,g in split.items():
        values=list(g.values())
        groups[arm]={'exhaustiveness':ARMS[arm],'n':len(g),
            'top1_median_rmsd_A':med([r['top1_rmsd_A'] for r in values]),
            'best_median_rmsd_A':med([r['best_rmsd_A'] for r in values]),
            'median_seconds':med([r['seconds'] for r in values]),
            'top1_success':sum(r['top1_rmsd_A']<=LIMIT for r in values),
            'best_success':sum(r['best_rmsd_A']<=LIMIT for r in values)}
    A=split['A']; B=split['B']
    dump(dest/'pilot_summary.json',{'structure':'3KB0','seeds':SEEDS,'groups':groups,'paired':{
        'median_B_minus_A_top1_A':med([B[s]['top1_rmsd_A']-A[s]['top1_rmsd_A'] for s in SEEDS]),
        'median_B_minus_A_best_A':med([B[s]['best_rmsd_A']-A[s]['best_rmsd_A'] for s in SEEDS]),
        'median_B_over_A_seconds':med([B[s]['seconds']/A[s]['seconds'] for s in SEEDS])}})

if __name__=='__main__': main()
