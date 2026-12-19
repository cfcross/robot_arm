import sys,time
from pathlib import Path
import mujoco as mj
import mujoco.viewer
m=mj.MjModel.from_xml_path(str(Path(__file__).resolve().parents[1]/'mjcf/upper_body_visual.xml'))
d=mj.MjData(m)
mj.mj_forward(m,d)
with mujoco.viewer.launch_passive(m,d,show_left_ui=False,show_right_ui=False) as v:
    with v.lock():
        v.cam.type=mj.mjtCamera.mjCAMERA_FREE
        v.cam.lookat[:]=m.stat.center
        v.cam.distance=1.25
        v.cam.azimuth=104
        v.cam.elevation=-13
    t=time.monotonic()
    frames=0
    while v.is_running():
        v.sync()
        frames+=1
        if '--test' in sys.argv and time.monotonic()-t>7: break
        time.sleep(.03)
    print('Viewer sync',frames,'running',v.is_running())
    if '--test' in sys.argv: assert frames>5 and v.is_running()
time.sleep(.4)
