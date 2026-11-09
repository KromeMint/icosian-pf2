read_verilog -sv {ztick8.sv zdot.sv zclock4.sv}
synth_design -top zclock4 -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set ff [llength [get_cells -hier -filter {REF_NAME =~ FD*}]]
set c8 [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
if {[llength [get_cells -hier]] == 0} { puts "QB"; exit 2 }
puts "ZCLOCK4 CLBLUT=$lut FF=$ff CARRY8=$c8"
