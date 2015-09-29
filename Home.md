# Background 

This design was inspired by Intel's Larrabee, although the instruction set and microarchitecture differ significantly. Like Larrabee, it employs a hybrid of GPU and CPU design concepts. The hardware implementation is focused more on general purpose parallel computation than graphics, lacking fixed function graphics hardware.  It is capable of operating as a coprocessor or a standalone processor. 

This has been synthesized using the [Nangate 45nm cell library](http://www.nangate.com/?page_id=2325). Estimates per core: area 1.84 mm<sup>2</sup>, power 329 mW, maximum frequency 671 Mhz.

# Documentation 
* [[Instruction Set|Instruction Set]]
* [[Microarchitecture|Microarchitecture]]
* [Verification](https://github.com/jbush001/NyuziProcessor/blob/master/tests/cosimulation/README.md)
* [Emulator](https://github.com/jbush001/NyuziProcessor/blob/master/tools/emulator/README.md)
* [Thread State Visualizer](https://github.com/jbush001/NyuziProcessor/blob/master/tools/visualizer/README.md)
* [[Compiler/ABI]]
* [[FPGA Test Environment|FPGA Test Environment]]
* [[V2 Microarchitecture Changes|V2 Microarchitecture Changes]]
* [[How To Add An Instruction|How To Add An Instruction]]
* [[Memory Mapped Peripherals|Memory Mapped Peripherals]]

# Misc

* [[Gallery|Gallery]]
* [Backlog](https://trello.com/b/ywPdjo0A/nyuziprocessorbacklog)
* [ISPASS 2015 Paper](http://www.cs.binghamton.edu/~millerti/nyami-ispass2015.pdf) (Microarchitectural details are for older v1 architecture)
* [_What the name means_](https://translate.google.com/#sw/en/Nyuzi)
