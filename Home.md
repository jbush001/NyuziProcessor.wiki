# Background and Design Philosophy

I started this project because I wanted to explore processor architecture. Performance tradeoffs drive much of hardware design. For example, we wouldn't bother with the complexity of pipelining if it weren't necessary to get fast clock rates. It is difficult to evaluate these tradeoffs without measuring performance.  I found theoretical speculation unsatisfying, and worse, felt it could be misleading without profiling real implementations. Michael Abrash wrote "If you don’t measure performance, you’re just guessing, and if you’re guessing, you’re not very likely to write top-notch code." Although he was talking about software, this seems equally applicable to hardware. This makes processor design an area that has been somewhat inaccessible to hobbyists, due to the secretive nature of commercial vendors and a dearth of mature open processor projects. This is especially true in the area of GPU and parallel architectures, which interested me most.  The beauty of a cycle accurate model like this one is that it is infinitely instrumentable.

This design was inspired by Intel's Larrabee, although details of the instruction set and microarchitecture differ significantly. Like Larrabee, it employs a hybrid of GPU and CPU design concepts. The implementation is focused more on general purpose parallel computation than graphics, lacking fixed function graphical hardware (although there is a software rendering engine).  It is capable of operating as a coprocessor or a standalone processor. 

This processor is optimized for parallel workloads. It focuses heavily on hardware multithreading to hide latency and maximize instructions-per-cycle.  It has a very wide vector unit that maps to execution of common kernels on arrays of data elements. To perform decently, it requires programs that can be finely divided into many uniform tasks.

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
