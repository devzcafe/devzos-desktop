#!/bin/bash
# Shows how far the ISO on the laptop is.   iso/progress.sh   (Ctrl+C closes only this view)
while :; do l=$(ssh -S ~/.ssh/devzos.sock -o BatchMode=yes devzos@"${1:-10.241.241.201}" cat iso/progress 2>/dev/null); p=${l%% *}; case $p in ''|*[!0-9]*) printf '\r\033[K%s' "${l:-waiting for the laptop}"; case $l in FAILED*) echo; exit 1;; esac;; *) n=$((p*40/100)); printf '\r\033[K[%s%s] %3d%%  %s' "$(printf '%*s' $n '' | tr ' ' '#')" "$(printf '%*s' $((40-n)) '' | tr ' ' '.')" "$p" "${l#* }"; [ "$p" = 100 ] && { echo; exit; };; esac; sleep 2; done
