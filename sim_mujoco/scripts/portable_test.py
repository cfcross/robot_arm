"""Re-load only formal XML and STL assets, from a separately unpacked copy in an independent Python process."""
from pathlib import Path
import zipfile, subprocess,sys,os
root=Path(__file__).resolve().parents[1]
paths=[root/'mjcf/upper_body_visual.xml',root/'scripts/view_mujoco.py',*sorted((root/'meshes/visual').glob('*.stl'))]
package=root/'output/ZHB_M0_visual.zip'
with zipfile.ZipFile(package,'w',zipfile.ZIP_DEFLATED) as archive:
    for p in paths: archive.write(p,p.relative_to(root))
    archive.writestr('README.txt','VISUAL ONLY\nNOT A VALIDATED ARTICULATED ROBOT\nNOT FOR REAL ROBOT CONTROL\nMuJoCo 3.4.0\nExtract first, then run python scripts/view_mujoco.py\n')
with zipfile.ZipFile(package) as archive:
    assert not archive.testzip()
    for p in paths: assert archive.read(str(p.relative_to(root)))==p.read_bytes()
    archive.extractall(root/'logs/portable')
subprocess.run([sys.executable,'-I','-c',"""
import mujoco as mj
m=mj.MjModel.from_xml_path('mjcf/upper_body_visual.xml')
d=mj.MjData(m)
mj.mj_forward(m,d)
print(m.nmesh,m.ngeom,m.nbody,m.njnt,m.nq,m.nv,m.nu)
assert (m.nmesh,m.ngeom,m.nbody,m.njnt,m.nq,m.nv,m.nu)==(211,212,3,0,0,0,0)
"""],cwd=root/'logs/portable',check=True)
