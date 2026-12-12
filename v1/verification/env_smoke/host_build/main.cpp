#include <cstdio>
extern "C" int add(int a, int b);

int main() {
    if (add(-2, 5) != 3) return 1;
    std::puts("LLJYD_HOST_BUILD_PASS");
    return 0;
}
