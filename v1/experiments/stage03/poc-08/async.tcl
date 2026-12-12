# Bound physical paths instead of cutting the clocks. Constrain Gray bus skew separately.
set_max_delay -datapath_only 5 -from [get_clocks cpu] -to [get_clocks peripheral]
set_max_delay -datapath_only 5 -from [get_clocks peripheral] -to [get_clocks cpu]
foreach p {r w} {
 set from [get_cells -hier -filter "NAME =~ *${p}gray_reg*"]
 set to [get_cells -hier -filter "NAME =~ */${p}1_reg*"]
 if {![llength $from] || ![llength $to]} {error "Gray synchronizer not found"}
 set_bus_skew 4 -from $from -to $to
}
