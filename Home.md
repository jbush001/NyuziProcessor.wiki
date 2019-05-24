# Overview

Driven by increasingly complex use cases, modern GPUs are evolving from a constrained programming model to a more sophisticated and general purpose one. This project approaches the problem from the opposite direction, starting with a very general purpose architecture and adding parallel processing capabilities. It is focused on computation heavy use cases. While it can run graphical programs, it is not optimized for that use case, as it doesn't have the fixed function hardware like a traditional GPU. It is capable of operating as a coprocessor or a standalone processor. High level features include:

* Multiple cores with cache coherence
* Hardware multithreading
* Wide vector floating point SIMD with predicated execution
* Virtual memory

When synthesized for a Cyclone IV FPGA, this takes ~74k logic elements and has a maximum frequency of ~54 MHz.
When synthesized for ASIC using the [NanGate 45 nm cell library](http://www.nangate.com/?page_id=22) and [Syopsys Design Compiler](https://www.synopsys.com/support/training/rtl-synthesis/design-compiler-rtl-synthesis.html), estimates show a maximum frequency of 671 MHz, and, for each core, 1.84 mm2 of area and 329 mW power usage.

## Documentation

* [[Instruction Set]]
* [[Microarchitecture]]
* [[Compiler/ABI]]
* [[Test SOC Register Map]]
* [[How To Add An Instruction]]
* [[Memory Mapped Peripherals]]
* [[V2 Microarchitecture Changes]]
* [[HDL Conventions]]
* [[JTAG On Chip Debugging Support]]
* [[DE2 115 Setup]]
* [[Performance Analysis]]

## Misc

* [[Gallery]]
* [XV6 Operating System Port](https://github.com/jbush001/xv6-nyuzi)
* [[Related Projects and Research]]
* [[Similar Projects]]
* [Latchup 2019 Presentation](https://www.youtube.com/watch?v=ZP8rmAZUIa4&t=620s)
