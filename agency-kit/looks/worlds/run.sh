#!/bin/bash
# run.sh outdir "eye space ..."  -> renders the named worlds at the same time, 1080x1920
D="$(cd "$(dirname "$0")" && pwd -W)"; mkdir -p "$1"; O="$(cd "$1" && pwd -W)"
for n in $2; do ( U="$TEMP/edge-w-$n-$$"; "/c/Program Files (x86)/Microsoft/Edge/Application/msedge.exe" --headless=new --disable-gpu --allow-file-access-from-files --hide-scrollbars --window-size=1080,1920 --virtual-time-budget=6000 --user-data-dir="$U" --enable-logging=stderr --screenshot="$O/$n.png" "file:///$D/$n.html" 2>&1 | grep -E 'CONSOLE|written' | cut -c1-220; rm -rf "$U" ) & done; wait
