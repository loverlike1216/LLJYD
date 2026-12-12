# Audit re-opened checkpoints without changing the original runs.
set_param general.maxThreads 3
set art [file normalize [lindex $argv 0]]
foreach strat {Default Explore} {
 open_checkpoint $art/poc-04/bank2/$strat/routed.dcp
 foreach ns {5.25 5.5 5.625 5.75 5.875 6.00 6.25} {
  foreach v {0 1 2 3 4 5} {create_clock -name c$v -period $ns [get_ports clk$v]}
  report_timing_summary -max_paths 1 -file cq-$strat-$ns.rpt
 }
 close_design
 open_checkpoint $art/poc-01/bank2/$strat/routed.dcp
 set cells [get_cells -hier -filter {IS_SEQUENTIAL == 1 && NAME =~ lane2/*}]
 set fp [open cells-$strat.txt w]
 foreach c $cells {puts $fp $c}
 close $fp
 foreach {name src dst} {rx *r_reg* *ra_reg* prediction *launch_reg* *pred* redirect *qpc_reg* *recovery_reg*} {
  set start [filter $cells "NAME =~ $src"]
  set end [filter $cells "NAME =~ $dst"]
  if {[llength $start] && [llength $end]} {
   report_timing -from $start -to $end -max_paths 3 -file $name-$strat.rpt
  }
 }
 close_design
}
puts "REFINED"
