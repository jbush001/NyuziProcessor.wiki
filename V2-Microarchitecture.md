
## Execution Pipeline

<center>![Pipeline Diagram](https://github.com/jbush001/GPGPU/wiki/v2-pipeline-diagram.png)</center>

The execution pipeline is single-issue and in-order, supporting multiple hardware threads to hide pipeline latency. The highly parallel workloads this processor is intended for divide cleanly between threads, removing the need for complex out-of-order issue logic.

When a data cache miss, branch mispredicton, or exception occurs, the thread is 'rolled back'. Subsequent instructions in the pipeline are squashed (removed) and the program counter is reset to the offending instruction. 

### Instruction Fetch Tag

The tag stage maintains a program counter for each thread.  Each cycle, it selects a thread and issues its program counter to the instruction cache tag memory. It tracks threads that are waiting on an instruction cache misses and avoids requesting them. It will also avoid making a request if the corresponding instruction FIFO in the schedule stage is full.

There is a separate bank of tag memory (and valid bits) for each way of the instruction cache. These are read in parallel, with the low bits of the instruction address (set) forming the read address. These memories have one cycle of latency, so the results of these will be passed to the next stage.

The pipeline is designed so a TLB could be inserted into this stage to support virtual memory, but that is currently not implemented.

### Instruction Fetch Data

In this stage, combinational logic compares each of the results read from the tag memories to the requested tag. If there is a cache hit, the instruction cache data address (formed from the way index and the set index) is issued to the instruction cache memory, which also has one cycle of latency.  If there is a miss, signals will queue a fill request in the load miss queue.

### Decode
Depending on instruction format, determine which operands are present, use multiplexers to extract them from the proper location within the instruction and map them to register file ports. Determine the latency of the instruction (number of execution stages in the pipeline), which later stages will use. 

Decode must occur before schedule is because the latter uses this information to update its scoreboard.

### Schedule

Every cycle, the schedule stage picks an instruction from one of the threads to issue.

The schedule stage detects and schedules around operand dependencies using scoreboards. There is a separate scoreboard for each thread, which contains a pending bit for each register. When the schedule stage issues an instruction, it sets the pending bit corresponding to the destination register. It delays issuing instructions for a thread if the the source and destination operand pending bits are not clear. When the result of an instruction is written back to the register file by the writeback stage, the destination pending bit is cleared in the scoreboard. Pending bits are also cleared for squashed instructions in the pipeline when a rollback occurs. 

There is a hazard because there are multiple execution pipelines of different lengths. If not scheduled properly, multiple instructions could arrive at the writeback stage during the same cycle. This must be avoided because only one instruction can be retired per cycle. The schedule stage prevents this by not scheduling instructions that would conflict. A shift register tracks which stages have active instructions and each thread checks the shift register position corresponding to the latency of the next instruction.

The schedule stage also tracks if a thread is waiting because the store buffer is full or a data cache miss has occurred. Instructions will not be issued again until a signal from the data cache marks the thread runnable again.

Some instructions require more than one cycle to complete. For example, scatter/gather vector memory operations need to perform a separate cache access for each lane. The schedule stage supports this by
issuing these instructions multiple times with a separate signal that counts which subcycle the instruction refers to. When a rollback occurs, the schedule stage will reset the subcycle to the one which triggered the rollback. 

The subcycle mechanism is generic and could also be used to support having fewer execution units than vector lanes.

### Operand fetch
The source register indices are issued to the register file, which has one cycle of latency.

The results then go to one of the following pipelines:

### Long latency arithmetic pipeline
Used for floating point operations and integer multiply.
Addition:
* Compare exponents
* Align smaller significand by shifting
* Add/subtract (invert the significand for logical subtraction).  Rounding occurs here.
* Leading zero detection
* Normalize/Round.  Post normalization rounding is only necessary for overflows.

Multiplication
* Multiply stage 1/Subtract exponents
* Multiply stage 2
* Multiply stage 3
* Multiply stage 4
* Normalize/Round (shared with addition pipeline)

### Short latency arithmetic pipeline
Simple operations (integer, logical) that can execute in one stage. This also checks for branches.

### Data Cache Tag
Similar to the instruction cache, the first stage performs a tag lookup on all ways in parallel.

### Data Cache Data
If there is a cache hit, look up the data.  The data cache is write through.  Stores go into a request queue to be sent to the L2 cache.

### Writeback

Generates signals to update the register file. This also detects and raises signals to indicate a rollback is required.

## Interconnect
The L1 data cache uses a write-through, snooping write-update design.  Writes are not applied directly to the L1 cache but are instead latched into a store queue and eventually sent to the L2 cache. The L2 cache updates
its own internal cache line (the L2 cache is write-back and allocates both on read and write misses).
The L2 then broadcasts the update to all cores.  Each core snoops the L2 responses. If it has the cache
line in its data cache, it will update it.

Data memory is updated a cycle after tag memory.  This ensures there isn't a hazard in this implementation
that reads from data memory a cycle after checking the tag.

## Changes from V1 architecture
- It is more deeply pipelined to improve clock rate. The instruction and data caches 
now have two stages, and the floating point arithmetic pipeline has 5 cycles of latency instead of 3.
- The floating point unit supports proper IEEE 754 round-towards-nearest mode.
- A scoreboard is used to track RAW and WAW dependencies. The previous implementation
would stall a thread whenever a long latency instruction was issued. The new design allows
multiple non-dependent, long latency instructions from the same thread to be in the 
pipeline. This also makes it easier to add more stages or change the structure of the backend of the pipeline, because earlier stages of the pipeline no longer make an assumption that dependent instructions can be issued back-to-back.
- The arithmetic and memory pipelines are structured in parallel instead of being end-to-end.
- This design does not have result forwarding logic. This was a timing critical path in the previous design. The scoreboard eliminates the need for this.  Because the arithmetic and memory stages are now parallel, there are no places where an intermediate result can be forwarded anyway.
- There is now only one point where rollbacks can be triggered from (the writeback stage). This simplifies the rollback logic  because it no longer needs to reconcile simultaneous rollbacks for multiple threads. There is simply a  'rollback_thread' signal that goes to all stages. Each can check the current thread  against it and rollback if there is a match. This reduces combinational delay.
- The central cache directory is removed. Instead, each core has a second read port on its tag memory and snoops broadcasts from the L2 cache.  This potentially reduces area (having one triple ported SRAM instead of two dual ported) and allows allocate-on-fill instead of allocate-on-miss, which should improve hit rate by having more recent LRU data.

