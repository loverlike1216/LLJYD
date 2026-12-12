#include <inttypes.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>

#include "softfloat.h"

enum operation { ADD, MUL, DIV, FMA };

static uint32_t calculate(enum operation op, uint32_t a, uint32_t b, uint32_t c) {
    const float32_t x = {a}, y = {b}, z = {c};
    softfloat_exceptionFlags = 0;
    switch (op) {
        case ADD: return f32_add(x, y).v;
        case MUL: return f32_mul(x, y).v;
        case DIV: return f32_div(x, y).v;
        case FMA: return f32_mulAdd(x, y, z).v;
    }
    abort();
}

int main(int argc, char **argv) {
    static const char *names[] = {"f32_add", "f32_mul", "f32_div", "f32_mulAdd"};
    static const struct {
        enum operation op;
        unsigned rounding;
        uint32_t a, b, c, result;
        unsigned flags;
    } cases[] = {
        {ADD, 0, 0x3fc00000, 0x40000000, 0, 0x40600000, 0},
        {MUL, 0, 0x3fc00000, 0x40000000, 0, 0x40400000, 0},
        {DIV, 0, 0x3f800000, 0, 0, 0x7f800000, 8},
        {DIV, 0, 0, 0, 0, 0x7fc00000, 16},
        {ADD, 0, 0x7f800000, 0x3f800000, 0, 0x7f800000, 0},
        {ADD, 0, 0x7f800001, 0x3f800000, 0, 0x7fc00000, 16},
        {MUL, 0, 0x00800000, 0x3f000000, 0, 0x00400000, 0},
        {MUL, 0, 0x00000001, 0x3f000000, 0, 0x00000000, 3},
        {MUL, 0, 0x7f7fffff, 0x40000000, 0, 0x7f800000, 5},
        {FMA, 0, 0x3f800001, 0x3f7ffffe, 0xbf800000, 0xa8800000, 0},
        {ADD, 0, 0x3f800000, 0x33800000, 0, 0x3f800000, 1},
        {ADD, 1, 0x3f800000, 0x33800000, 0, 0x3f800000, 1},
        {ADD, 2, 0x3f800000, 0x33800000, 0, 0x3f800000, 1},
        {ADD, 3, 0x3f800000, 0x33800000, 0, 0x3f800001, 1},
        {ADD, 4, 0x3f800000, 0x33800000, 0, 0x3f800001, 1},
    };
    softfloat_detectTininess = softfloat_tininess_afterRounding;
    if (argc == 1) {
        for (size_t i = 0; i < sizeof(cases) / sizeof(cases[0]); ++i) {
            softfloat_roundingMode = cases[i].rounding;
            const uint32_t result = calculate(cases[i].op, cases[i].a, cases[i].b, cases[i].c);
            printf("%s round=%u %08" PRIx32 " %08" PRIx32 " %08" PRIx32
                   " -> %08" PRIx32 " flags=%02X\n",
                   names[cases[i].op], cases[i].rounding, cases[i].a, cases[i].b,
                   cases[i].c, result, (unsigned)softfloat_exceptionFlags);
            if (result != cases[i].result || softfloat_exceptionFlags != cases[i].flags)
                return 1;
        }
        return 0;
    }
    if (argc != 3 || strlen(argv[2]) != 1 || argv[2][0] < '0' || argv[2][0] > '4')
        return 2;
    unsigned op = 0;
    while (op < 4 && strcmp(names[op], argv[1]) != 0) ++op;
    if (op == 4) return 2;
    softfloat_roundingMode = (uint_fast8_t)(argv[2][0] - '0');
    char line[160];
    while (fgets(line, sizeof(line), stdin)) {
        uint32_t a, b, c = 0;
        if (op == FMA) {
            if (sscanf(line, "%" SCNx32 " %" SCNx32 " %" SCNx32, &a, &b, &c) != 3)
                return 3;
        } else if (sscanf(line, "%" SCNx32 " %" SCNx32, &a, &b) != 2) {
            return 3;
        }
        const uint32_t result = calculate(op, a, b, c);
        printf("%08" PRIX32 " %08" PRIX32 " ", a, b);
        if (op == FMA) printf("%08" PRIX32 " ", c);
        printf("%08" PRIX32 " %02X\n", result, (unsigned)softfloat_exceptionFlags);
    }
    return ferror(stdin) || ferror(stdout);
}
