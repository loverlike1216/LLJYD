# Each lane has distinct ports and clock. No path between lanes.
lassign $argv base number part period
set base [file normalize $base]
set_param general.maxThreads 4
set root [pwd]
set variants [lrange $argv 4 end]
set f [open bank.sv w]
set ports {}
foreach v $variants {
 lappend ports "input clk$v,input \[195:0\] pins$v,output \[97:0\] sampled$v"
}
puts $f "module bank([join $ports ,]);"
foreach v $variants {
 puts $f "(* keep_hierarchy=\"yes\" *) shell #(.V($v)) lane${v}(clk$v,1'b0,pins$v,sampled$v);"
}
puts $f "endmodule"
close $f
create_project -in_memory -part $part
set src [glob -nocomplain $base/poc-$number/src/*.sv]
if {$number=="07"} {lappend src {*}[glob $base/poc-03/src/*.sv]}
read_verilog -sv [concat $src $base/shell.sv bank.sv]
synth_design -top bank -part $part -mode out_of_context -flatten_hierarchy rebuilt
foreach v $variants {
 create_clock -name c$v -period $period [get_ports clk$v]
 set_input_delay 0.4 -clock c$v [get_ports pins$v*]
 set_output_delay 0.4 -clock c$v [get_ports sampled$v*]
}
opt_design
write_checkpoint -force optimized.dcp
foreach strategy {Default Explore} {
 if {$strategy=="Explore"} {close_design;open_checkpoint optimized.dcp}
 file mkdir $strategy
 cd $strategy
 place_design -directive $strategy
 if {$strategy=="Explore"} {phys_opt_design -directive Explore}
 route_design -directive $strategy
 write_checkpoint -force routed.dcp
 report_utilization -file util.rpt
 report_utilization -hierarchical -file hier.rpt
 report_timing_summary -report_unconstrained -max_paths 4 -file timing.rpt
 report_route_status -file route.rpt
 report_clock_interaction -file clocks.rpt
 report_drc -file drc.rpt
 foreach ns {4.7619 4.4444 4.1666 4.0000 5.125 5.25 5.5 5.625 5.75 5.875 6.0 6.25 6.6666 10.0000 15.0000 20.0000 40.0000} {
  foreach v $variants {create_clock -name c$v -period $ns [get_ports clk$v]}
  report_timing_summary -max_paths 1 -file sweep-$ns.rpt
 }
 puts "ROUTED $number $variants $strategy"
 cd ..
}
puts "BATCH_DONE"
