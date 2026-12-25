#!/bin/bash
# shot.sh stage1 out.png [width height]  -> picture of one choosing stage
D="$(cd "$(dirname "$0")" && pwd -W)"; U="$TEMP/edge-look-$$-$RANDOM"
"/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --allow-file-access-from-files --hide-scrollbars --window-size=${3:-1770},${4:-878} --virtual-time-budget=${5:-4000} --user-data-dir="$U" --screenshot="$2" "file:///$D/look.html#$1" 2>&1 | grep -iE 'written' | head -3
rm -rf "$U" 2>/dev/null; exit 0
