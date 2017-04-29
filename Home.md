# Background 

GPUs have proven useful for applications with a lot of inherent parallelism like image processing and machine learning. However, GPUs have a highly constrained programming model that lacks flexibility. This project is a hybrid architecture that combines GPU architectural concepts like wide SIMD and hardware multithreading with a general purpose instruction set. The hardware implementation is focused more on computation than graphics, lacking fixed function graphics hardware.  It is capable of operating as a coprocessor or a standalone processor. 

This has been synthesized using the [Nangate 45nm cell library](http://www.nangate.com/?page_id=2325). Estimates per core: area 1.84 mm<sup>2</sup>, power 329 mW, maximum frequency 671 Mhz.

# Documentation 
* [[Instruction Set|Instruction Set]]
* [[Microarchitecture|Microarchitecture]]
* [[Compiler/ABI]]
* [[SOC Test Environment|SOC Test Environment]]
* [Emulator](https://github.com/jbush001/NyuziProcessor/blob/master/tools/emulator/README.md)
* [Verification](https://github.com/jbush001/NyuziProcessor/blob/master/tests/cosimulation/README.md)
* [[How To Add An Instruction|How To Add An Instruction]]
* [[Memory Mapped Peripherals|Memory Mapped Peripherals]]
* [Thread State Visualizer](https://github.com/jbush001/NyuziProcessor/blob/master/tools/visualizer/README.md)
* [[V2 Microarchitecture Changes|V2 Microarchitecture Changes]]

# Misc

* [[Gallery|Gallery]]
* [Backlog](https://trello.com/b/ywPdjo0A/nyuziprocessorbacklog)
* [ISPASS 2015 Paper](http://www.cs.binghamton.edu/~millerti/nyami-ispass2015.pdf) (Microarchitectural details are for older v1 architecture)
* [ISPASS 2016 Paper](http://www.cs.binghamton.edu/~millerti/nyuziraster.pdf)
* [[Similar Projects]]
* [_What the name means_](https://translate.google.com/#sw/en/Nyuzi)

