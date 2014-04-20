## Philosophy and Goals

This project was inspired by Intel's Larrabee, although the instruction set and microarchitecture are substantially different.  The basic approach is to distribute work across a bunch of cache coherent cores, each with multiple hardware threads and a wide vector arithmetic unit. Unlike traditional GPUs, which tend to utilize fixed function hardware to schedule tasks, this design manages all of that in software.  It is expected that the increased flexibility of software control will confer performance advantages for complex workloads that are becoming more common.

"Today's GPU programming models are too limited to support large-scale software, such as a complete physics engine, or a next-generation graphics pipeline implemented in software... No quantity of Teraflops can compensate for a lack of support for dynamic dispatch, a full C++ programming model, a coherent memory space, etc." -- Tim Sweeney

"...in general, dedicated hardware will be able to perform any specific task more efficiently than software; this is true by definition because dedicated hardware requires no multifunction capability, so in the limit, it can be like a general-purpose core with the extraneous parts removed. However, by the same token, hardware lacks the flexibility of CPUs, and that flexibility can allow CPUs to close some or all of the performance gap. Hardware needs worst-case capacity for each component, so it often sits at least partly idle; CPUs, on the other hand, can just switch to doing something different, so ALUs are never idle. CPUs can also implement flexible, adaptive approaches, and that can make a big difference..." -- Michael Abrash

"General computing power, whatever its purpose, should come from the central resources of the system. If these resources should prove inadequate, then it is the system, not the display, that needs more computing power. This decision let us finally escape from the wheel of reincarnation." -- _On the Design of Display Processors_, T.H. Myer and I.E. Sutherland, Communications of the ACM, June 1968.

The aim of this project is to explore the performance of this type of architecture using a cycle accurate hardware model.

## Status

The design runs in Verilog simulation and on FPGA (it requires around 90k LEs on Cyclone IV), and has full C/C++ toolchain based on LLVM.  The following high level features are currently tested and working:
 * 4-way set associative, nonblocking L1 instruction and data caches.
 * 4-way set associative, nonblocking L2 cache, supporting split transactions and out-of-order responses.
 * Fine grained hardware multi-threading with a configurable number of threads per core (four by default) and atomic load/store primitives.
 * Pipelined, predicated vector floating point and integer arithmetic
 * Symmetric multi-processing, directory based cache coherence protocol (simulation only)

The processor runs a number of programs, including directed and randomly generated verification tests, a set of microbenchmarks, and a 3D engine that can render a simple object.

## Documentation 
* [[Instruction Set Overview]]
* [[Instruction Reference]]
* [[How To Add an Instruction]]
* [[Compiler Notes]]
* [[Test Environments]]
* [Visualizer Tool](https://github.com/jbush001/GPGPU/blob/master/tools/visualizer/README.md)

### V1 Microarchitecture

_This version is located in the rtl/v1 directory. It is basically functionally complete and is used by default by all of the tools and test programs_
* [[V1 Microarchitecture]]
* [[V1 FPGA Implementation Notes]]
* [[V1 Branch Prediction Performance]]
* [[V1 Performance Counters]]
* [[V1 3D Renderer Performance]]

### V2 Microarchitecture
_This version is located in the rtl/v2 directory and is in the early phases of implementation_

* [[V2 Microarchitecture]]

## Verification Tools

* [Directed Test Harness](https://github.com/jbush001/GPGPU/blob/master/tests/directed_verification/README.md)
* [Cosimulation](https://github.com/jbush001/GPGPU/blob/master/tests/cosimulation/README.md)


## Misc

* [[Gallery]]
* [[todo]]
