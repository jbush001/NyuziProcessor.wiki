# Home

This project is a vector co-processor, suitable for general purpose parallel processing or visual computing. It is philosophically similar to Intel's Larrabee, although the ISA and micro-architecture are substantially different. 

### Status

The design currently runs in Verilog simulation. Earlier versions of the pipeline ran on FPGA, but the design has since exceeded the capacity of my low end development board. It requires around 85k logic elements on the Cyclone IV family, so it should fit on something like the DE2-115. It does still synthesize successfully in Quartus (although it takes about 2 hours to do so, since the free version of the tool doesn't support incremental compilation or design partitions).

The following features are currently tested and working:
 * 4-way set associative, lockup-free L1 instruction and data caches.
 * 4-way set associative, lockup-free L2 cache, supporting split transactions and out-of-order responses.
 * Fine grained hardware multi-threading with four threads and atomic load/store primitives.
 * Fully pipelined, predicated vector floating point and integer arithmetic unit
 * Symmetric multi-processing, directory based cache coherence protocol

The processor runs a number of test programs, including directed and randomly generated verification tests, a set of microbenchmarks, and a 3d engine that can render a simple object:

![rendered image](https://github.com/jbush001/VectorProc/wiki/vsim.png)

## Documentation 

* [[Instruction Set Overview]]
* [[Instruction Reference]]
* [[Microarchitecture]]
* [[How To Add An Instruction]]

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
