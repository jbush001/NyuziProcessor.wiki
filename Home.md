This project was inspired by Intel's Larrabee, although the instruction set and microarchitecture are substantially different. It incorporates design concepts from GPUs and CPUs. Like a GPU, it has a wide vector execution unit with predicated execution and fine grained hardware multithreading to hide memory and computation latency. Like a CPU, it uses a flat, cache coherent memory space and has a very general instruction set. This is capable of operating as a coprocessor or a standalone processor.

The RTL model is highly parameterized and options such as the number of cores, hardware threads, cache sets and ways are configurable. When synthesized for the Cyclone IV FPGA, the default single core configuration uses ~70k logic elements and supports a maximum frequency of ~60 Mhz.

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
