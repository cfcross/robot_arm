from step_inspect import *
from components import save
from OCP.BRepClass3d import BRepClass3d_SolidClassifier
from OCP.gp import gp_Pnt
from OCP.TopAbs import TopAbs_IN
import csv
doc,reader,st,ct,root=read()
shapes={r['mesh_file']:world for r,local,world,product in solids(st,root,[])}
rows=[]
for row in csv.DictReader((ROOT/'parameters/overlap_screen.csv').open(encoding='utf-8-sig')):
    if not int(row['hits']):continue
    pt=gp_Pnt(*json.loads(row['example_mm']))
    for field in ['first','second']:
        row[field+'_inside_CAD']=BRepClass3d_SolidClassifier(shapes[row[field]],pt,1e-6).State()==TopAbs_IN
    rows.append(row)
save('overlap_cad.csv',rows)
print(len(rows),sum(r['first_inside_CAD'] and r['second_inside_CAD'] for r in rows))
