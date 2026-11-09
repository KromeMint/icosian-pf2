read_verilog -sv {zharm3.sv}
synth_design -top zharm3 -part xck26-sfvc784-2LV-c -mode out_of_context -no_srlextract -max_dsp 0 -flatten_hierarchy none
set lut [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT*}]]
set c8  [llength [get_cells -hier -filter {REF_NAME == CARRY8}]]
puts "ZH_TOTAL LUT=$lut CARRY8=$c8"
# per-term cost: cells whose name carries t<m>
for {set m 0} {$m < 10} {incr m} {
  set l [llength [get_cells -hier -filter "PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT* && NAME =~ *t$m*"]]
  set c [llength [get_cells -hier -filter "REF_NAME == CARRY8 && NAME =~ *t$m*"]]
  puts "ZH_TERM m=$m LUT=$l CARRY8=$c"
}
set s [llength [get_cells -hier -filter {PRIMITIVE_GROUP == CLB && REF_NAME =~ LUT* && NAME =~ *s_reg* || NAME =~ *s\[*}]]
puts "ZH_SUM LUT=$s"
