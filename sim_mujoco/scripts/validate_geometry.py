from build_mjcf import ROOT, XML, D, mj, np, json
from components import save,transforms
from step_inspect import SHA, STEP
import hashlib,csv,sys,itertools
from collections import Counter
import xml.etree.ElementTree as ET
TOL=1.0  # mm, M0 original tolerance, 5x chordal error
FLOAT_TOL=.01 # mm, STL to MuJoCo float32
def bounds(v):
    return np.array([v.min(0),v.max(0)])
def overall(boxes):
    return np.array([np.min(np.array(boxes)[:,0],0),np.max(np.array(boxes)[:,1],0)])
def main():
    result={}
    def test(name,ok,actual):
        result[name]=dict(status='PASS' if ok else 'FAIL',actual=actual)
    hashes=[hashlib.sha256(f.read_bytes()).hexdigest() for f in (ROOT.parent/STEP.name,STEP)]
    test('hash',hashes==[SHA,SHA],hashes)
    m=mj.MjModel.from_xml_path(str(XML))
    d=mj.MjData(m)
    mj.mj_forward(m,d)
    cnt={k:getattr(m,k) for k in 'nmesh ngeom nbody njnt nq nv nu'.split()}
    test('compile',list(cnt.values())==[211,212,3,0,0,0,0],cnt)
    test('finite',all(np.isfinite(x).all() for x in [m.mesh_vert,d.geom_xpos,d.geom_xmat,m.geom_rgba,m.mesh_quat,m.mesh_pos]),'mesh,geom')
    nodes=transforms(D)
    meshes=ROOT/'meshes/visual'
    meta={r['mesh_file']:r for r in csv.DictReader((ROOT/'parameters/cad_parts.csv').open(encoding='utf-8-sig'))}
    paths=set(p.name for p in meshes.glob('*.stl'))
    test('coverage',paths==set(meta)=={r['mesh_file'] for r in D['parts']} and len(paths)==D['root_solids']==211 and not any(D['diff'].values()),len(paths))
    cad=[]; stl=[]; mjb=[]; rows=[]; arms=Counter(); faces=Counter()
    for r in D['parts']:
        f=r['mesh_file']
        name=f[:-4]
        node=nodes[r['instance_path']]
        raw=(meshes/f).read_bytes()
        n=int.from_bytes(raw[80:84],'little')
        assert n==int(meta[f]['triangles'])>0 and len(raw)==84+50*n
        tri=np.ndarray((n,3,3),dtype='<f4',buffer=raw,offset=96,strides=(50,12,4))
        b=bounds(tri.reshape(-1,3))
        g=m.geom(name).id
        i=m.geom_dataid[g]
        assert i==m.mesh(name).id and m.geom_bodyid[g]==m.body(r['arm']).id
        a,k=m.mesh_vertadr[i],m.mesh_vertnum[i]
        v=(m.mesh_vert[a:a+k]@d.geom_xmat[g].reshape(3,3).T+d.geom_xpos[g])*1000
        fa=m.mesh_faceadr[i]
        assert n==m.mesh_facenum[i]
        compiled=v[m.mesh_face[fa:fa+n]]
        # Compiled face order is checked explicitly, allowing cyclic start vertex changes.
        err=np.linalg.norm(compiled-tri,axis=2).max()
        if err>FLOAT_TOL:
            err=np.min([np.linalg.norm(compiled-np.roll(tri,j,axis=1),axis=2).max(1) for j in range(3)],axis=0).max()
        c=np.array([r['bbox_min_mm'],r['bbox_max_mm']])
        z=bounds(v)
        center=np.linalg.norm(z.mean(0)-c.mean(0))
        dev=max(abs(z-c).max(),abs(b-c).max())
        ok=(dev<=TOL and center<=TOL and err<=FLOAT_TOL and
            np.allclose(m.geom_rgba[g,:3],r['color_rgb']) and not m.geom_contype[g] and not m.geom_conaffinity[g])
        cad.append(c); stl.append(b); mjb.append(z)
        arms[r['arm']]+=1; faces[r['arm']]+=n
        rows.append(dict(component_id=node['id'],product=r['product_name_cn'],instance_path=r['instance_path'],
            mesh='meshes/visual/'+f,coordinates='CAD world mm baked',scale='MJCF x0.001',geom=name,
            world_from_product_mm=node['world'].tolist(),rgb=r['color_rgb'],vertices=int(k),triangles=n,
            cad_bbox=c.tolist(),stl_bbox=b.tolist(),mj_bbox_mm=z.tolist(),max_bound_mm=dev,
            center_error_mm=center,vertex_error_mm=err,status='PASS' if ok else 'FAIL'))
    save('component_mapping.csv',rows)
    boxes=np.array([D['bbox_mm'],overall(stl),overall(mjb)])
    test('bbox_mm',np.max(abs(boxes-boxes[0]))<=TOL,boxes.tolist())
    test('components',all(r['status']=='PASS' for r in rows),{key:max(r[key] for r in rows) for key in ['center_error_mm','max_bound_mm','vertex_error_mm']})
    test('arms',arms=={'arm_a':105,'arm_b':106},dict(solids=arms,triangles=faces,vertices=sum(r['vertices'] for r in rows)))
    test('rotation',all(abs(np.linalg.det(n['world'][:3,:3])-1)<1e-8 for n in nodes.values()),len(nodes))
    overlaps=[]
    for i,j in itertools.combinations(range(len(cad)),2):
        x,y=cad[i],cad[j]
        size=np.minimum(x[1],y[1])-np.maximum(x[0],y[0])
        if min(size)>0:
            overlaps.append([rows[i]['geom'],rows[j]['geom'],float(size.prod()/((x[1]-x[0]).prod()+(y[1]-y[0]).prod()-size.prod()))])
    test('duplicate_bbox',not any(o[2]>.999999 for o in overlaps),sorted(overlaps,key=lambda o:-o[2])[:8])
    test('watertight',all(r['watertight']=='True' for r in meta.values()),sum(r['watertight']=='True' for r in meta.values()))
    test('valid_cad',all(r['valid'] and r['closed'] for r in D['parts']),len(D['parts']))
    repeated={}
    for arm,number in [('arm_a',3),('arm_b',4)]:
        groups={}
        for r,box in zip(D['parts'],mjb):
            if r['arm']==arm and r['product_name_cn']==f'肩关节舵机侧摆 ({number})':
                groups.setdefault(r['instance_path'],[]).append(box)
        centers=[overall(b).mean(0) for b in groups.values()]
        repeated[arm]=dict(paths=list(groups),centers_mm=[v.tolist() for v in centers],distance_mm=float(np.linalg.norm(centers[0]-centers[1])))
    test('instances',all(len(v['paths'])==2 and v['distance_mm']>1 for v in repeated.values()),repeated)
    if '--full' in sys.argv:
        from PIL import Image
        render=json.loads((ROOT/'docs/render.json').read_text())
        for name in render['views']:
            Image.open(ROOT/'output/screenshots'/(name+'.png')).verify()
        test('render',len(render['views'])>=6 and min(x['fraction'] for x in render['views'].values())>.01,render)
    (ROOT/'docs/validation.json').write_text(json.dumps(result,ensure_ascii=False,indent=2))
    print(result)
    if any(v['status']=='FAIL' for v in result.values()): sys.exit(1)
if __name__=='__main__': main()
