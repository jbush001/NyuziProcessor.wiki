This project was inspired by Intel's Larrabee, although the instruction set and microarchitecture are substantially different. It incorporates design concepts from GPUs and CPUs. Like a GPU it has a wide vector execution unit with predicated execution and fine grained hardware multithreading to hide memory and computation latency. However, like a CPU, it uses a flat, cache coherent memory space. While GPUs use fixed function hardware to schedule execution, this design controls it completely in software, which gives increased flexibility for complex workloads that are becoming more common. This is also capable both of operating as a coprocessor controlled by a host processor and as a standalone processor.

The RTL model is highly parameterized and options such as the number of cores, hardware threads, cache sets and ways are configurable. The design supports the following features:

* Fine grained hardware multi-threading (four threads per core default).
* Nonblocking L1 instruction and data caches (16k, 4-way set associative default)
* Nonblocking shared L2 cache (128k, 8-way set associative default)
* Predicated, SIMD (16 lanes) IEEE-754 compliant floating point and integer pipeline
* Cache coherent symmetric multi-processing

When synthesized for the Cyclone IV FPGA, a single core configuration uses ~70k logic elements and supports a maximum frequency of ~60 Mhz.

## Documentation 
* [[Instruction Set]]
* [[Microarchitecture]]
* [Verification](https://github.com/jbush001/NyuziProcessor/blob/master/tests/cosimulation/README.md)
* [Emulator](https://github.com/jbush001/NyuziProcessor/blob/master/tools/emulator/README.md)
* [Thread State Visualizer](https://github.com/jbush001/NyuziProcessor/blob/master/tools/visualizer/README.md)
* [[Compiler Notes]]
* [[FPGA Implementation Notes]]
* [[V2 Microarchitecture Changes]]
* [[How To Add An Instruction]]

## Misc

* [[Gallery]]
* [Backlog](https://trello.com/b/ywPdjo0A/nyuziprocessortasks)
