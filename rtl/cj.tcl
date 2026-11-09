read_verilog -sv {zconjoin.sv}
synth_design -top zconjoin -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
puts "ZCONJOIN CLBLUT=$lut"
