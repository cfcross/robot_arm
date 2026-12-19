import csv, json, gc
import trimesh
from OCP.BRepMesh import BRepMesh_IncrementalMesh
from OCP.BRepTools import BRepTools
from OCP.StlAPI import StlAPI_Writer
from step_inspect import ROOT, OUT, read, solids

LINEAR = 0.2
ANGLE = 0.35
CAP = 3000000
MESHES = ROOT/'meshes/visual'
CSV = ROOT/'parameters/cad_parts.csv'
FIELDS = 'mesh_file arm instance_path product_name_cn solid_index triangles watertight volume_mm3 bbox_min_mm bbox_max_mm center_mm color_rgb link_assignment notes'.split()

def mesh_one(shape,path,linear):
    mesher = BRepMesh_IncrementalMesh(shape,linear,False,ANGLE,False)
    assert mesher.IsDone(),path
    writer = StlAPI_Writer()
    writer.ASCIIMode = False
    assert writer.Write(shape,str(path)),path
    del mesher,writer
    BRepTools.Clean_s(shape)
    mesh = trimesh.load_mesh(path,process=True)
    n = len(mesh.faces)
    assert n and path.stat().st_size==84+50*n,path
    return dict(triangles=n,watertight=bool(mesh.is_watertight),volume_mm3=abs(float(mesh.volume)))

def convert(linear):
    doc,reader,st,ct,root = read()
    data = json.loads(OUT.read_text())
    tree = []
    rows = []
    for row,(_,local,world,product) in zip(data['parts'],solids(st,root,tree),strict=True):
        assert all(row[k]==v for k,v in _.items())
        row.update(mesh_one(world,MESHES/row['mesh_file'],linear))
        rows.append({k:row.get(k,'') for k in FIELDS})
        del local,world,product
        gc.collect()
    assert tree==data['tree']
    return rows

if __name__=='__main__':
    attempts = {}
    for linear in (LINEAR,0.5):
        rows = convert(linear)
        attempts[linear] = sum(r['triangles'] for r in rows)
        if attempts[linear]<=CAP:
            break
    with CSV.open('w',encoding='utf-8-sig',newline='') as f:
        writer = csv.DictWriter(f,fieldnames=FIELDS,lineterminator='\n')
        writer.writeheader()
        writer.writerows(rows)
    stats = dict(attempts=attempts,linear_mm=linear,angle_rad=ANGLE,closed=sum(r['watertight'] for r in rows))
    print(stats)
    (ROOT/'docs/mesh_stats.json').write_text(json.dumps(stats,indent=2))
