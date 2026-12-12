# Non-project OOC characterization. Preserve both physical runs even if timing fails.
lassign $argv base number part period
set_param general.maxThreads 4
set base [file normalize $base]
set root [pwd]
set files [glob $base/poc-$number/src/*.sv]
if {$number=="07"} { lappend files {*}[glob $base/poc-03/src/*.sv] }
foreach v [lrange $argv 4 end] {
 file mkdir $root/v$v
 cd $root/v$v
 if {[catch {
  create_project -in_memory -part $part
  read_verilog -sv [concat $files $base/shell.sv]
  synth_design -top shell -generic V=$v -part $part -mode out_of_context -flatten_hierarchy rebuilt
  create_clock -name cpu -period $period [get_ports clk]
  if {$number=="08"} {
   create_clock -name peripheral -period 8 [get_ports pclk]
  }
  set_input_delay 0.4 -clock cpu [get_ports {pins[*]}]
  set_output_delay 0.4 -clock cpu [get_ports {sampled[*]}]
  if {$number=="08"} {source $base/poc-08/async.tcl}
  opt_design
  write_checkpoint -force optimized.dcp
  foreach strategy {Default Explore} {
   if {$strategy=="Explore"} { close_design; open_checkpoint optimized.dcp }
   file mkdir $strategy
   cd $strategy
   place_design -directive $strategy
   # Paired placement and routing directives, same optimized netlist.
   if {$strategy=="Explore"} {phys_opt_design -directive Explore}
   route_design -directive $strategy
   write_checkpoint -force routed.dcp
   report_utilization -file util.rpt
   report_utilization -hierarchical -file hier.rpt
   report_timing_summary -report_unconstrained -max_paths 4 -file timing.rpt
   report_route_status -file route.rpt
   report_clock_interaction -file clocks.rpt
   report_drc -file drc.rpt
   if {$number=="08"} {report_cdc -details -file cdc.rpt; report_bus_skew -file skew.rpt}
   foreach ns {4.7619 4.4444 4.1666 4.0000 6.6666 10.0000} {
    create_clock -name cpu -period $ns [get_ports clk]
    report_timing_summary -max_paths 1 -file sweep-$ns.rpt
   }
   puts "ROUTED $number $v $strategy"
   cd ..
  }
 } msg]} {puts "ROUTE_ERROR $number $v $msg"; puts $::errorInfo}
 catch {close_project}
 cd $root
}
puts "BATCH_DONE"
