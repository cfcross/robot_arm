from pathlib import Path
from collections import Counter
import json, hashlib
from OCP.STEPCAFControl import STEPCAFControl_Reader
from OCP.IFSelect import IFSelect_RetDone
from OCP.XCAFDoc import XCAFDoc_DocumentTool as Tools, XCAFDoc_ColorSurf, XCAFDoc_ColorGen
from OCP.TDocStd import TDocStd_Document
from OCP.TCollection import TCollection_ExtendedString
from OCP.TDataStd import TDataStd_Name
from OCP.TDF import TDF_Label
from OCP.collections import Sequence_TDF_Label as TDF_LabelSequence
from OCP.TopLoc import TopLoc_Location
from OCP.TopExp import TopExp_Explorer
from OCP.TopAbs import TopAbs_SOLID, TopAbs_FACE
from OCP.Bnd import Bnd_Box
from OCP.BRepBndLib import BRepBndLib
from OCP.Quantity import Quantity_Color, Quantity_TOC_sRGB

ROOT = Path(__file__).resolve().parents[1]
STEP = ROOT/'input/12月9日版上身人形.step'
SHA = 'fd59840e667d0107afaa32766a190231877790bb6ace0d6bb0e63f06cd3af9d9'
ARMS = {'夹爪人形':'arm_a','夹爪人形 (1)':'arm_b'}
OUT = ROOT/'docs/assembly.json'

def name(label):
    attr = TDataStd_Name()
    return attr.Get().ToExtString() if label.FindAttribute(TDataStd_Name.GetID_s(),attr) else ''

def children(shape, kind):
    exp = TopExp_Explorer(shape,kind)
    while exp.More():
        yield exp.Current()
        exp.Next()

def bbox(shape):
    box = Bnd_Box()
    BRepBndLib.AddOptimal_s(shape,box,False,False)
    if box.IsVoid():
        raise ValueError("empty bounding box")
    p, q = box.CornerMin(), box.CornerMax()
    return [p.X(), p.Y(), p.Z()], [q.X(), q.Y(), q.Z()]

def read():
    with STEP.open('rb') as f:
        assert hashlib.file_digest(f,'sha256').hexdigest()==SHA
    doc = TDocStd_Document(TCollection_ExtendedString('MDTV-XCAF'))
    reader = STEPCAFControl_Reader()
    reader.SetNameMode(True)
    reader.SetColorMode(True)
    assert reader.ReadFile(str(STEP))==IFSelect_RetDone and reader.Transfer(doc)
    st,ct = Tools.ShapeTool_s(doc.Main()),Tools.ColorTool_s(doc.Main())
    roots = TDF_LabelSequence()
    st.GetFreeShapes(roots)
    assert roots.Length()==1
    return doc,reader,st,ct,roots.Value(1)

def walk(st,label,loc=TopLoc_Location(),path='',index=0):
    product = label
    if st.IsReference_s(label):
        product = TDF_Label()
        assert st.GetReferredShape_s(label,product)
        loc = loc.Multiplied(st.GetLocation_s(label))
    p = name(product)
    path += f'/{index}:{name(label)}'
    seq = TDF_LabelSequence()
    st.GetComponents_s(product,seq)
    t = loc.Transformation()
    node = dict(path=path,instance=name(label),product=p,
                world_mm=[[t.Value(i,j) for j in range(1,5)] for i in range(1,4)],
                children=seq.Length())
    yield node,product,loc
    for i in range(1,seq.Length()+1):
        yield from walk(st,seq.Value(i),loc,path,i)

def color(ct,shape):
    c = Quantity_Color()
    for k in (XCAFDoc_ColorSurf,XCAFDoc_ColorGen):
        if ct.GetColor(shape,k,c):
            return tuple(round(v,8) for v in c.Values(Quantity_TOC_sRGB))

def solids(st,root,tree):
    counts = Counter()
    owners = {}
    for node,product,loc in walk(st,root):
        tree.append(node)
        node['synthetic'] = node['product']=='COMPOUND' and node['instance'].startswith('=>')
        node['direct_solids'] = 0
        depth = node['path'].count('/')
        if depth==2:
            arm = ARMS[node['product']]
        owner = owners[node['path'].rsplit('/',1)[0]] if node['synthetic'] else node['product']
        owners[node['path']] = owner
        node['owner'] = owner
        if node['children']:
            continue
        shape = st.GetShape_s(product)
        for local in children(shape,TopAbs_SOLID):
            node['direct_solids']+=1
            idx = counts[arm]
            counts[arm]+=1
            yield dict(mesh_file=f'{arm}_{idx:03}.stl',arm=arm,instance_path=node['path'],
                       product_name_cn=owner,solid_index=idx),local,local.Moved(loc),shape

def expected():
    paths = [('root',)]
    for a,n in ARMS.items():
        b = int(n=='arm_b')
        parent = ('root',a)
        paths.append(parent)
        for prefix,ids in [('大臂内外旋 new',[2,1]),('肩关节舵机侧摆',[5,4,3,3,2]),('肩关节舵机俯仰',[2])]:
            for i in ids:
                paths.append(parent+(f'{prefix} ({i+b})',))
        paths.append(paths[-1]+(f'单轴舵机-模型.STEP ({2+b})',))
    return Counter(paths)

def main():
    import re,csv
    from OCP.BRepCheck import BRepCheck_Analyzer
    from OCP.BRepGProp import BRepGProp
    from OCP.GProp import GProp_GProps
    from OCP.BRepAdaptor import BRepAdaptor_Surface
    from OCP.GeomAbs import GeomAbs_Cylinder
    from OCP.TopoDS import TopoDS
    from OCP.TopAbs import TopAbs_REVERSED,TopAbs_SHELL
    from OCP.BRep import BRep_Tool
    counts=Counter()
    with STEP.open() as f:
        for line in f:
            key=line.partition('=')[2].partition('(')[0]
            if key in 'PRODUCT NEXT_ASSEMBLY_USAGE_OCCURRENCE MANIFOLD_SOLID_BREP BREP_WITH_VOIDS COLOUR_RGB KINEMATIC_JOINT KINEMATIC_PAIR REVOLUTE_PAIR PRISMATIC_PAIR MATERIAL_DESIGNATION'.split():
                counts[key]+=1
    print(counts,flush=True)
    assert counts['MANIFOLD_SOLID_BREP']==193 and counts['BREP_WITH_VOIDS']==18
    doc,reader,st,ct,root = read()
    file=(ROOT/'parameters/cylinders.csv').open('w',encoding='utf-8-sig')
    w=csv.writer(file,lineterminator=chr(10))
    w.writerow(['solid','face','axis_point_mm','axis_direction','radius_mm','u_span_rad','v_min_mm','v_max_mm','inner_candidate'])
    tree,parts = [],[]
    for row,local,world,shape in solids(st,root,tree):
        rgb = color(ct,local) or color(ct,shape)
        faces = Counter(filter(None,(color(ct,f) for f in children(local,TopAbs_FACE))))
        bounds = bbox(world)
        row.update(bbox_min_mm=bounds[0],bbox_max_mm=bounds[1],
                   center_mm=[(x+y)/2 for x,y in zip(*bounds)],
                   color_rgb=rgb or (faces.most_common(1)[0][0] if faces else (0.65,)*3),
                   solid_rgb=rgb,face_colors=faces.most_common())
        prop=GProp_GProps()
        BRepGProp.VolumeProperties_s(world,prop,1e-7)
        row.update(volume_mm3=prop.Mass(),centroid_mm=prop.CentreOfMass().Coord(),
                   valid=BRepCheck_Analyzer(world).IsValid(),
                   closed=all(BRep_Tool.IsClosed_s(shell) for shell in children(world,TopAbs_SHELL)))
        for i,face in enumerate(children(world,TopAbs_FACE)):
            a=BRepAdaptor_Surface(TopoDS.Face(face))
            if a.GetType()==GeomAbs_Cylinder:
                cyl=a.Cylinder()
                w.writerow([row['mesh_file'][:-4],i,cyl.Location().Coord(),cyl.Axis().Direction().Coord(),cyl.Radius(),a.LastUParameter()-a.FirstUParameter(),a.FirstVParameter(),a.LastVParameter(),face.Orientation()==TopAbs_REVERSED])
        parts.append(row)
    file.close()
    actual,stack = Counter(),[]
    for node in tree:
        stack[node['path'].count('/')-1:] = [node['product']]
        if not node['synthetic']:
            actual[tuple(stack)] += 1
        print(node['path'],node['product'])
    diff = dict(missing=list((expected()-actual).elements()),extra=list((actual-expected()).elements()))
    root_count = sum(1 for _ in children(st.GetShape_s(root),TopAbs_SOLID))
    data = dict(records=counts,root_solids=root_count,tree=tree,parts=parts,bbox_mm=bbox(st.GetShape_s(root)),diff=diff)
    OUT.write_text(json.dumps(data,ensure_ascii=False,indent=2))
    print(diff,len(parts),data['bbox_mm'],Counter(str(p['solid_rgb']) for p in parts))
    assert len(parts)==root_count==211 and not any(diff.values())

if __name__=='__main__':
    main()
