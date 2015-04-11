# Background and Design Philosophy

Performance tradeoffs drive much of hardware design. For example, we wouldn't bother with the complexity of pipelining if it wasn't necessary to get fast clock rates. It's difficult to evaluate tradeoffs without profiling a working implementation. The dearth of mature open source processor projects, especially in the area of GPU and parallel architectures, has historically made this sort of experimentation challenging outside of companies that build proprietary solutions. The advantage of a cycle accurate model like this one is that it is infinitely instrumentable.  

This design was inspired by Intel's Larrabee, although details of the instruction set and microarchitecture differ significantly. Like Larrabee, it employs a hybrid of GPU and CPU design concepts. The hardware implementation until now has focused more on general purpose parallel computation than graphics, lacking fixed function graphics hardware.  It is capable of operating as a coprocessor or a standalone processor. 

This processor is optimized for parallel workloads. It focuses heavily on hardware multithreading to hide latency and maximize instructions-per-cycle.  It has a very wide vector unit that maps to execution of common kernels on arrays of data elements. To perform optimally, it requires programs that can be finely divided into many uniform tasks.

# Documentation 
* [[Instruction Set]]
* [[Microarchitecture]]
* [Verification](https://github.com/jbush001/NyuziProcessor/blob/master/tests/cosimulation/README.md)
* [Emulator](https://github.com/jbush001/NyuziProcessor/blob/master/tools/emulator/README.md)
* [Thread State Visualizer](https://github.com/jbush001/NyuziProcessor/blob/master/tools/visualizer/README.md)
* [[Compiler/ABI]]
* [[FPGA Test Environment]]
* [[V2 Microarchitecture Changes]]
* [[How To Add An Instruction]]
* [[Memory Mapped Peripherals]]

# Misc

* [[Gallery]]
* [Backlog](https://trello.com/b/ywPdjo0A/nyuziprocessorbacklog)
* [ISPASS 2015 Paper](http://www.cs.binghamton.edu/~millerti/nyami-ispass2015.pdf) (Microarchitectural details are for previous older v1 architecture)
