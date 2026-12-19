#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
if test -e docs/04_URDF缺失参数与部门分工.xlsx; then
    backup=$(mktemp -d logs/sheets.XXXXXXXX)
    cp -n docs/04*.xlsx parameters/{parameter_inventory,joint_candidates}.csv "$backup/"
    echo "$backup"
fi
D="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies"
test -e logs/node_modules || ln -s "$D/node/node_modules" logs/node_modules
cp scripts/workbook.mjs logs/m0.mjs
"$D/node/bin/node" logs/m0.mjs > logs/xlsx.log 2>&1 || { tail -c 900 logs/xlsx.log; exit 1; }
tail -7 logs/xlsx.log
D="$HOME/.cache/codex-runtimes/codex-primary-runtime/dependencies"
P="$D/python/bin/python"
T="$HOME/.codex/plugins/cache/openai-primary-runtime/spreadsheets/26.1130.10127/skills/spreadsheets/container_tools"
F=docs/04_URDF缺失参数与部门分工.xlsx
roles=()
checks=()
for item in 参数需求总表:W 机械组需求清单:O 嵌入式组需求清单:O 逐关节参数模板:AD 逐Link动力学参数模板:V 具身智能组任务与完成条件:K;do
name=${item%:*}
roles+=(--print-support "$name")
checks+=(--title "$name!B2:${item#*:}2" --gutter "$name!A")
done
"$P" "$T/set_default_font.py" "$F" --middle "${roles[@]}"
"$P" "$T/check_style.py" "$F" --middle "${roles[@]}" "${checks[@]}"
"$P" "$T/check_formulas.py" "$F"
"$P" "$T/check_worksheet_order.py" "$F"
