#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
source "$(conda info --base)/etc/profile.d/conda.sh"
conda activate zhb_mujoco
export TMPDIR="$PWD/logs" PYTHONNOUSERSITE=1
check(){
  sha256sum -c input/sha256.txt
  sha256sum ../12月9日版上身人形.step input/12月9日版上身人形.step | grep '12月9日版上身人形.step' | awk '$1!="fd59840e667d0107afaa32766a190231877790bb6ace0d6bb0e63f06cd3af9d9"{exit 1} END{if(NR!=2)exit 1}'
}
exec > >(tee -a "logs/$1.log") 2>&1
check
trap check EXIT
free -g
free -g | awk 'NR==2 && $NF<3{exit 1}'
python "scripts/$1.py" "${@:2}"
