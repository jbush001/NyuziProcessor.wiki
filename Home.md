This project was inspired by Intel's Larrabee, although the instruction set and microarchitecture are substantially different. It incorporates design concepts from GPUs and CPUs. Like a GPU it has a wide vector execution unit with predicated execution and fine grained hardware multithreading to hide memory and computation latency. However, like a CPU, it uses a flat, cache coherent memory space. While GPUs use fixed function hardware to schedule execution, this design controls it completely in software, which gives increased flexibility for complex workloads that are becoming more common.

The RTL model is highly parameterized and options such as the number of cores, hardware threads, cache sets and ways can be configured. A C/C++ toolchain based on LLVM compiles code for this architecture.

## Documentation 
* [[Instruction Set]]
* [[Microarchitecture]]
* [Verification](https://github.com/jbush001/NyuziProcessor/blob/master/tests/cosimulation/README.md)
* [Simulator](https://github.com/jbush001/NyuziProcessor/blob/master/tools/simulator/README.md)
* [Visualizer Tool](https://github.com/jbush001/NyuziProcessor/blob/master/tools/visualizer/README.md)
* [[Compiler Notes]]
* [[FPGA Implementation Notes]]
* [[V2 Microarchitecture Changes]]
* [[How To Add An Instruction]]

## Misc

* [[Gallery]]
* [[Backlog]]
