# Home

## Philosophy

This is inspired by Intel's Larrabee project, but the instruction set and microarchitecture are substantially different.  The basic idea is to distribute tasks across a bunch of simple, cache coherent, in-order cores with multiple hardware threads and wide vector arithmetic units. Unlike traditional GPGPUs, which tend to have a lot of fixed function logic controlling scheduling of tasks, this design does all of that in software.  It is expected that the increased flexibility derived from software control will allow performance advantages on more complex workloads that are becoming more common.

"Today's GPU programming models are too limited to support large-scale software, such as a complete physics engine, or a next-generation graphics pipeline implemented in software... No quantity of Teraflops can compensate for a lack of support for dynamic dispatch, a full C++ programming model, a coherent memory space, etc." -- Tim Sweeney

"...in general, dedicated hardware will be able to perform any specific task more efficiently than software; this is true by definition because dedicated hardware requires no multifunction capability, so in the limit, it can be like a general-purpose core with the extraneous parts removed. However, by the same token, hardware lacks the flexibility of CPUs, and that flexibility can allow CPUs to close some or all of the performance gap. Hardware needs worst-case capacity for each component, so it often sits at least partly idle; CPUs, on the other hand, can just switch to doing something different, so ALUs are never idle. CPUs can also implement flexible, adaptive approaches, and that can make a big difference..." -- Michael Abrash

## Status

The design currently runs in Verilog simulation. Earlier versions of the pipeline ran on FPGA, but the design has since exceeded the capacity of my low end development board. It requires around 85k logic elements on the Cyclone IV family, so it should fit on something like the DE2-115. It does still synthesize successfully in Quartus (although it takes about 2 hours to do so, since the free version of the tool doesn't support incremental compilation or design partitions).

The following features are currently tested and working:
 * 4-way set associative, nonblocking L1 instruction and data caches.
 * 4-way set associative, nonblocking L2 cache, supporting split transactions and out-of-order responses.
 * Fine grained hardware multi-threading with four threads per core and atomic load/store primitives.
 * Pipelined, predicated vector floating point and integer arithmetic
 * Symmetric multi-processing, directory based cache coherence protocol

The processor runs a number of test programs, including directed and randomly generated verification tests, a set of microbenchmarks, and a 3d engine that can render a simple object.

## Documentation 

* [[Instruction Set Overview]]
* [[Instruction Reference]]
* [[Microarchitecture]]
* [[How To Add an Instruction]]

## Verification Tools

* [[Directed Test Harness]]
* [[Cosimulation]]

## Performance Analysis

* [[Alpha Blend Benchmark]]
* [[Dot Product Benchmark]]
* [[Mandelbrot Benchmark]]
* [[3D Rendering Performance]]
* [[Branch Prediction]]

## Misc

* [[Synthesis Information]]
* [[todo]]