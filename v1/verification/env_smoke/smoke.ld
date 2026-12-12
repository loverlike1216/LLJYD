OUTPUT_ARCH(riscv)
ENTRY(_start)
PHDRS { text PT_LOAD FLAGS(5); data PT_LOAD FLAGS(6); }
SECTIONS {
    . = 0x80000000;
    .text : { KEEP(*(.text.init)) *(.text*) } :text
    . = ALIGN(64);
    .tohost : { KEEP(*(.tohost)) } :data
    .riscv.attributes 0 : { *(.riscv.attributes) }
}
