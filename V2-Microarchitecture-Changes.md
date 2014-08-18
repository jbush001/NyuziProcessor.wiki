This repository contains the second generation microarchitecture (the last change containing the first generation is tagged in git as 'v1_uarch').  Here is a diagram of the version 1 microarchitecture:

<center>![Pipeline Diagram](v1-pipeline-diagram.png)</center>

And here is the version 2:

<center>![Pipeline Diagram](https://github.com/jbush001/GPGPU/wiki/v2-pipeline-diagram.png)</center>

Version 2 made the following changes:
- The instruction and data caches now have two stages (one to check the tag and one to fetch the data). The appropriate data address can be generated, which removes the need to fetch all four ways in parallel and have a big mux to pull the appropriate line. This improves clock speed and reduces area.
- The floating point arithmetic pipeline has 5 cycles of latency instead of 3.  There are additional rounding stages to support proper IEEE 754 round-towards-nearest mode, and the pipeline supports higher a clock rate.
- A scoreboard is used to track RAW and WAW dependencies. The previous implementation
would stall a thread whenever a long latency instruction was issued. Now, all instructions are effectively long latency, but the scoreboard only stalls when there is actually a dependency. The scoreboard makes it easier to add more stages or change the structure of the backend of the pipeline, because earlier stages of the pipeline no longer make an assumption that dependent instructions must be issued back-to-back.
- The arithmetic and memory pipelines are structured in parallel instead of being end-to-end.  The pipelines all merge at the writeback stage instead of before the memory access stage.
- As a result, there is now only one point where rollbacks can be triggered from (the writeback stage). This simplifies the rollback logic because it no longer needs to reconcile simultaneous rollbacks for multiple threads. There is simply a  'rollback_thread' signal that goes to all stages. Each can check the current thread against it and rollback if there is a match. This reduces combinational delay and gate count.
- V2 does not have result forwarding logic like V1. This was a timing critical path in the previous design.  Because the arithmetic and memory stages are now parallel, there are no places where an intermediate result can be forwarded anyway.
- The central cache directory is removed from the L2. Instead, each core has a second read port on its tag memory and snoops broadcasts from the L2 cache.  This potentially reduces area (having one triple ported SRAM instead of two dual ported) and allows allocate-on-fill instead of allocate-on-miss, which should improve hit rate by having more recent LRU information.
- There is no longer branch prediction in this design, because of the way the fetch pipeline is implemented.
- The store buffer supports write combining in the new design
