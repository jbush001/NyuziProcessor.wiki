This project was inspired by Intel's Larrabee, although the instruction set and microarchitecture are substantially different. It employs a hybrid of GPU and CPU design concepts. Like a GPU, it is designed for highly parallel workloads, with wide 16-lane vector support that maps well to parallel kernels, and heavy focus on thread level parallelism to hide latency and improve utilization. However, it is intended to be more general purpose and flexible than a GPU, with a unified, coherent memory space and a very general instruction set. It currently has no graphics specific fixed function hardware. It is capable of operating as a coprocessor or a standalone processor.

The RTL model is highly parameterized and options such as the number of cores, hardware threads, cache sets and ways are configurable. 

## Documentation 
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

## Misc

* [[Gallery]]
* [Backlog](https://trello.com/b/ywPdjo0A/nyuziprocessorbacklog)
