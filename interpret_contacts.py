"""Summarize the observed contacts and fixed-frame atom deviations for seed 11."""
import argparse,csv,json
from pathlib import Path
import numpy as np
from rdkit import Chem
from pilot import coords_by_model
from verify_pilot import ops_from

def main():
    p=argparse.ArgumentParser(description=__doc__);p.add_argument('run',type=Path);args=p.parse_args();root=args.run
    pre=root/'prepared'
    inp=json.loads((pre/'inputs.json').read_text()); ref_contacts=set(json.loads((root/'protocol.json').read_text())['crystal_contacts'])
    m=Chem.SDMolSupplier(str(pre/'crystal_aba.sdf'))[0]; ref=m.GetConformer().GetPositions()
    atom_ids=inp['atom_names']; maps=ops_from(m)
    indices={}
    for line in (pre/'input_aba.pdbqt').read_text().splitlines():
        if line.startswith('REMARK INDEX MAP'):
            v=list(map(int,line.split()[3:])); indices.update({a-1:b for a,b in zip(v[::2],v[1::2]) if a<=len(ref)})
    out={}
    for arm in ('A','B'):
        path=root/arm/'11'
        with (path/'metrics.csv').open() as f: row=next(csv.DictReader(f))
        pose=coords_by_model(path/'poses.pdbqt',indices)[0]
        opts=pose[maps]; d2=((opts-ref)**2).sum(-1); opt=d2[d2.mean(1).argmin()]
        seen=set(row['contact_residues'].split(';')) if row['contact_residues'] else set()
        assert abs(np.sqrt(opt.mean())-float(row['rmsd_A']))<1e-9
        out[arm]={'rmsd_A':float(row['rmsd_A']),'Jaccard':float(row['contact_jaccard']),
          'reference_contacts_n':len(ref_contacts),'predicted_contacts_n':len(seen),'shared_n':len(seen&ref_contacts),
          'reference_contacts_missing':sorted(ref_contacts-seen),'new_contacts':sorted(seen-ref_contacts),
          'atom_deviation_A':{a:float(y) for a,y in zip(atom_ids,np.sqrt(opt))}}
    print(json.dumps({'seed':11,'rank':1,'contact_definition':'any heavy atom within 4 A; proximity, not proof of bonding','arms':out}, indent=2,ensure_ascii=False))

if __name__=='__main__': main()
