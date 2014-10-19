This project was inspired by Intel's Larrabee, although the instruction set and microarchitecture are substantially different. It incorporates concepts from GPUs and CPUs.  Like a GPU it has a wide execution unit with predicated execution and multiple hardware threads to hide memory and instruction latency. However, like a CPU it uses a simpler cache coherent memory space. While GPUs use fixed function hardware to schedule execution, this design controls it using software, which gives increased flexibility for complex workloads that are becoming more common.

The CPU runs in Verilog simulation and on FPGA, utilizing around 70k logic elements for a single core on an Altera Cyclone IV chip with a maximum frequency of ~62 Mhz. The RTL model is highly parameterized and allows configuring options such as the number of cores, hardware threads, cache sets and ways. A C/C++ toolchain based on LLVM can compile code for this architecture.

## Documentation 
* [[Instruction Set]]
* [[Microarchitecture]]
* [Verification](https://github.com/jbush001/NyuziProcessor/blob/master/tests/cosimulation/README.md)
* [[Compiler Notes]]
* [[FPGA Implementation Notes]]
* [Visualizer Tool](https://github.com/jbush001/NyuziProcessor/blob/master/tools/visualizer/README.md)
* [[V2 Microarchitecture Changes]]
* [[How To Add An Instruction]]

## Misc

* [[Gallery]]
* [[Backlog]]
