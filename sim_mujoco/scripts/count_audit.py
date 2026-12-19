"""Read-only diagnosis of the 193 vs 211 count, for the pinned STEP only."""
from step_inspect import STEP, SHA, OUT
import re, hashlib, json, math
from collections import Counter

raw=STEP.read_bytes()
assert hashlib.sha256(raw).hexdigest()==SHA
s=raw.decode()
d=json.loads(OUT.read_text())
kinds=dict(re.findall(r'(#\d+)=(MANIFOLD_SOLID_BREP|BREP_WITH_VOIDS)\(',s))
reps=re.findall(r"(#\d+)=ADVANCED_BREP_SHAPE_REPRESENTATION\('([^']*)',\(([^)]*)\)",s)
nodes=[n for n in d['tree'] if not n['children']]
seen=[]
print('| XCAF 实例路径 | STEP 表示 | 普通实体 | 含空腔实体编号 | SOLID |')
print('|---|---|---:|---|---:|')
# This export orders shape representations and XCAF leaves in the same sequence.
for node,(rep,name,items) in zip(nodes,reps,strict=True):
    name=re.sub(r'\\X2\\([0-9A-F]+)\\X0\\',lambda m:bytes.fromhex(m[1]).decode('utf-16be'),name)
    ids=re.findall(r'#\d+',items)
    assert name==node['owner'] and len(ids)==node['direct_solids']
    seen.extend(ids)
    voids=[i for i in ids if kinds[i]=='BREP_WITH_VOIDS']
    print('|',node['path'],'|',rep,'|',len(ids)-len(voids),'|',', '.join(voids) or '—','|',len(ids),'|')
assert Counter(seen)==Counter(kinds.keys())
print('\nSTEP 各表示内引用的实体编号逐一核对，无遗漏、无重复。',dict(Counter(kinds.values())))
print('\n## 重名实例的 OCC 包围盒中心（mm）\n')
for arm in ('arm_a','arm_b'):
    parts=[p for p in d['parts'] if p['arm']==arm]
    print(arm,len(parts),'个 SOLID\n')
    groups={}
    for p in parts:
        groups.setdefault(p['instance_path'],[]).append(p)
    for name,count in Counter(g[0]['product_name_cn'] for g in groups.values()).items():
        if count!=2: continue
        centers=[]
        for path,g in groups.items():
            if g[0]['product_name_cn']!=name: continue
            c=[(min(p['bbox_min_mm'][i] for p in g)+max(p['bbox_max_mm'][i] for p in g))/2 for i in range(3)]
            centers.append(c)
            print('-',path,tuple(round(v,6) for v in c))
        print('\n中心间距 %.6f mm\n'%math.dist(*centers))
