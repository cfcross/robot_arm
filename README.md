# 智臂康护 · 双臂机器人 MuJoCo 模型

本仓库保存 2026 年 12 月 9 日版上身装配的 STEP 源文件、静态 MJCF 模型和转换验证工具。M0 阶段用于查看双臂、夹爪、中央框架和立柱的几何关系。当前没有运动关节或执行器，不能用于实机控制。

![MuJoCo 双臂模型透视图](sim_mujoco/output/screenshots/01_模型整体透视图.png)

## 查看模型

在有图形桌面的电脑上，使用已安装 MuJoCo 3.4.0 的 Python 环境，从仓库根目录运行以下命令。

```bash
python sim_mujoco/scripts/view_mujoco.py
```

也可以下载[便携模型包](sim_mujoco/output/ZHB_M0_visual.zip)，解压后在解压目录运行 `python scripts/view_mujoco.py`。查看现成模型无需重新转换 STEP。

## 几何基线

|项目|M0 结果|
|---|---|
|源几何|193 个普通实体和 18 个含空腔实体|
|导出资产|211 个独立闭合 STL，共 836,590 个三角形|
|坐标|STL 保留 CAD 世界坐标和毫米单位，MJCF 缩放至米|
|MuJoCo|211 mesh、212 geom（含参考平面）、3 body（含 world）、0 joint|
|验收|13 项自动检查通过，几何综合审查仍为 PARTIAL|

原 CAD 中有 260 对实体存在共同内点，设计意图待机械组核实。26 个实体采用主色显示，未保留全部局部面色。arm_a 和 arm_b 是 CAD 分组，真实侧别、刚体归属和关节关系仍待确认。

## 数据与复现

- [STEP 源文件](12月9日版上身人形.step) · [MJCF](sim_mujoco/mjcf/upper_body_visual.xml) · [网格](sim_mujoco/meshes/visual/)
- [仿真工程说明](sim_mujoco/README.md) · [环境依赖](sim_mujoco/requirements.txt) · [复现流程](sim_mujoco/docs/05_项目复现说明.md)
- [装配审查](sim_mujoco/docs/02_STEP几何与装配审查.md) · [转换与验收](sim_mujoco/docs/03_MuJoCo转换与验收报告.md) · [自动检查结果](sim_mujoco/docs/validation.json)
- [逐实体清单](sim_mujoco/parameters/cad_parts.csv) · [参数需求工作簿](sim_mujoco/docs/04_URDF缺失参数与部门分工.xlsx) · [部门协调清单](sim_mujoco/docs/06_部门参数协调清单.md)

源文件在仓库根目录保留一份。克隆后如需执行完整几何验证，在 Linux 下先准备输入副本，并在已安装工程依赖的 Python 3.11 环境运行以下命令。

```bash
cd sim_mujoco
mkdir -p input logs
cp -n ../12月9日版上身人形.step input/
sha256sum -c input/sha256.txt && python scripts/validate_geometry.py --full
```

验证会更新映射表和验证结果。重新转换网格前请另存已回填的零件清单。文档中出现的原机绝对路径仅供追溯，请按本地克隆位置调整。
