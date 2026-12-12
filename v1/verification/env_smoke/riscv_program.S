.section .text.init,"ax"
.globl _start
_start:
    li a0, 1
    li t0, -8
    addi t1, t0, 13
    li t2, 5
    bne t1, t2, done
#if defined(SMOKE_M)
    li a0, 2
    mul t3, t1, t0
    li t4, -40
    bne t3, t4, done
    div t3, t3, t1
    bne t3, t0, done
    div t3, t1, zero
    li t4, -1
    bne t3, t4, done
#endif
#if defined(SMOKE_F)
    li a0, 3
    li t0, 0x6000
    csrs mstatus, t0
    csrwi fcsr, 0
    li t0, 0x3fc00000
    li t1, 0x40000000
    fmv.w.x ft0, t0
    fmv.w.x ft1, t1
    fadd.s ft2, ft0, ft1
    fmv.x.w t2, ft2
    li t3, 0x40600000
    bne t2, t3, done
    fmadd.s ft2, ft0, ft1, ft1
    fmv.x.w t2, ft2
    li t3, 0x40a00000
    bne t2, t3, done
    csrr t2, fflags
    bnez t2, done
#endif
#if defined(SMOKE_A)
    la t0, fromhost
    li t1, 0
    amoadd.w t2, t1, (t0)
    fence.i
#endif
    li a0, 0
done:
    slli a0, a0, 1
    ori a0, a0, 1
    la t0, tohost
    sw a0, 0(t0)
1:  j 1b

.section .tohost,"aw",@progbits
.balign 8
.globl tohost, fromhost
tohost: .dword 0
fromhost: .dword 0
