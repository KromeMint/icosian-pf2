#!/usr/bin/env bash
# run_zharmrec.sh -- THE REPRODUCIBLE for zharmrec: generate -> simulate -> synthesise.
#
#   ./run_zharmrec.sh                 Mars (e=0.0934)
#   ./run_zharmrec.sh 0.0167 0.0934 0.2056 0.5     sweep
#
# rc = 0 iff EVERY stage of EVERY eccentricity passes.
#
# ⛔ NO `2>/dev/null` ANYWHERE. CO order 071430Z: a suppressed error is not a zero.
# ⛔ EVERY TOOL STAGE BRANCHES ON ITS RETURN CODE. xsim will run a STALE SNAPSHOT after a
#    failed xvlog and print byte-identical results -- that cost a false "220/220
#    mismatches" reading on zrad3 before the rc check caught it.
# ⛔ THE PLANTED-FAULT RUN IS NOT OPTIONAL. A test that passes on the broken RTL is not a
#    test (M-series: my item-5 test passed BEFORE the fix). The bad build is compiled into
#    its OWN snapshot directory so it cannot share state with the good one.
# ⛔ The TB vectors are the host's EXACT Z[phi] dot traces, emitted by the same generator
#    that emits the module, so the TB cannot drift from the DUT.

set -u
HERE="$(cd "$(dirname "$0")" && pwd)"
cd "$HERE"

VIV=/tools/Xilinx/2026.1/Vivado/settings64.sh
if [ ! -f "$VIV" ]; then
  echo "NOT MEASURED: Vivado settings not found at $VIV"
  exit 2
fi
set +u
# shellcheck disable=SC1090
source "$VIV"
set -u
export VIVADO_MAXTHREADS=1
export LIBRARY_PATH=/usr/lib/x86_64-linux-gnu

ECCS=("$@")
[ ${#ECCS[@]} -eq 0 ] && ECCS=(0.0934)
RC=0

echo "=============================================================================="
echo " zharmrec REPRODUCIBLE -- the harmonic source as a Z[phi] recurrence"
echo " closes zharm3's cm[0:9] EXPOSED INPUT. 74 adds, 0 multipliers."
echo "=============================================================================="

# 1. host self-test (no Vivado) -- carries its own controls and asserts
nice -n 15 python3 gen_zharmrec.py --selftest > /tmp/zhr_self.txt
SRC=$?
if [ $SRC -ne 0 ]; then
  echo "  SELFTEST            : FAIL (rc=$SRC)"; tail -6 /tmp/zhr_self.txt; exit 1
fi
echo "  SELFTEST            : PASS  $(grep -a 'cost  ' /tmp/zhr_self.txt | sed 's/.*: //')"

for E in "${ECCS[@]}"; do
  echo
  echo "---- e = $E ----"

  # 2. generate module + TB from ONE source
  # ⛔ POWER -1, NOT -3. M99's identity removed the need for rho^-3/rho^-5
  #   (rho^2*dgrav3 == (MU/(a^3 rho))*[-dr + 3u(u.dr)], verified 1.522e-15), and M100's
  #   synthesis showed the DENSE lane reciprocal beats a Newton reciprocal 3.3x in LUT.
  #   ⛔ omega/lam0 are REAL, not periapsis: rho is even only about periapsis, and an
  #     earlier build fitted there and read at lam0 -- Mercury read 6.8e+80 km.
  # ⛔ --fixed-basis: the canonical tick-covariant 30-lane set (M101/M102). The greedy
  #   per-body selection is NOT tick-covariant and was manufacturing an epoch dependence
  #   that is not in the physics. MEASURED price of lam0-independence at Mercury: 2,549
  #   vs 2,465 LUT = +3.4%, with CARRY8 63 vs 62. One netlist source serves every body;
  #   the registers stay constant and the ARITHMETIC prunes as zero literals drop out.
  nice -n 15 python3 gen_zharmrec.py --ecc "$E" --omega 0.7 --lam0 1.7 --power -1 \
       --fixed-basis -W 24 > /tmp/zhr_gen.txt
  if [ $? -ne 0 ]; then echo "  GENERATE: FAIL"; tail -6 /tmp/zhr_gen.txt; RC=1; continue; fi
  echo "  GENERATE            : $(grep -a 'lanes' /tmp/zhr_gen.txt | head -1 | sed 's/^ *//')"
  echo "  RECONSTRUCTION      : $(grep -a 'rel err' /tmp/zhr_gen.txt | sed 's/^ *//')"
  echo "  LANES/REGS          : $(grep -a 'lanes' /tmp/zhr_gen.txt | tail -1 | sed 's/^ *//')"

  # 3. PLANT A FAULT -- drop the negation on lane 0's recurrence. Deterministic string.
  rm -rf /tmp/zhr_bad; mkdir -p /tmp/zhr_bad
  nice -n 15 python3 - <<'PY' > /tmp/zhr_plant.txt
import sys
s = open('zharmrec.sv').read()
needle = "    na[0] = -( "
if needle not in s:
    print("PLANT FAILED: needle not present"); sys.exit(2)
bad = s.replace(needle, "    na[0] = ( ", 1)
if bad == s:
    print("PLANT FAILED: replacement did not take"); sys.exit(2)
open('/tmp/zhr_bad/zharmrec.sv', 'w').write(bad)
print("PLANT OK: lane 0 recurrence negation removed")
PY
  if [ $? -ne 0 ]; then echo "  PLANT: FAIL"; cat /tmp/zhr_plant.txt; RC=1; continue; fi
  echo "  PLANT CONTROL       : $(cat /tmp/zhr_plant.txt)"

  # 4. GOOD build
  nice -n 15 xvlog -sv zharmrec.sv tb_zharmrec.sv -nolog
  if [ $? -ne 0 ]; then
    echo "  XVLOG good          : FAIL -- NOT RUNNING SIM (a stale snapshot would lie)"
    RC=1; continue
  fi
  nice -n 15 xelab -debug off tb_zharmrec -s zhr_good -nolog > /tmp/zhr_xe.txt
  if [ $? -ne 0 ]; then echo "  XELAB good: FAIL"; grep -a ERROR /tmp/zhr_xe.txt | head -4; RC=1; continue; fi
  nice -n 15 xsim zhr_good -R -nolog > /tmp/zhr_good.txt
  if [ $? -ne 0 ]; then echo "  XSIM good: FAIL"; tail -6 /tmp/zhr_good.txt; RC=1; continue; fi
  GL=$(grep -a "ZHR_LANES" /tmp/zhr_good.txt)
  GF=$(grep -a "ZHR_FAULT" /tmp/zhr_good.txt)
  echo "  SIM good            : $GL"
  echo "  SIM good            : $GF"
  grep -aq "ZHR_PASS" /tmp/zhr_good.txt || { echo "  ⛔ GOOD BUILD DID NOT PASS"; RC=1; }

  # 5. BAD build -- its own snapshot dir, so no shared state with the good one
  ( cd /tmp/zhr_bad && cp "$HERE/tb_zharmrec.sv" . \
    && nice -n 15 xvlog -sv zharmrec.sv tb_zharmrec.sv -nolog \
    && nice -n 15 xelab -debug off tb_zharmrec -s zhr_bad -nolog > /tmp/zhr_xe2.txt \
    && nice -n 15 xsim zhr_bad -R -nolog > /tmp/zhr_bad.txt )
  if [ $? -ne 0 ]; then echo "  BAD BUILD TOOLING: FAIL"; tail -6 /tmp/zhr_bad.txt; RC=1; continue; fi
  BL=$(grep -a "ZHR_LANES" /tmp/zhr_bad.txt)
  BM=$(echo "$BL" | sed 's/.*mismatches=//')
  echo "  SIM planted         : $BL"
  if [ "${BM:-0}" -eq 0 ]; then
    echo "  ⛔ CONTROL DID NOT FIRE -- the TB CANNOT SEE THIS DEFECT. Not a test."
    RC=1; continue
  fi
  echo "  SIM CONTROL         : planted build mismatches on $BM checks -- GATE CAN FAIL"

  # 6. synthesise, with a query positive control (M14: match REF_NAME EXACTLY)
  cat > /tmp/zhr_syn.tcl <<'TCL'
read_verilog -sv {zharmrec.sv}
synth_design -top zharmrec -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set all [llength [get_cells -hier]]
if {$all == 0} { puts "ZHR_QUERY_BROKEN all_cells=0"; exit 2 }
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set ff  [llength [get_cells -hier -filter {REF_NAME =~ FD*}]]
set c8  [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
puts "ZHR_SYNTH CLBLUT=$lut FF=$ff CARRY8=$c8 DSP48E2=$dsp ALLCELLS=$all"
TCL
  nice -n 15 vivado -mode batch -source /tmp/zhr_syn.tcl -nojournal -nolog > /tmp/zhr_vv.txt
  if [ $? -ne 0 ]; then echo "  SYNTH: FAIL"; grep -a "^ERROR" /tmp/zhr_vv.txt | head -4; RC=1; continue; fi
  # ⛔ ANCHOR THE GREP. Unanchored, it matched Vivado ECHOING MY OWN TCL COMMENT and
  #    reported a broken query on a synth that had succeeded. Same fault class as
  #    `git show --stat | grep delete` matching the word in my own commit message.
  if grep -aq "^ZHR_QUERY_BROKEN" /tmp/zhr_vv.txt; then
    echo "  ⛔ SYNTH QUERY BROKEN: $(grep -a '^ZHR_QUERY_BROKEN' /tmp/zhr_vv.txt)"; RC=1; continue
  fi
  echo "  SYNTH               : $(grep -a "^ZHR_SYNTH" /tmp/zhr_vv.txt)"
done

echo
if [ $RC -eq 0 ]; then echo "=== PASS -- every stage, every eccentricity"; else echo "=== FAIL"; fi
exit $RC
