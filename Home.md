## Background

This project was inspired by Intel's Larrabee, although the instruction set and microarchitecture are substantially different. The design philosophy is to distribute work across many cache coherent cores, each with multiple hardware threads and a wide vector arithmetic unit. While traditional GPUs use fixed function hardware to coordinate execution, this design controls it using software. This gives increased flexibility for complex workloads that are becoming more common.

"Today's GPU programming models are too limited to support large-scale software, such as a complete physics engine, or a next-generation graphics pipeline implemented in software... No quantity of Teraflops can compensate for a lack of support for dynamic dispatch, a full C++ programming model, a coherent memory space, etc." -- Tim Sweeney

"...in general, dedicated hardware will be able to perform any specific task more efficiently than software; this is true by definition because dedicated hardware requires no multifunction capability, so in the limit, it can be like a general-purpose core with the extraneous parts removed. However, by the same token, hardware lacks the flexibility of CPUs, and that flexibility can allow CPUs to close some or all of the performance gap. Hardware needs worst-case capacity for each component, so it often sits at least partly idle; CPUs, on the other hand, can just switch to doing something different, so ALUs are never idle. CPUs can also implement flexible, adaptive approaches, and that can make a big difference..." -- Michael Abrash

"General computing power, whatever its purpose, should come from the central resources of the system. If these resources should prove inadequate, then it is the system, not the display, that needs more computing power. This decision let us finally escape from the wheel of reincarnation." -- _On the Design of Display Processors_, T.H. Myer and I.E. Sutherland, Communications of the ACM, June 1968.

## Status

The CPU runs in Verilog simulation and on FPGA, utilizing around 70k logic elements (for a single core) on an Altera Cyclone IV chip and running at 62 Mhz. The RTL model is highly parameterized, and allows configuring options such as the number of cores, hardware threads, cache sets and ways. A C/C++ toolchain based on LLVM targets this architecture.

It supports the following features:
 * Fine grained hardware multi-threading (four threads per core by default) and atomic load/store primitives.
 * Set-associative (4-way default), nonblocking L1 instruction and data caches
 * Set-associative (8-way default), nonblocking shared L2 cache, supporting split transactions and out-of-order responses
 * Pipelined, predicated SIMD (16 lanes) IEEE-754 compliant floating point and integer arithmetic operations
 * Cache coherent symmetric multi-processing, snooping write-update protocol

This project also contains a functional simulator, directed and random verification tests, microbenchmarks, and a simple 3D engine with programmable vertex and pixel shaders.

## Documentation 
* [[Instruction Set Overview]]
* [[Instruction Reference]]
* [[Microarchitecture]]
* [Cosimulation Verification](https://github.com/jbush001/GPGPU/blob/master/tests/cosimulation/README.md)
* [[Compiler Notes]]
* [[FPGA Implementation Notes]]
* [Visualizer Tool](https://github.com/jbush001/GPGPU/blob/master/tools/visualizer/README.md)
* [[V2 Microarchitecture Changes]]
* [[How To Add An Instruction]]

## Misc

* [[Gallery]]
* [[Backlog]]
