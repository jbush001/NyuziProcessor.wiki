# Overview 

This processor is a hybrid architecture that combines GPU architectural concepts with a general purpose instruction set. The hardware implementation is focused more on computation than graphics, as it currently lacks fixed function graphics hardware. It is capable of operating as a coprocessor or a standalone processor. It includes support for:
- Multiple cores with cache coherence
- Hardware multithreading 
- Wide vector floating point SIMD with predicated execution
- Virtual memory

# Documentation 
* [[Instruction Set|Instruction Set]]
* [[Microarchitecture|Microarchitecture]]
* [[Compiler/ABI]]
* [[SOC Test Environment|SOC Test Environment]]
* [[How To Add An Instruction|How To Add An Instruction]]
* [[Memory Mapped Peripherals|Memory Mapped Peripherals]]
* [[V2 Microarchitecture Changes|V2 Microarchitecture Changes]]
* [Compiling Parallel Kernels in Rust](https://github.com/rkruppe/spmd-vectorize)
* [[HDL Conventions]]

# Misc

* [[Gallery|Gallery]]
* [ISPASS 2015 Paper](http://www.cs.binghamton.edu/~millerti/nyami-ispass2015.pdf) (Microarchitectural details are for older v1 architecture)
* [ISPASS 2016 Paper](http://www.cs.binghamton.edu/~millerti/nyuziraster.pdf)
* [[Similar Projects]]

