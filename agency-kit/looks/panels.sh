#!/bin/bash
# panels.sh stage1 outdir ["2 3"]  -> draws the named panels (810x1440) at the same time, then lays all of them on one board
D="$(cd "$(dirname "$0")" && pwd)"; W="$(cd "$D" && pwd -W)"; mkdir -p "$2"; O="$(cd "$2" && pwd -W)"
for i in ${3:-1 2 3 4}; do bash "$D/shot.sh" "$1:$i" "$O/$1-$i.png" 810 1440 >/dev/null & done; wait
N=$(ls "$2"/$1-[0-9].png | wc -l); U="$TEMP/edge-board-$$"
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --allow-file-access-from-files --hide-scrollbars --window-size=$((N*435+30)),878 --virtual-time-budget=2000 --user-data-dir="$U" --screenshot="$O/$1.png" "file:///$W/board.html#$1|$O" 2>&1 | grep -o 'written' ; rm -rf "$U"
