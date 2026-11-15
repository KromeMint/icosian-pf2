#!/bin/bash
# Preserve every build artifact off /tmp, which does not survive a reboot.
# CO: "make sure we are not dropping any build reports or syth, sim, rtl, etc docs, even if
#      you have to build a folder on the desktop to toss it in for keeps"
# ⛔ NO stderr suppression anywhere (order 071430Z). A copy that fails must SAY SO.
set -u
# ⛑ 151900Z NOV 26: the keep-folder and the rtl source were absolute paths under one home
#   directory, so this script preserved NOTHING on any other machine -- the exact failure
#   it exists to prevent, applied to itself. ROOT comes from the script's own location.
ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
if [ -n "${HAILO_ARTIFACTS:-}" ]; then
  K="$HAILO_ARTIFACTS"
elif [ -d "$HOME/Desktop" ]; then
  K="$HOME/Desktop/HAILO-BUILD-ARTIFACTS"
else
  K="$PWD/HAILO-BUILD-ARTIFACTS"
fi
echo "keeping artifacts in: $K"
mkdir -p "$K/synth" "$K/sim" "$K/host" "$K/rtl-snapshot"

echo "=== SYNTH (Vivado logs, tcl, reports) ==="
n=0
for f in /tmp/znt_synth/*; do
  [ -f "$f" ] || continue
  if cp -p "$f" "$K/synth/"; then n=$((n+1)); else echo "  COPY FAILED: $f"; fi
done
echo "  copied $n"

echo "=== SIM (xvlog/xelab/xsim logs and dumps) ==="
m=0
for d in /tmp/znt_dbg /tmp/znt_fix /tmp/znt_f2 /tmp/znt_rt /tmp/znt_p2 /tmp/znt_pair \
         /tmp/zn_n1 /tmp/zn_gn /tmp/zve /tmp/zsep /tmp/zsep2 /tmp/zsep3 /tmp/zsep4 \
         /tmp/zfold /tmp/zfold2 /tmp/zsig /tmp/zsig2 /tmp/zphys /tmp/stat /tmp/zhr2 \
         /tmp/rerun /tmp/rerun2out /tmp/fibout /tmp/fibchk; do
  [ -d "$d" ] || continue
  b=$(basename "$d")
  mkdir -p "$K/sim/$b"
  while IFS= read -r f; do
    if cp -p "$f" "$K/sim/$b/"; then m=$((m+1)); else echo "  COPY FAILED: $f"; fi
  done < <(find "$d" -maxdepth 2 -type f \( -name '*.log' -o -name '*.txt' -o -name '*.tcl' \))
done
echo "  copied $m"

echo "=== HOST (measurement outputs written to /tmp this watch) ==="
h=0
for f in /tmp/bench_out.txt /tmp/bench_now.txt /tmp/bn.txt /tmp/bt.txt /tmp/hist.txt \
         /tmp/hist2.txt /tmp/nk.txt /tmp/nk2.txt /tmp/nk3.txt /tmp/nok.txt /tmp/eg.txt \
         /tmp/eg2.txt /tmp/vfg.txt /tmp/pf_dev.txt /tmp/pf_link.txt /tmp/incl.txt \
         /tmp/ic2.txt /tmp/jerk.txt /tmp/pgram.txt /tmp/dec72.txt /tmp/scale.txt \
         /tmp/lanes.txt /tmp/pair.txt /tmp/fib_head.txt /tmp/mu_mp.txt; do
  [ -f "$f" ] || continue
  if cp -p "$f" "$K/host/"; then h=$((h+1)); else echo "  COPY FAILED: $f"; fi
done
echo "  copied $h"

echo "=== HOST SCRIPTS (the /tmp ones not yet in the repo) ==="
s=0
for f in /tmp/lorentz.py /tmp/jerk.py /tmp/pgram.py /tmp/dec72.py /tmp/incl.py \
         /tmp/pf_dev.py /tmp/pf_link.py /tmp/nat_km.py /tmp/nk2.py /tmp/rerun2.sh \
         /tmp/rerun_all.sh /tmp/fib_run.sh /tmp/fib_check.sh /tmp/dump_lanes.tcl \
         /tmp/dump_pair.tcl /tmp/preserve.sh; do
  [ -f "$f" ] || continue
  if cp -p "$f" "$K/host/"; then s=$((s+1)); else echo "  COPY FAILED: $f"; fi
done
echo "  copied $s"

echo "=== RTL SNAPSHOT (committed state is in git; this is the working tree) ==="
r=0
while IFS= read -r f; do
  if cp -p "$f" "$K/rtl-snapshot/"; then r=$((r+1)); else echo "  COPY FAILED: $f"; fi
done < <(find "$ROOT/rtl" -maxdepth 1 -type f \
         \( -name '*.sv' -o -name '*.vh' -o -name '*.py' \))
echo "  copied $r"

echo
echo "=== TOTAL ==="
du -sh "$K"
find "$K" -type f | wc -l | sed 's/^/  files: /'
