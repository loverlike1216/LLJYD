#include "Vcounter_tb.h"
#include "verilated_cov.h"
#include "verilated_vcd_c.h"
#include <iostream>
#include <string_view>

int main(int argc, char** argv) {
    VerilatedContext context;
    context.commandArgs(argc, argv);
    context.traceEverOn(true);
    Vcounter_tb design{&context};
    VerilatedVcdC trace;
    design.trace(&trace, 8);
    const bool negative = argc == 2 && std::string_view(argv[1]) == "--inject-error";
    if (!negative) trace.open("counter.vcd");
    auto tick = [&](bool reset, bool enable, int step, int count, bool carry) {
        design.reset = reset;
        design.enable = enable;
        design.step = step;
        for (int clock = 0; clock <= 1; ++clock) {
            design.clk = clock;
            design.eval();
            if (!negative) trace.dump(context.time());
            context.timeInc(5);
        }
        if (design.count != count || design.carry != carry) {
            std::cerr << "Counter mismatch at " << context.time()
                      << " actual " << +design.count << ',' << +design.carry
                      << " expected " << count << ',' << carry << '\n';
            return false;
        }
        return true;
    };
    if (!tick(true, false, 0, 0, false)
        || !tick(false, true, 15, 15, false)
        || !tick(false, true, 1, 0, true)
        || !tick(false, false, 9, 0, true)
        || !tick(false, true, 5, 5, false)
        || !tick(true, true, 15, 0, false)) return 1;
    if (negative) {
        design.inject_error = true;
        tick(false, false, 0, 0, false);
        return 2;
    }
    trace.close();
    context.coveragep()->write("counter-coverage.dat");
    design.final();
    std::cout << "LLJYD_RTL_SMOKE_PASS\n";
}
