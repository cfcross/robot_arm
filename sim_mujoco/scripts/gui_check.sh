#!/bin/bash
set -eo pipefail
cd "$(dirname "$0")/.."
unset WAYLAND_DISPLAY
export XDG_SESSION_TYPE=x11
bash scripts/stage.sh view_mujoco --test &
pid=$!
for i in {1..28}; do
  sleep .5
  line=$(xwininfo -root -tree | grep 'ZHB M0 Visual' | head -1 || true)
  if [ -n "$line" ]; then
    echo "$line" | tee logs/window.log
    sleep 2
    xwd -silent -id "$(awk '{print $1}' <<< "$line")" -out logs/viewer.xwd
    ffmpeg -loglevel error -y -i logs/viewer.xwd -frames:v 1 output/screenshots/08_Viewer.png
    break
  fi
done
wait "$pid"
