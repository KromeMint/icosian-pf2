read_verilog -sv {zparity.sv}
synth_design -top zparity -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
if {[llength [get_cells -hier]] == 0} { puts "QB"; exit 2 }
puts "ZPARITY CLBLUT=$lut"
