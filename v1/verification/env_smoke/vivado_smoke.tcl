if {[llength $argv] != 2} {
    error "Usage: vivado_smoke.tcl <RTL source directory> <FPGA part>"
}
lassign $argv src part
set part_list [open installed_parts.txt w]
foreach installed_part [lsort [get_parts -quiet *]] { puts $part_list $installed_part }
close $part_list
if {[llength [get_parts -quiet $part]] != 1} { error "Part unavailable: $part" }
set_param general.maxThreads 4
read_verilog -sv [list [file join $src counter_types.sv] [file join $src env_counter.sv]]
synth_design -top env_counter -part $part
write_checkpoint -force counter-synth.dcp
create_clock -name smoke_clk -period 10 [get_ports clk]
set_input_delay 1 -clock smoke_clk [get_ports {reset enable step[*]}]
set_output_delay 1 -clock smoke_clk [get_ports {carry count[*]}]
opt_design
place_design
route_design
report_route_status -file route_status.rpt
report_utilization -file utilization.rpt
report_timing_summary -file timing_summary.rpt
if {[get_property SLACK [get_timing_paths -delay_type max -max_paths 1]] < 0} {
    error "Smoke design violates the setup constraint"
}
write_checkpoint -force counter-routed.dcp
puts "LLJYD_VIVADO_ROUTE_PASS $part"
