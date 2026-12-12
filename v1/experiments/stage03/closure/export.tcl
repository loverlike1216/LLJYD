# Examine the actual routed lane, keeping the original clock unchanged.
set_param general.maxThreads 2
open_checkpoint ../routed.dcp
set cells [get_cells -hier -filter {IS_SEQUENTIAL == 1 && NAME =~ lane0/dut/*}]
foreach stage {ax az aw product distance_q bigv smallv u fin fused first second converted state div_aligned divresult} {
    set sinks [filter $cells "NAME =~ lane0/dut/${stage}_reg*"]
    if {[llength $sinks]} {
        report_timing -to $sinks -max_paths 1 -file $stage.rpt
    }
}
write_verilog -mode funcsim bank.v
