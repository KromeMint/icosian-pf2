read_verilog -sv {ztick8.sv zdot.sv zclock4.sv zband.sv zparity.sv ztrit.sv fib_lane_shift.sv zharm3n.sv zmanip_top.sv}
synth_design -top zmanip_top -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set ff  [llength [get_cells -hier -filter {REF_NAME =~ FD*}]]
set c8  [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
set mux [llength [get_cells -hier -filter {REF_NAME =~ MUXF*}]]
set bram [llength [get_cells -hier -filter {REF_NAME =~ RAMB*}]]
set srl [llength [get_cells -hier -filter {REF_NAME =~ SRL*}]]
if {[llength [get_cells -hier]] == 0} { puts "QB"; exit 2 }
puts "TOTAL CLBLUT=$lut FF=$ff CARRY8=$c8 DSP48E2=$dsp MUXF=$mux BRAM=$bram SRL=$srl"
foreach inst [get_cells -hier -filter {IS_PRIMITIVE == 0}] {
  set l [llength [get_cells -hier -filter "PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT* && NAME =~ $inst/*"]]
  set c [llength [get_cells -hier -filter "REF_NAME == CARRY8 && NAME =~ $inst/*"]]
  set f [llength [get_cells -hier -filter "REF_NAME =~ FD* && NAME =~ $inst/*"]]
  if {$l > 0 || $c > 0 || $f > 0} { puts "BLOCK $inst LUT=$l FF=$f CARRY8=$c" }
}
