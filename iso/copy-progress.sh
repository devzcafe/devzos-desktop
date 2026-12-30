#!/bin/bash
# Shows how far a file copy is.   iso/copy-progress.sh FILE TOTAL_BYTES   (Ctrl+C closes only this view)
f=$1; t=$2; o=$(stat -c %s "$f" 2>/dev/null || echo 0); while :; do sleep 2; b=$(stat -c %s "$f" 2>/dev/null || echo 0); s=$(((b-o)/2)); r=$(((${r:-$s}*7+s)/8)); o=$b; p=$((b*100/t)); n=$((p*40/100)); [ $r -gt 0 ] && l=$(((t-b)/r)) || l=0
printf '\r\033[K[%s%s] %3d%%  %d of %d MB  %d KB/s  %d:%02d left' "$(printf '%*s' $n '' | tr ' ' '#')" "$(printf '%*s' $((40-n)) '' | tr ' ' '.')" $p $((b/1000000)) $((t/1000000)) $((r/1000)) $((l/60)) $((l%60)); [ "$b" -ge "$t" ] && { echo; echo Done; exit; }; done
