This repository contains the second generation microarchitecture (the last change containing the first generation is tagged in git as 'v1_uarch').  Here is a diagram of the version 1 microarchitecture:

<center>![Pipeline Diagram](v1-pipeline-diagram.png)</center>

Version 2 made the following changes:
- It is more deeply pipelined to improve clock rate. The instruction and data caches 
now have two stages (one to check the tag and one to fetch the data), and the floating point arithmetic pipeline has 5 cycles of latency instead of 3.
- The floating point unit supports proper IEEE 754 round-towards-nearest mode.
- A scoreboard is used to track RAW and WAW dependencies. The previous implementation
would stall a thread whenever a long latency instruction was issued. The new design allows
multiple non-dependent, long latency instructions from the same thread to be in the 
pipeline. This also makes it easier to add more stages or change the structure of the backend of the pipeline, because earlier stages of the pipeline no longer make an assumption that dependent instructions can be issued back-to-back.
- The arithmetic and memory pipelines are structured in parallel instead of being end-to-end.
- This design does not have result forwarding logic. This was a timing critical path in the previous design. The scoreboard eliminates the need for this.  Because the arithmetic and memory stages are now parallel, there are no places where an intermediate result can be forwarded anyway.
- There is now only one point where rollbacks can be triggered from (the writeback stage). This simplifies the rollback logic because it no longer needs to reconcile simultaneous rollbacks for multiple threads. There is simply a  'rollback_thread' signal that goes to all stages. Each can check the current thread against it and rollback if there is a match. This reduces combinational delay.
- The central cache directory is removed. Instead, each core has a second read port on its tag memory and snoops broadcasts from the L2 cache.  This potentially reduces area (having one triple ported SRAM instead of two dual ported) and allows allocate-on-fill instead of allocate-on-miss, which should improve hit rate by having more recent LRU information.
- There is no longer branch prediction in this design, because of the way the fetch pipeline is implemented.
