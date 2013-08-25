## Philosophy and Goals

This project was inspired by Intel's Larrabee, although the instruction set and microarchitecture are substantially different.  The basic approach is to distribute work across a bunch of cache coherent cores, each with multiple hardware threads and a wide vector arithmetic unit. Unlike traditional GPUs, which tend to utilize fixed function hardware to schedule tasks, this design manages all of that in software.  It is expected that the increased flexibility of software control will confer performance advantages for complex workloads that are becoming more common.

"Today's GPU programming models are too limited to support large-scale software, such as a complete physics engine, or a next-generation graphics pipeline implemented in software... No quantity of Teraflops can compensate for a lack of support for dynamic dispatch, a full C++ programming model, a coherent memory space, etc." -- Tim Sweeney

"...in general, dedicated hardware will be able to perform any specific task more efficiently than software; this is true by definition because dedicated hardware requires no multifunction capability, so in the limit, it can be like a general-purpose core with the extraneous parts removed. However, by the same token, hardware lacks the flexibility of CPUs, and that flexibility can allow CPUs to close some or all of the performance gap. Hardware needs worst-case capacity for each component, so it often sits at least partly idle; CPUs, on the other hand, can just switch to doing something different, so ALUs are never idle. CPUs can also implement flexible, adaptive approaches, and that can make a big difference..." -- Michael Abrash

The aim of this project is to explore the performance of this type of architecture using a cycle accurate hardware model.

## Status

The design runs in Verilog simulation and on FPGA (it requires around 90k LEs on Cyclone IV). The following high level features are currently tested and working:
 * 4-way set associative, nonblocking L1 instruction and data caches.
 * 4-way set associative, nonblocking L2 cache, supporting split transactions and out-of-order responses.
 * Fine grained hardware multi-threading with a configurable number of threads per core (four by default) and atomic load/store primitives.
 * Pipelined, predicated vector floating point and integer arithmetic
 * Symmetric multi-processing, directory based cache coherence protocol (simulation only)

The processor runs a number of programs, including directed and randomly generated verification tests, a set of microbenchmarks, and a 3D engine that can render a simple object. A C++ compiler port based on LLVM/clang is available here: https://github.com/jbush001/LLVM-GPGPU

![mandelbrot](https://github.com/jbush001/GPGPU/wiki/mandelbrot.png)

## Documentation 

* [[Instruction Set Overview]]
* [[Instruction Reference]]
* [[Microarchitecture]]
* [[How To Add an Instruction]]
* [[FPGA Implementation Notes]]
* [[Compiler Notes]]
* [[Test Environments]]

## Verification Tools

* [Directed Test Harness](https://github.com/jbush001/GPGPU/blob/master/tests/directed_verification/README.md)
* [Cosimulation](https://github.com/jbush001/GPGPU/blob/master/tests/cosimulation/README.md)

## Performance Analysis

* [[Alpha Blend Benchmark]]
* [[Dot Product Benchmark]]
* [[Mandelbrot Benchmark]]
* [[3D Rendering Performance]]
* [[Branch Prediction]]
* [[Performance Counters]]

## Misc

* [[todo]]