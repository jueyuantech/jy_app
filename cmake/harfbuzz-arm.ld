/* The NuttX ET_REL loader enters at textalloc + e_entry. Keep main first.
 * Collect live sections after --gc-sections so the device ELF can fit the
 * shaping engine and product resources in the existing application partition. */
SECTIONS
{
  .text 0 : { *(.text.startup.main .text.main) *(.text .text.*) }
  .rodata 0 : { *(.rodata .rodata.*) }
  .data 0 : { *(.data .data.*) }
  .bss 0 : { *(.bss .bss.*) }
}
