import os, sys, subprocess, json
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
if len(sys.argv)==1:
    for backend in ['egl','glfw']:
        if not subprocess.run([sys.executable,__file__,backend],env={**os.environ,'MUJOCO_GL':backend}).returncode:
            break
    else: raise RuntimeError('Render failed')
    sys.exit()

from build_mjcf import mj, D, XML, C, np
from PIL import Image
m=mj.MjModel.from_xml_path(str(XML))
d=mj.MjData(m)
mj.mj_forward(m,d)
out=ROOT/'output/screenshots'
out.mkdir(parents=True,exist_ok=True)
opt=mj.MjvOption()
opt.geomgroup[5]=0
views=[('01_模型整体透视图',112,-17,1.24,C),('02_模型正视图',90,0,1.16,C),
       ('03_模型侧视图',180,0,1.26,C),('04_模型后视图',270,0,1.16,C),
       ('05_X正侧机械臂细节',70,-12,.93,C+[.294,0,0]),
       ('06_X负侧机械臂细节',110,-12,.93,C-[.294,0,0]),('07_模型俯视图',90,-89.999,1.22,C)]
stats={}
with mj.Renderer(m,height=1000,width=1600) as renderer:
    for name,az,el,dist,target in views:
        camera=mj.MjvCamera()
        mj.mjv_defaultCamera(camera)
        camera.azimuth=az
        camera.elevation=el
        camera.distance=dist
        camera.lookat[:]=target
        renderer.update_scene(d,camera=camera,scene_option=opt)
        Image.fromarray(renderer.render()).save(out/(name+'.png'))
        renderer.enable_segmentation_rendering()
        seg=renderer.render()
        renderer.disable_segmentation_rendering()
        y,x=np.where((seg[:,:,1]==int(mj.mjtObj.mjOBJ_GEOM)) & (seg[:,:,0]!=m.geom('reference_floor').id))
        stats[name]=dict(fraction=len(x)/1600000,pixels=[int(x.min()),int(y.min()),int(x.max()),int(y.max())])
print(sys.argv[1],stats)
(ROOT/'docs/render.json').write_text(json.dumps(dict(backend=sys.argv[1],views=stats),ensure_ascii=False,indent=2))
