"""Audit saved PYL2–ABA runs using independent RMSD from graph automorphisms."""
from pathlib import Path
import argparse,csv,json
import numpy as np
from rdkit import Chem
from pilot import coords_by_model

def ops_from(mol):
    # Element-labelled connection graph, independent of PDBQT's atom sequence.
    graph=Chem.RWMol()
    for atom in mol.GetAtoms(): graph.AddAtom(Chem.Atom(atom.GetAtomicNum()))
    for b in mol.GetBonds(): graph.AddBond(b.GetBeginAtomIdx(),b.GetEndAtomIdx(),Chem.BondType.SINGLE)
    g=graph.GetMol(); g.UpdatePropertyCache(strict=False)
    ops=g.GetSubstructMatches(g,uniquify=False,maxMatches=4096)
    assert 1 <= len(ops) < 4096
    return np.array(ops)

def independent(pos,reference,ops):
    return float(np.sqrt(((pos[ops]-reference)**2).sum(axis=-1).mean(axis=-1).min()))

def read(path):
    with path.open() as f: return list(csv.DictReader(f))

def audit(root):
    raw=read(root/'pose_metrics.csv'); runs=read(root/'run_summary.csv')
    design=json.loads((root/'protocol.json').read_text())
    assert len(runs)==len(design['seeds'])*2
    assert {(r['arm'],int(r['seed'])) for r in runs}=={(a,s) for a in design['arms'] for s in design['seeds']}
    prep=root/'prepared'
    ligand=Chem.SDMolSupplier(str(prep/'crystal_aba.sdf'))[0]
    ref=ligand.GetConformer().GetPositions()
    permutations=ops_from(ligand)
    assert independent(ref,ref,permutations)==0
    assert abs(independent(ref+[5,0,0],ref,permutations)-5)<1e-12
    assert independent(ref[permutations[-1]],ref,permutations)==0
    indexes={}
    for l in (prep/'input_aba.pdbqt').read_text().splitlines():
        if l.startswith('REMARK INDEX MAP'):
            n=list(map(int,l.split()[3:]));indexes.update({a-1:b for a,b in zip(n[::2],n[1::2]) if a<=len(ref)})
    assert len(indexes)==len(ref)
    n=0; discrepancy=0
    for r in runs:
        arm=r['arm']; seed=r['seed']; folder=root/arm/seed
        rows=read(folder/'metrics.csv')
        pos=coords_by_model(folder/'poses.pdbqt',indexes)
        assert len(pos)==len(rows)==int(r['positions_returned'])>0
        assert rows==[x for x in raw if x['arm']==arm and x['seed']==seed]
        assert float(r['top1_rmsd_A'])==float(rows[0]['rmsd_A'])
        assert float(r['best_rmsd_A'])==min(float(x['rmsd_A']) for x in rows)
        assert float(r['seconds'])>0
        for row,p in zip(rows,pos):
            n+=1
            e=abs(float(row['rmsd_A'])-independent(p,ref,permutations))
            assert e<1e-9,e
            discrepancy=max(e,discrepancy)
    assert n==len(raw)
    return {'checks':'PASS','runs':len(runs),'poses':n,'atom_mapping_permutations':len(permutations),
      'max_independent_rmsd_discrepancy_A':discrepancy,'control_tests':['identity=0 Å','5 Å translation=5 Å','equivalent graph permutation=0 Å']}

if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('run',type=Path)
    args=p.parse_args();print(json.dumps(audit(args.run),indent=2,ensure_ascii=False))
