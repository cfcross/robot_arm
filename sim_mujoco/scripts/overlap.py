"""Sample overlapping AABBs by odd-even ray casting. Screening only."""
from components import *
import itertools
data=json.loads(OUT.read_text())['parts']
boxes=np.array([[r['bbox_min_mm'],r['bbox_max_mm']] for r in data])
def load(r):
    raw=(ROOT/'meshes/visual'/r['mesh_file']).read_bytes()
    return np.ndarray(((len(raw)-84)//50,3,3),'<f4',raw,96,(50,12,4)).astype(float)
def inside(points,t):
    v=t[:,0]
    e=t[:,1]-v
    f=t[:,2]-v
    h=np.cross([1,.1234567,.07654321],f)
    a=(e*h).sum(1)
    mask=abs(a)>1e-11
    h=h[mask]/a[mask,None]
    k=np.cross([1,.1234567,.07654321],e[mask])/-a[mask,None]
    n=np.cross(e[mask],f[mask])/-a[mask,None]
    def dot(x,y):return np.einsum('ijk,jk->ij',x,y)
    ans=[]
    for start in range(0,len(points),24):
        s=points[start:start+24,None,:]-v[mask]
        x=dot(s,h);y=dot(s,k)
        ans.extend(((x>=0)&(y>=0)&(x+y<=1)&(dot(s,n)>0)).sum(1)%2==1)
    return np.array(ans,dtype=bool)
rows=[]
grid=np.array(list(itertools.product([.1061,.3017,.5043,.7083,.9051],repeat=3)))
for i,j in itertools.combinations(range(len(boxes)),2):
    lo=np.maximum(boxes[i,0],boxes[j,0])
    hi=np.minimum(boxes[i,1],boxes[j,1])
    if min(hi-lo)<=0:continue
    points=lo+grid*(hi-lo)
    pts=points[inside(points,load(data[i]))]
    if len(pts):pts=pts[inside(pts,load(data[j]))]
    rows.append(dict(first=data[i]['mesh_file'],second=data[j]['mesh_file'],samples=len(points),hits=len(pts),example_mm=pts[0].tolist() if len(pts) else '—'))
save('overlap_screen.csv',rows)
print(len(rows),sum(r['hits']>0 for r in rows),sorted(rows,key=lambda r:-r['hits'])[:4])
