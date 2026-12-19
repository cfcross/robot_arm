# 智臂康护 M0 静态双臂模型

VISUAL ONLY  
NOT A VALIDATED ARTICULATED ROBOT  
NOT FOR REAL ROBOT CONTROL

Ubuntu 22.04.5，Conda zhb_mujoco，Python 3.11.18，MuJoCo 3.4.0，cadquery-ocp 8.0.1.1.0。完整清单见 requirements.txt。工程 /home/ljc/Projects/外骨骼/sim_mujoco，原件 /home/ljc/Projects/外骨骼/12月9日版上身人形.step。复制件位于 input/。查看时只需 MuJoCo 与 XML、网格和启动脚本，便携包 output/ZHB_M0_visual.zip 已独立复测。

## 查看

```bash
cd /home/ljc/Projects/外骨骼/sim_mujoco
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate zhb_mujoco
python scripts/view_mujoco.py
```

鼠标调整视角，关闭窗口退出。可在命令末尾加 --test 做约七秒自动退出检查。若 Wayland 有窗口位置警告，使用 env -u WAYLAND_DISPLAY XDG_SESSION_TYPE=x11 python scripts/view_mujoco.py。本机 X11 实测成功。

## 复现

完整复现见 [操作说明](docs/05_项目复现说明.md)。在工程根目录运行下列命令。重新转换会写入同名资产和 cad_parts.csv，先另存已回填的表格。只需复核时运行最后一行即可。

```bash
bash scripts/stage.sh step_inspect
bash scripts/stage.sh count_audit
bash scripts/stage.sh components
bash scripts/stage.sh step_to_meshes
bash scripts/stage.sh build_mjcf
bash scripts/stage.sh render_views
bash scripts/stage.sh validate_geometry --full
```

[模型](mjcf/upper_body_visual.xml) 和 [网格目录](meshes/visual/) 必须保持相对路径。查看 [组件映射](parameters/component_mapping.csv)、[验收报告](docs/03_MuJoCo转换与验收报告.md)、[实图](output/screenshots/)、[参数工作簿](docs/04_URDF缺失参数与部门分工.xlsx)、[部门清单](docs/06_部门参数协调清单.md)。01_STEP转MuJoCo转换报告.md 保留早期中止历史，以本轮 02、03 为准。

当前断点为机械组确认基准、刚体分组、运动副、零位与限位。中央件归在 arm_b 仅表示 CAD 来源。260 对共同内点待核，26 个实体简化为主色，未建立真实碰撞、关节、质量、控制或 URDF。