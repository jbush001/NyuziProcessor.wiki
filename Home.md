## Background

This project is a multicore, SIMD processor designed for highly parallel computation.  It was inspired by Intel's 
Larrabee, although the instruction set and microarchitecture are substantially different. It incorporates concepts from 
GPUs and CPUs.  Like a GPU it has a wide execution unit with predicated execution and multiple hardware threads to hide 
memory and instruction latency. However, it uses a simpler cache coherent memory space. While GPUs use fixed function 
hardware to schedule execution, this design controls it using software, which gives increased flexibility for complex 
workloads that are becoming more common.

## Status

The CPU runs in Verilog simulation and on FPGA, utilizing around 70k logic elements for a single core on an Altera Cyclone IV chip with a maximum frequency of ~62 Mhz. The RTL model is highly parameterized and allows configuring options such as the number of cores, hardware threads, cache sets and ways. A C/C++ toolchain based on LLVM can compile code for this architecture.

It supports the following features:
 * Fine grained hardware multi-threading (four threads per core by default) and atomic load/store primitives.
 * Set-associative (16k, 4-way default), L1 instruction and data caches
 * Set-associative (128k, 8-way default), shared L2 cache
 * Pipelined, predicated SIMD (16 lane) IEEE-754 floating point and integer arithmetic
 * Cache coherent symmetric multi-processing, snooping write-update protocol

This project also contains a functional simulator, directed and random verification tests, microbenchmarks, and a simple 3D engine with programmable vertex and pixel shaders.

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
