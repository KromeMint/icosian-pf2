read_verilog -sv {zharm3z.sv}
synth_design -top zharm3z -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set c8 [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
set dsp [llength [get_cells -hier -filter {REF_NAME == DSP48E2}]]
if {[llength [get_cells -hier]] == 0} { puts "ZZ_QB"; exit 2 }
puts "ZHARM3Z CLBLUT=$lut CARRY8=$c8 DSP=$dsp"
