import csv,re,json
import numpy as np
from step_inspect import ROOT,STEP,OUT

def save(name,rows):
    with (ROOT/'parameters'/name).open('w',encoding='utf-8-sig',newline='') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)

def transforms(d):
    matrices={'':np.eye(4)}
    nodes={}
    for i,n in enumerate(d['tree']):
        path=n['path']
        parent=path.rsplit('/',1)[0]
        world=matrices[path]=np.vstack([n['world_mm'],[0,0,0,1]])
        nodes[path]=dict(id=f'C{i:02}',parent=nodes[parent]['id'] if parent else 'Not Applicable',
                         level=path.count('/')-1,world=world,local=np.linalg.inv(matrices[parent])@world)
    return nodes

if __name__=='__main__':
    d=json.loads(OUT.read_text())
    nodes=transforms(d)
    rows=[]
    names={}
    with STEP.open() as f:
        for line in f:
            match=re.match(r"(#\d+)=PRODUCT\('([^']*)'",line)
            if match:
                uid,raw=match.groups()
                cn=re.sub(r'\\X2\\([0-9A-F]+)\\X0\\',lambda m:bytes.fromhex(m[1]).decode('utf-16be'),raw)
                names.setdefault(cn,[]).append((uid,raw))
    for n in d['tree']:
        path=n['path']
        item=nodes[path]
        parts=[p for p in d['parts'] if p['instance_path']==path or p['instance_path'].startswith(path+'/')]
        masses=np.array([p['volume_mm3'] for p in parts])
        centroid=np.average([p['centroid_mm'] for p in parts],axis=0,weights=masses)
        if not n['synthetic']: uid,raw=names[n['product']].pop(0)
        else:
            parent=next(r for r in rows if r['component_id']==item['parent'])
            uid,raw=parent['product_id'],parent['raw_name']
        rows.append(dict(component_id=item['id'],product_id=uid,raw_name=raw,decoded=n['owner'],
          parent_id=item['parent'],level=item['level'],kind='Assembly' if n['children'] else 'Compound' if n['synthetic'] else 'Part',
          instance_path=path,local_mm=item['local'].tolist(),world_position_mm=item['world'][:3,3].tolist(),
          rotation=item['world'][:3,:3].tolist(),bbox_min_mm=np.min([p['bbox_min_mm'] for p in parts],axis=0).tolist(),
          bbox_max_mm=np.max([p['bbox_max_mm'] for p in parts],axis=0).tolist(),volume_sum_mm3=masses.sum(),
          geometric_centroid_mm=centroid.tolist(),rgb=sorted(set(tuple(p['color_rgb']) for p in parts)),
          solid_count=len(parts),source='STEP AP214 / XCAF / BRepGProp',evidence='Calculated'))
    save('cad_components.csv',rows)
    print(len(rows),'nodes',len(d['parts']),'solids',sum(p['valid'] for p in d['parts']),'valid',sum(p['closed'] for p in d['parts']),'closed')
