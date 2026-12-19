import json, re
from pathlib import Path
import xml.etree.ElementTree as E
import numpy as np
import mujoco as mj

ROOT=Path(__file__).resolve().parents[1]
XML=ROOT/'mjcf/upper_body_visual.xml'
D=json.loads((ROOT/'docs/assembly.json').read_text())
C=np.mean(D['bbox_mm'],axis=0)*.001
def vec(v):
    return ' '.join(f'{x:.10g}' for x in v)

def build():
    model=E.Element('mujoco',model='ZHB M0 Visual')
    add=E.SubElement
    model.append(E.Comment(' VISUAL ONLY | NOT A VALIDATED ARTICULATED ROBOT | NOT FOR REAL ROBOT CONTROL '))
    add(model,'compiler',angle='radian',meshdir='../meshes/visual',inertiafromgeom='false',discardvisual='false')
    add(model,'statistic',center=vec(C),extent='1.08')
    vis=add(model,'visual')
    add(vis,'global',offwidth='1600',offheight='1000',azimuth='100',elevation='-14',fovy='35')
    add(vis,'quality',offsamples='4')
    add(vis,'headlight',ambient='.31 .31 .33',diffuse='.45 .45 .45',specular='.16 .16 .16')
    add(vis,'rgba',haze='.14 .19 .25 1')
    asset=add(model,'asset')
    add(asset,'texture',name='sky',type='skybox',builtin='gradient',rgb1='.10 .16 .24',rgb2='.29 .36 .44',width='512',height='512')
    world=add(model,'worldbody')
    opt=dict(contype='0',conaffinity='0')
    add(world,'geom',name='reference_floor',type='plane',pos=vec([*C[:2],.9]),size='0 0 .05',rgba='.21 .27 .34 1',group='5',**opt)
    add(world,'light',pos=vec(C+[.3,-.5,1]),dir='-.3 .5 -1',directional='true',diffuse='.30 .30 .28',specular='.12 .12 .12')
    add(world,'camera',name='overview',pos=vec(C+[0,-1.38,0]),xyaxes='1 0 0 0 0 1',fovy='34')
    arms={a:add(world,'body',name=a,pos='0 0 0') for a in ('arm_a','arm_b')}
    assets={}
    for r in D['parts']:
        name=r['mesh_file'][:-4]
        assets[name]=add(asset,'mesh',name=name,file=r['mesh_file'],scale='0.001 0.001 0.001')
        add(arms[r['arm']],'geom',name=name,type='mesh',mesh=name,rgba=vec([*r['color_rgb'],1]),**opt)
    shell={}
    while True:
        E.indent(model)
        E.ElementTree(model).write(XML,encoding='utf-8')
        try:
            m=mj.MjModel.from_xml_path(str(XML))
            break
        except ValueError as exc:
            name=re.search(r'arm_[ab]_\d{3}',str(exc))
            if not name or name[0] in shell or not re.search('volume|closed|inertia too small',str(exc),re.I): raise
            shell[name[0]]=str(exc)
            assets[name[0]].set('inertia','shell')
    (ROOT/'docs/shell.json').write_text(json.dumps(shell,indent=2))
    print('mesh geom body joint',m.nmesh,m.ngeom,m.nbody,m.njnt,'shell',list(shell))

if __name__=='__main__': build()
