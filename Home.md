# Overview

Driven by increasingly complex use cases, modern GPUs are evolving from a constrained programming model to a more sophisticated and general purpose one. This project approaches the problem from the opposite direction, starting with a very general purpose architecture and adding parallel processing capabilities. It is focused on computation heavy use cases. While it can run graphical programs, it is not optimized for that use case, as it doesn't have the fixed function hardware like a traditional GPU. It is capable of operating as a coprocessor or a standalone processor. High level features include:
- Multiple cores with cache coherence
- Hardware multithreading
- Wide vector floating point SIMD with predicated execution
- Virtual memory

When synthesized for a Cyclone IV FPGA, this takes ~74k logic elements and has a maximum frequency of ~54 MHz.
When synthesized for ASIC using the [NanGate 45 nm cell library](http://www.nangate.com/?page_id=22) and [Syopsys Design Compiler](https://www.synopsys.com/support/training/rtl-synthesis/design-compiler-rtl-synthesis.html), estimates show a maximum frequency of 671 MHz, and, for each core, 1.84 mm2 of area and 329 mW power usage.

# Documentation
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

# Misc

* [[Gallery]]
* [ISPASS 2015 Paper](http://www.cs.binghamton.edu/~millerti/nyami-ispass2015.pdf) (Microarchitectural details are for older v1 architecture)
* [ISPASS 2016 Paper](http://www.cs.binghamton.edu/~millerti/nyuziraster.pdf)
* [ISOCC 2017: Instruction set extension and hardware acceleration for SVM application toward a vector processor](https://ieeexplore.ieee.org/document/8368818)
* [Compiling Parallel Kernels in Rust](https://github.com/rkruppe/spmd-vectorize)
* [Nyuzi on Xilinx Ultrascale+ ZCU102](https://github.com/mkessler001/NyuziProcessor) 
* [SITCON 2015 project to port to SoCKit](https://www.slideshare.net/aj0612/sitcon2015) (Mandarin) [source](https://github.com/ajblane/GPGPU)
* [XV6 Operating System Port](https://github.com/jbush001/xv6-nyuzi)
* [[Similar Projects]]
