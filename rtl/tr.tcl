read_verilog -sv {ztrit.sv}
synth_design -top ztrit -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
puts "ZTRIT CLBLUT=$lut"
