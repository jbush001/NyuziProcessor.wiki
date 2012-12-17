# Home

This project is a vector co-processor, suitable for general purpose parallel processing or visual computing. It is philosophically similar to Intel's Larrabee, although the ISA and micro-architecture are substantially different.  

### Status

The design currently runs in Verilog simulation, including L1 and L2 caches, hardware multi-threading, and predicated vector floating point and integer arithmetic. Earlier versions of the pipeline ran on FPGA, but the design has since exceeded the capacity of my [low end] development board. It currently requires around 85k logic elements on the Cyclone IV family, so it should fit on something like the DE2-115. It does still synthesize successfully in Quartus.

## Documentation 

* [[Instruction Set Overview]]
* [[Instruction Reference]]
* [[Microarchitecture]]

## Verification Tools

* [[Directed Test Harness]]
* [[Randomizer]]

## Performance Analysis

* [[Alpha Blend Benchmark]]
* [[Dot Product Benchmark]]
* [[Mandelbrot Benchmark]]

## Misc

* [[Synthesis Information]]
* [[todo]]
