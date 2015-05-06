This repository contains the second generation microarchitecture, which was completely redesigned (the last change containing the first generation is tagged in git as 'v1_uarch').  Here is a diagram of the version 1 microarchitecture:

<center>![Pipeline Diagram](v2-microarchitecture-changes/v1-execute-pipeline.png)</center>

And here is the version 2:

<center>![Pipeline Diagram](microarchitecture/execute-pipeline.png)</center>

Here is a list of differences between the V1 and V2 architectures:
- The instruction and data caches now have two stages--one to check the tag and one to fetch the data. Since the way is now known when the data is fetched, the appropriate data address can be generated, which removes the need to fetch all four ways in parallel and have a wide mux to pull the appropriate line. This improves clock speed and reduces area. This also opens the possibility of adding a TLB to implement virtual memory.
- The floating point arithmetic pipeline has five stages instead of four, and the last stage is registered where the previous one was muxed combinationally with the integer result. There are additional rounding stages to support proper IEEE 754 round-towards-nearest mode, and the pipeline supports higher a clock rate.
- Result forwarding logic has been removed in the new architecture. This was a timing critical path in the previous design.  Because the arithmetic and memory stages are now parallel, there are no places where an intermediate result can be forwarded anyway.
- A scoreboard now tracks RAW and WAW dependencies. The previous implementation
stalled a thread whenever a long latency instruction was issued. Now, all instructions are effectively long latency, but the scoreboard only stalls when there is a dependency. This improves pipeline utilization. The scoreboard also makes it easier to add more stages or change the structure of the backend of the pipeline, because earlier stages of the pipeline no longer assume dependent instructions must be able to be issued back-to-back.
- The arithmetic and memory pipelines are parallel instead of end-to-end. The pipelines all merge at the writeback stage instead of before the memory access stage, and the results from the last state of the arithmetic are registered rather than being multiplexed combinatorially at the end of the execute stage.
- As a result, there is now only one point where rollbacks can be triggered from (the writeback stage). This simplifies the rollback logic because it no longer needs to reconcile simultaneous rollbacks for multiple threads. There is simply a 'rollback_thread' signal that goes to all stages. Each checks the current thread against it and rollback if there is a match. This reduces combinational delay.
- The central cache directory has been removed from the L2. Instead, each core has a second read port on its tag memory and snoops broadcasts from the L2 cache.  This potentially reduces area depending on the technology (having one triple ported SRAM instead of two dual ported) and allows allocate-on-fill instead of allocate-on-miss, which should improve hit rate by having more recent LRU information.
- There is no longer branch prediction in this design, because of the way the fetch pipeline is implemented.
- The store buffer supports write combining in the new design
