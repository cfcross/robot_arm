# 12 月 12 日恢复检查（步骤 1 中止）

**实体数断言失败。** 原条件为 193。XCAF 根形状直接遍历和叶实例累计均为 211，arm_a 对应夹爪人形（105），arm_b 对应夹爪人形 (1)（106）。21 个产品、20 条装配关系与原装配树相符，产品路径多重集差异为空。完整路径、累计变换、颜色、逐实体和整体包围盒见 [assembly.json](assembly.json)。其中 mesh_file 仅为计划名称。

本次 free -g 与磁盘检查如下，环境版本与下方首次记录一致，未变更包。
```
               total        used        free      shared  buff/cache   available
内存：         30          24           0           1           6           4
交换：         15          15           0
/dev/nvme0n1p7  467G  190G  254G   43% /home
```

## 兼容性和脚本

已按指定修复将 Bnd_Box.Get() 换为 IsVoid 检查及 CornerMin、CornerMax 的 X/Y/Z。旧错误为 TypeError: Unregistered type : Bnd_Box::Limits。先测 10×20×30 盒子，得到 [0,0,0]、[10,20,30]，精确相等。新增授权下的额外替换为零。step_inspect.py 相对于备份 +13/-7，修复父产品归属、读取两角、独立统计根形状。新增 stage.sh 做阶段前后哈希和资源检查，count_audit.py 只分析本文件与 assembly.json 的计数。未改网格脚本。

## 差异逐项核对

193 只统计显式 MANIFOLD_SOLID_BREP。另有 18 个 BREP_WITH_VOIDS，每个含空腔的实体计一次。依据本文件中 ADVANCED_BREP_SHAPE_REPRESENTATION 与 XCAF 叶节点的顺序、名称和数量逐项比对，所有实体引用的多重集等于源文件两类实体编号的并集。两个同名产品以各自的出现顺序列出。4 个 COMPOUND 的直接父产品见路径倒数第二段，分别包含 8、16、8、15 个 SOLID，已计入总数。颜色除 4 个 COLOUR_RGB 外另有 #2646 预定义白色。

| XCAF 实例路径 | STEP 表示 | 普通实体 | 含空腔实体编号 | SOLID |
|---|---|---:|---|---:|
| /0:root/1:夹爪人形 (1)/1:大臂内外旋 new (3) | #36802 | 10 | #38673 | 11 |
| /0:root/1:夹爪人形 (1)/2:大臂内外旋 new (2) | #89321 | 10 | #91185 | 11 |
| /0:root/1:夹爪人形 (1)/3:肩关节舵机侧摆 (6) | #141798 | 10 | #143662 | 11 |
| /0:root/1:夹爪人形 (1)/4:肩关节舵机侧摆 (5) | #194287 | 11 | #196811 | 12 |
| /0:root/1:夹爪人形 (1)/5:肩关节舵机侧摆 (4) | #247436 | 11 | #249960 | 12 |
| /0:root/1:夹爪人形 (1)/6:肩关节舵机侧摆 (4) | #300597 | 11 | #303121 | 12 |
| /0:root/1:夹爪人形 (1)/7:肩关节舵机侧摆 (3) | #353734 | 11 | #356258 | 12 |
| /0:root/1:夹爪人形 (1)/8:肩关节舵机俯仰 (3)/1:单轴舵机-模型.STEP (3) | #455796 | 1 | — | 1 |
| /0:root/1:夹爪人形 (1)/8:肩关节舵机俯仰 (3)/2:=>[0:1:1:12] | #406895 | 6 | #409610, #455785 | 8 |
| /0:root/1:夹爪人形 (1)/9:=>[0:1:1:13] | #36 | 16 | — | 16 |
| /0:root/2:夹爪人形/1:大臂内外旋 new (2) | #495388 | 10 | #497252 | 11 |
| /0:root/2:夹爪人形/2:大臂内外旋 new (1) | #547889 | 10 | #549753 | 11 |
| /0:root/2:夹爪人形/3:肩关节舵机侧摆 (5) | #600366 | 10 | #602230 | 11 |
| /0:root/2:夹爪人形/4:肩关节舵机侧摆 (4) | #652855 | 11 | #655379 | 12 |
| /0:root/2:夹爪人形/5:肩关节舵机侧摆 (3) | #706004 | 11 | #708528 | 12 |
| /0:root/2:夹爪人形/6:肩关节舵机侧摆 (3) | #759165 | 11 | #761689 | 12 |
| /0:root/2:夹爪人形/7:肩关节舵机侧摆 (2) | #812302 | 11 | #814826 | 12 |
| /0:root/2:夹爪人形/8:肩关节舵机俯仰 (2)/1:单轴舵机-模型.STEP (2) | #914364 | 1 | — | 1 |
| /0:root/2:夹爪人形/8:肩关节舵机俯仰 (2)/2:=>[0:1:1:24] | #865463 | 6 | #868178, #914353 | 8 |
| /0:root/2:夹爪人形/9:=>[0:1:1:25] | #460739 | 15 | — | 15 |

STEP 各表示内引用的实体编号逐一核对，无遗漏、无重复。 {'MANIFOLD_SOLID_BREP': 193, 'BREP_WITH_VOIDS': 18}

## 重名实例的 OCC 包围盒中心（mm）

arm_a 105 个 SOLID

- /0:root/2:夹爪人形/5:肩关节舵机侧摆 (3) (2791.85, -0.762478, 1081.3175)
- /0:root/2:夹爪人形/6:肩关节舵机侧摆 (3) (2954.125, -0.55, 1090.9925)

中心间距 162.563300 mm

arm_b 106 个 SOLID

- /0:root/1:夹爪人形 (1)/5:肩关节舵机侧摆 (4) (3456.4, -0.762478, 1081.3175)
- /0:root/1:夹爪人形 (1)/6:肩关节舵机侧摆 (4) (3294.125, -0.55, 1090.9925)

中心间距 162.563300 mm


重复项编号与本次提示中的两臂对应关系相反，和初始装配树一致。每个重名实例有 12 个实体，上表中心取其合并包围盒。这里只验证了 OCC 空间分离。观察到整体 XYZ 尺寸约 938.912 × 180.384 × 426.000 mm，两臂沿 X 分开，Z 可能为竖直轴，未经机械组确认。

## 结果和复现

输入两份文件在步骤前后及差异分析后哈希均与首次记录一致。实体数检查 FAIL，步骤 2 至 6 未执行。未计算 MuJoCo 世界坐标误差，无 STL、MJCF、CSV、validation.json、截图或提交。建议后续按 193+18 核对，保留全部几何。本次未放宽断言。

以下为本次主要操作和复现命令。脚本为已编辑版本，备份保留于 logs。检查会按原条件以 AssertionError 结束，之后单独运行诊断。
```bash
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
free -g
df -h /home/ljc
sha256sum -c input/sha256.txt
git status --short
cp -n scripts/step_inspect.py logs/step_inspect.py.bak
cp -n scripts/step_to_meshes.py logs/step_to_meshes.py.bak
cp -n docs/01*md logs/previous.md
PYTHONPATH=scripts python - <<'PY'
from step_inspect import bbox
from OCP.BRepPrimAPI import BRepPrimAPI_MakeBox
b=bbox(BRepPrimAPI_MakeBox(10,20,30).Shape())
print(b)
assert b==([0,0,0],[10,20,30])
PY
bash scripts/stage.sh step_inspect
```

```bash
git diff --no-index --stat logs/step_inspect.py.bak scripts/step_inspect.py || test $? = 1
grep -m1 DRAUGHTING_PRE_DEFINED_COLOUR input/*.step
python scripts/count_audit.py | tee logs/count_audit.log
sha256sum -c input/sha256.txt
```

---

# 附录 · 首次运行历史（以下中止原因已修复，勿重复安装）

# STEP 转 MuJoCo 转换报告（步骤 1 中止）

Ubuntu 22.04.5，用户 ljc。用户提供的配置为 RTX 5060 Laptop 8GB、ROS2 Humble。未调用 ROS 或测试显卡。独立环境 zhb_mujoco，Python 3.11.18，MuJoCo 3.4.0，cadquery-ocp 8.0.1.1.0（OCP 8.0.1.1），trimesh 5.2.4，NumPy 2.4.6。OCP 导入成功，未安装 pythonocc-core。

```
               total        used        free      shared  buff/cache   available
内存：         30          23           0           2           6           5
交换：         15          14           0
/dev/nvme0n1p7  467G  188G  256G   43% /home
```

## 输入与检查

原始文件 /home/ljc/Projects/外骨骼/12月9日版上身人形.step，64,050,842 字节。复制件在 input/ 下同名。复制后和中止后两份文件 SHA256 均为 fd59840e667d0107afaa32766a190231877790bb6ace0d6bb0e63f06cd3af9d9。

Shapr3D 26.220.0.12542，HOOPS Exchange 2026.7，2026-12-09T23:09:08+08:00，AUTOMOTIVE_DESIGN AP214，mm。文本计数 PRODUCT 21，NEXT_ASSEMBLY_USAGE_OCCURRENCE 20，MANIFOLD_SOLID_BREP 193，COLOUR_RGB 4。

XCAF 初读结果如下。数字为名称中的编号，重复项保留。

- root → 夹爪人形 (1) 对应 arm_b。大臂内外旋 new (3、2)，肩关节舵机侧摆 (6、5、4、4、3)，肩关节舵机俯仰 (3) → 单轴舵机-模型.STEP (3)。
- root → 夹爪人形 对应 arm_a。大臂内外旋 new (2、1)，肩关节舵机侧摆 (5、4、3、3、2)，肩关节舵机俯仰 (2) → 单轴舵机-模型.STEP (2)。
- 另有 4 个 XCAF COMPOUND 引用。arm_b 俯仰下为 0:1:1:12，臂下为 0:1:1:13，arm_a 俯仰下为 0:1:1:24，臂下为 0:1:1:25。STEP 产品表中没有对应的独立产品，暂按父产品直属几何处理，实体归属尚未验证。

## 中止原因和验收状态

BRepBndLib.AddOptimal_s 调用后，读取第一个世界坐标包围盒时，Bnd_Box.Get() 的返回类型没有注册到 Python。详见 logs/inspect.log。尚未验证替代接口。

```
TypeError: Unregistered type : Bnd_Box::Limits

The above exception was the direct cause of the following exception:

Traceback (most recent call last):
  File "/home/ljc/Projects/外骨骼/sim_mujoco/scripts/step_inspect.py", line 136, in <module>
    main()
  File "/home/ljc/Projects/外骨骼/sim_mujoco/scripts/step_inspect.py", line 117, in main
    bounds = bbox(world)
             ^^^^^^^^^^^
  File "/home/ljc/Projects/外骨骼/sim_mujoco/scripts/step_inspect.py", line 38, in bbox
    return box.Get()
           ^^^^^^^^^
TypeError: Unable to convert function return value to a Python type! The signature was
	(self: OCP.OCP.Bnd.Bnd_Box) -> Bnd_Box::Limits
```

仅输入哈希手工复核通过。实体遍历、位姿和颜色核对未完成。步骤 2 至 6 均未执行。step_to_meshes.py 为未运行的草稿。无网格、MJCF、截图、CSV、validation.json 或提交。未对坐标方向、尺寸或网格质量作判断。缺少机械参数，未做 Link 划分、关节、质量、惯量、执行器、URDF 或物理仿真。

## 检查、安装与运行命令记录

各块对应独立 shell。仅记录历史，首次创建命令不宜在已创建的环境和目录重复执行。安装时在首个 pip 下载期间另开 shell 预下载并安装两个 wheel，随后 pip install cadquery-ocp 完成其余依赖。脚本文件直接写入工作目录，接口调整已包含在当前文件中。辅助检查 grep 管道曾因 head 提前退出返回 141，未用于转换。

```bash
free -g
df -h /home/ljc
```

```bash
ls -ld /home/ljc/Projects/外骨骼/{12月9日版上身人形.step,sim_mujoco}
command -v conda
conda env list
cat /etc/os-release | head -3
```

```bash
set -eo pipefail
mkdir /home/ljc/Projects/外骨骼/sim_mujoco
cd /home/ljc/Projects/外骨骼/sim_mujoco
mkdir -p input scripts meshes/visual mjcf parameters docs/screenshots logs
git init
printf 'input/*.step\nlogs/\n__pycache__/\n' > .gitignore
f=12月9日版上身人形.step
cp -n "../$f" input/
sha256sum "../$f" "input/$f" | tee input/sha256.txt
awk '$1!="fd59840e667d0107afaa32766a190231877790bb6ace0d6bb0e63f06cd3af9d9"{exit 1}' input/sha256.txt
head -14 "input/$f"
conda create -y -n zhb_mujoco python=3.11 > logs/create.log 2>&1 || { tail -20 logs/create.log; exit 1; }
tail -10 logs/create.log
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
tail -c 900 logs/create.log
sed -n '15,27p' input/*.step
grep -m 6 -E 'NEXT_ASSEMBLY_USAGE_OCCURRENCE|COLOUR_RGB' input/*.step
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
tail -c 500 logs/create.log
grep -c '=MANIFOLD_SOLID_BREP(' input/*.step
grep -c '=PRODUCT(' input/*.step
grep -c '=NEXT_ASSEMBLY_USAGE_OCCURRENCE(' input/*.step
grep -c '=COLOUR_RGB(' input/*.step
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
pip install "mujoco==3.4.0" numpy trimesh 2>&1 | tee logs/pip.log
pip install cadquery-ocp 2>&1 | tee logs/ocp.log
python -c 'import OCP'
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
tail -5 logs/pip.log
grep '=PRODUCT(' input/*.step | head -3
grep 'STYLED_ITEM(' input/*.step | head -3
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
grep -m 6 -E '^#(2149|2157|2645|2652|2677|2156)=' input/*.step
grep -m 1 '=PRODUCT(.*root' input/*.step || true
tail -4 logs/pip.log
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
grep -E '=PRODUCT\(|=MANIFOLD_SOLID_BREP\(' input/*.step | awk '/=PRODUCT\(/{print n,$1;n=0;next}{n++}END{print n}'
tail -3 logs/pip.log
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
tail -c 650 logs/pip.log
du -ah logs | sort -hr | head -12
free -g
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
for url in https://pypi.tuna.tsinghua.edu.cn/simple/cadquery-ocp/ https://mirrors.aliyun.com/pypi/simple/cadquery-ocp/ https://pypi.org/simple/cadquery-ocp/; do curl -Ls --max-time 12 -o /dev/null -w "%{http_code} %{speed_download} %{url_effective}\n" "$url"; done
tail -3 logs/pip.log
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
tail -4 logs/pip.log
du -sh logs/pip-unpack-* | sort -rh | head -3
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
tail -4 logs/pip.log
du -sh logs/pip-unpack-* | sort -rh | head -3
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
python - <<'PY'
import urllib.request,json
data=json.load(urllib.request.urlopen("https://pypi.org/pypi/cadquery-ocp/json"))
print(data["info"]["version"],data["info"]["requires_dist"])
PY
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
pip download --no-deps -d logs -i https://pypi.tuna.tsinghua.edu.cn/simple cadquery-ocp==8.0.1.1.0 vtk==9.6.2 2>&1 | tee logs/download.log
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
tail -4 logs/pip.log
du -sh logs/pip-unpack-* | sort -rh | head -3
tail -4 logs/download.log
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
tail -5 logs/pip.log
du -sh logs/pip-unpack-* | sort -rh | head -3
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
tail -3 logs/pip.log
pip install --no-deps logs/*.whl
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
tail -3 logs/pip.log
python - <<'PY'
import OCP
print(OCP.__version__)
from OCP import XCAFDoc, TDF, Quantity, StlAPI, TopExp
for obj,names in [(XCAFDoc.XCAFDoc_ShapeTool,'GetShape_s GetComponents_s IsReference_s GetReferredShape_s GetLocation_s'),(XCAFDoc.XCAFDoc_ColorTool,'GetColor'),(TDF,'TDF_LabelSequence'),(StlAPI.StlAPI_Writer,'ASCIIMode'),(Quantity,'Quantity_TOC_sRGB'),(TopExp.TopExp_Explorer,'Current')]:
 print([(n,hasattr(obj,n)) for n in names.split()])
PY
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
tail -5 logs/ocp.log
python - <<'PY'
from OCP import XCAFDoc,TDF,NCollection,TCollection
print(XCAFDoc.XCAFDoc_ShapeTool.GetComponents_s.__doc__)
print([n for n in dir(NCollection) if 'Label' in n])
print([n for n in dir(TDF) if 'Label' in n])
print([n for n in dir(TCollection.TCollection_ExtendedString) if 'String' in n])
PY
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
sed -i 's/from OCP.TDF import TDF_LabelSequence, TDF_Label/from OCP.TDF import TDF_Label\nfrom OCP.collections import Sequence_TDF_Label as TDF_LabelSequence/' scripts/step_inspect.py
free -g
PYTHONPATH=scripts python - <<'PY'
from step_inspect import *
print(Quantity_Color.Values.__doc__)
print([n for n in ('Value','Length') if hasattr(TDF_LabelSequence,n)])
print(st if False else Tools.ShapeTool_s.__doc__)
PY
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
PYTHONPATH=scripts python - <<'PY'
from step_inspect import *
doc,reader,st,ct,root=read()
for node,product,loc in walk(st,root):
 print(node['product'],node['instance'],node['children'])
PY
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
tail -4 logs/ocp.log
python - <<'PY'
from pathlib import Path
p=Path('scripts/step_inspect.py')
s=p.read_text().replace('tree.append(node)','''tree.append(node)
        node['synthetic'] = node['product']=='COMPOUND' and node['instance'].startswith('=>')
        node['direct_solids'] = 0''').replace("arm = ARMS[node['product']]","arm = ARMS[node['product']]\n        if not node['synthetic']:\n            owner = node['product']").replace('idx = counts[arm]',"node['direct_solids']+=1\n            idx = counts[arm]").replace("product_name_cn=node['product']","product_name_cn=owner").replace('actual[tuple(stack)] += 1',"if not node['synthetic']:\n            actual[tuple(stack)] += 1")
p.write_text(s)
PY
python scripts/step_inspect.py 2>&1 | tee logs/inspect.log
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
python - <<'PY'
from OCP.StlAPI import StlAPI_Writer
from OCP.BRepTools import BRepTools
print(StlAPI_Writer.Write.__doc__,StlAPI_Writer.ASCIIMode,hasattr(BRepTools,'Clean_s'))
import trimesh, mujoco, numpy, platform
print(platform.python_version(),trimesh.__version__,mujoco.__version__,numpy.__version__)
PY
free -g
```

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
sha256sum -c input/sha256.txt
git status --short
find logs scripts -type f
```

## 记录补充

写报告时命令记录中的 PY 与外层 here-document 结束符冲突，导致 shell 额外执行了一次已缓存的 pip download 和日志检查。两个 wheel 均已存在，无需下载。du 检查已清理的 pip 临时目录返回非零。已补齐报告并再次核对两份文件哈希。没有重跑转换。

## 当前失败复现命令

```bash
set -eo pipefail
cd /home/ljc/Projects/外骨骼/sim_mujoco
source /home/ljc/miniconda3/etc/profile.d/conda.sh
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
python scripts/step_inspect.py
```
