The version 2 microarchitecture is a complete redesign, implementation of which is currently in progress.  Goals were:
- Improve clock rate
- Scale up to larger core counts

## Status
- Floating point execution pipeline working (add/sub/mul/reciprocal)
- L1 instruction and data caches implemented
- Ring bus protocol implemented and tested for single core
- Cache coherence protocol implemented but not tested
- L2 cache not implemented

## Execution Pipeline
<center>![Pipeline Diagram](https://github.com/jbush001/GPGPU/wiki/v2-pipeline-diagram.png)</center>

### Instruction Fetch
- Maintains a program counter for each thread.
- Each cycle, it selects a thread using a round robin algorithm and issues 
its program counter to the instruction cache. It skips threads that are 
already waiting on an instruction cache miss or if the corresponding 
instruction FIFO is almost full.
- The tag stage contains four tag banks (one for each way in the
instruction cache). The low bits of the instruction address (set) index 
into the memories. Tag banks have one cycle of latency.
- In the next stage, combinational logic compares each of the results read from the tag memories
to the requested tag. If there is a cache hit, the instruction cache data
address (formed from the way index and the set index) is issued
to the instruction cache memory, which also has one cycle of latency.
- Data memory is naturally updated a cycle after tag memory because of the way
the ring interface is structured.  This ensures there isn't a hazard in this implementation
that reads from data memory a cycle after checking the tag.

### Decode
- Depending on instruction format, determine which operands are present, use multiplexers 
to extract them from the proper location within the instruction and map them to register 
file ports.
- Determine the latency of the instruction (number of execution stages in the pipeline), 
which later stages will use. Enqueue the returned instruction in the corresponding
instruction FIFO.

Decode must occur before schedule is because the latter uses this information to track 
register dependencies.

### Schedule
* Select a thread in a round robin fashion to issue an instruction from. 
* A scoreboard tracks read-after-write dependencies and write-after-write dependencies.
One bit is reserved for each register. Each time this stage issues an instruction, the bit 
corresponding to the destination register for that instruction is set to indicate it is busy. 
If the destination or one of the source operands of the next instruction is set in the
scoreboard, that strand will not be issued that cycle (the former handles WAW and WAR dependencies,
the latter RAW).
* When a rollback occurs, destinations for squashed instructions must be cleared in 
the scoreboard.
* When the instruction completes in the writeback stage, a signal goes back to
the scoreboard to clear the pending bit. 
* There is a hazard at the writeback stage because execution units have pipelines of 
different lengths. This means instructions issued in different cycles can arrive in the same 
cycle.  Since there is only one write port on the register file, only one instruction can
be retired per cycle. This stage schedules around that by keeping a shift register that 
tracks instructions in the pipeline and avoids issuing instructions that would conflict.
* The schedule stage also maintains a finite state machine for each thread. If the
thread blocks on a data cache access, it will be marked unrunnnable until the
cache signals it has gotten the data.
* There is general support for multi-cycle instructions. When one is encountered,
the same instruction will be issued multiple times with an additional signal that indicates
which cycle this is. This includes:
  * Scatter/gather memory transfers, which need a separate cycle per lane
  * If the number of execution units is configured to be less than the vector width.

### Operand fetch
The source register indices are issued to the register file, which has
one cycle of latency.

The results then go to one of the following pipelines.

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
Simple operations (integer, logical) that can execute in one stage.
This also checks for branches and dispatches them.

### L1 data cache
Similar to the instruction cache, the first stage performs a tag lookup and the
second stage does the data access, which can be either a read or a write. The
cache is write-back/write-allocate.

## Interconnect
The L1 data cache uses a write-through, snooping write-update design.  Writes are not applied directly to the L1 
cache but are instead latched into a store buffer and eventually sent to the L2 cache. The L2 cache updates
its own internal cache line (the L2 cache is write-back and allocates both on read and write misses).
The L2 then broadcasts the update to all cores.  Each core snoops the L2 responses. If it has the cache
line in its data cache, it will update it.

## Changes from previous architecture
- It is more deeply pipelined to improve clock rate. The instruction and data caches 
now have two stages, and the floating point arithmetic pipeline is longer.
- A scoreboard is used to track RAW and WAW dependencies. The previous implementation
would stall a thread whenever a long latency instruction was issued. The new design allows
multiple non-dependent, long latency instructions from the same thread to be in the 
pipeline. Part of this is to compensate for the longer arithmetic pipeline without
having to add more threads, but it is also an attempt to improve utilization in general.
This also necessitated moving the decode stage before the schedule stage.
- The arithmetic and memory pipelines are now structured in parallel instead of being end-to-end.
- The bypass network is gone. This was a timing critical path in the previous design.
Because the arithmetic and memory stages are now parallel, there are no places where
an intermediate result can be forwarded.
- Because of the way the pipeline is laid out, there is now only one point where rollbacks
can be triggered from (the writeback stage). This simplifies the rollback logic 
because it no longer needs to reconcile simultaneous rollbacks for multiple threads. There 
is simply a  'rollback_thread' signal that goes to all stages. Each can check the current 
thread  against it and rollback if there is a match. This reduces combinational delay.
- The central directory is removed.  Instead, each core has a second read port on its tag
memory and snoops broadcasts from the L2 cache.  This reduces area somewhat and allows 
allocate-on-fill instead of allocate-on-miss, which should improve hit rate by having
more recent LRU data.

