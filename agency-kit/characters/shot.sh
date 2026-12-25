#!/bin/bash
# shot.sh page.html out.png width height [scale]   (removes its own browser profile when done)
D="$(cd "$(dirname "$0")" && pwd -W)"; U="$TEMP/edge-mini-$$-$RANDOM"
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --allow-file-access-from-files --hide-scrollbars --force-device-scale-factor=${5:-1} --window-size=$3,$4 --virtual-time-budget=20000 --user-data-dir="$U" --screenshot="$2" "file:///$D/$1" 2>&1 | grep -iE 'written|error' | head -3
rm -rf "$U" 2>/dev/null; exit 0
