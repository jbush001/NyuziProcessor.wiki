# Microarchitecture

## Execution Pipeline

Each core uses a single-issue, in-order execution pipeline with multiple hardware threads to hide pipeline and memory latency. The highly parallel workloads this processor is intended for break down easily between threads, which allows keeping the execution units highly utilized. It has a wide (16 lane) SIMD vector execution pipeline, supporting both floating point and integer operations. Vector and scalar share the same arithmetic unit. Scalar operands are duplicated across all pipelines, which allows mixing scalar and vector operands. When there is a scalar result, the value from the lowest lane is used. 

When a data cache miss, branch, or exception occurs, a thread is 'rolled back'. Subsequent instructions in the pipeline that were speculatively executed are squashed (removed) and the program counter is reset to the offending instruction. A pipeline stage can
trigger a rollback by setting a signal that will move down the pipeline and be handled by the writeback stage.

This processor supports a single, unified, coherent physical memory space shared across all threads and cores to simplify software.  Each core has L1 instruction and data caches, and all the cores share a L2 cache via a switched interconnect.

Here is a diagram of the execution pipeline for a single core:

<center>![Pipeline Diagram](https://github.com/jbush001/GPGPU/wiki/v2-pipeline-diagram.png)</center>

### Instruction Fetch Tag

The tag stage maintains a program counter for each thread.  Each cycle, it selects a thread and issues its program counter to the instruction cache tag memory. It tracks threads that are waiting on an instruction cache misses and avoids requesting them. It will also avoid making a request if the corresponding instruction FIFO in the schedule stage is full. This stage always predicts that branches are not taken.

There is a separate bank of tag memory (and valid bits) for each way of the instruction cache. These are read in parallel, with the low bits of the instruction address (set) indexing into tag memory. These memories have one cycle of latency, so the results of these will be passed to the next stage.

The pipeline is designed so a TLB could be inserted into this stage to support virtual memory, but that is currently not implemented.

### Instruction Fetch Data

In this stage, combinational logic compares each of the results read from the tag memories to the requested tag. If there is a cache hit, the instruction cache data address (formed from the way index and the set index) is issued to the instruction cache memory, which also has one cycle of latency.  If there is a miss, signals will queue a fill request in the load miss queue.

### Decode
Depending on instruction format, determine which operands are present, use multiplexers to extract them from the proper location within the instruction and map them to register file ports. Determine the latency of the instruction (number of execution stages in the pipeline), which later stages will use. 

Decode must occur before schedule is because the latter uses this information to update its scoreboard.

### Schedule

Every cycle, the schedule stage picks an instruction from one of the threads to issue.

The point of having hardware multithreading is to keep the pipeline utilized in a situation where an instruction cannot be issued for a thread, because of:

 - Data cache misses.
 - Instruction cache misses.
 - Data dependencies between instructions (that is, one instruction depends on the result of another)

The schedule stage detects and dynamically schedules around operand dependencies using scoreboards. Each thread has its own scoreboard, which in turn contains a pending bit for each register. 

1. When the schedule stage issues an instruction, it sets the pending bit corresponding to the destination register. 
2. When the result of an instruction is written back to the register file by the writeback stage, the destination pending bit is cleared in the scoreboard. Pending bits are also cleared for squashed instructions in the pipeline when a rollback occurs. 
3. Before issuing an instruction, the schedule stage checks the pending bit for the sources and destination registers of that instruction.  If they are not clear, it delay issuing that thread.

There is a hazard because there are execution pipelines of different lengths. If not scheduled properly, multiple instructions could arrive at the writeback stage during the same cycle. This must be avoided because only one instruction can be retired per cycle. The schedule stage prevents this by not issuing instructions that would conflict. A shift register--shared between all threads--tracks which stages have active instructions and each thread checks the shift register position corresponding to the latency of the next instruction.

The schedule stage also tracks if a thread is waiting because the store queue is full or a data cache miss has occurred. Instructions will not be issued again until a signal from the data cache marks the thread runnable again.

Some instructions need more than one cycle to complete. For example, scatter/gather vector memory operations need to perform a separate cache access for each lane. The schedule stage supports this by
issuing these instructions multiple times with a separate signal that counts which subcycle the instruction refers to. When a rollback occurs, the schedule stage will reset the subcycle to the one which triggered the rollback. 

The subcycle mechanism is generic and could also be used to support having fewer execution units than vector lanes or other complex instructions.

### Operand fetch
The source register indices are issued to the register file, which has one cycle of latency. This stage contains vector and scalar register files (each with two read ports and one write port). The register file contains a full set of registers for each thread. The thread ID (0-3) is concatenated to the register index to form the full register address.

The results then go to one of the following pipelines:

### Long latency arithmetic pipeline
Used for floating point operations and integer multiplication.
Addition:
* Compare exponents
* Align smaller significand by shifting. This stage collects guard, round, and sticky bits from the shifted out bits for rounding.
* Add/subtract (invert the significand for logical subtraction). Pre-normalization rounding occurs here.
* Leading zero detection on significant for normalization.
* Normalize/Post normalization rounding (only necessary for overflows).

Multiplication
* Multiply stage 1/Subtract exponents
* Multiply stage 2
* Multiply stage 3
* Multiply stage 4
* Normalize/Round

### Short latency arithmetic pipeline
Simple operations (integer, logical) that can execute in one stage. This also checks for branches.

### Data Cache Tag
Like the instruction cache, the first stage performs a tag lookup on all ways in parallel.

### Data Cache Data
If there is a cache hit, read the data from cache SRAM.  The data cache is write through and does not allocate on store misses.  Stores go into a request queue to be sent to the L2 cache.

Data SRAM has a 512 bit wide interface. This allows performing a vector load operation in a single cycle.  The store queue is also 512 bits wide. This stage will align smaller writes and set a 64 bit write mask (which has a single bit for each 8 bit lane). 

If there is a data cache read miss or a write occurs to a full store queue, the writeback stage will issue a rollback signal for the current thread and the thread select stage will mark the thread as un-runnable. 

When a load miss occurs, a parallel lookup occurs on all valid entries in the load miss queue (keying on tag/line). If there is a match, the appropriate bit in the thread mask are set to indicate multiple threads are waiting on the entry. If there is not a hit, a new load miss queue entry is allocated.

When a load miss is filled (specifically, when an acknowledgement is received from the L2 cache), the load miss queue will check with threads are waiting on that request and will issue a signal to the thread schedule stage to wake them up.

The processor uses a relaxed consistency model. Because the pipelines issue and retire memory instructions in-order, R->R, and W->W ordering is consistent. However, W->R ordering is relaxed between threads because execution of a thread can proceed while a write is pending in the store queue. This is technically known as "processor consistency" (PC). The membar instruction can be used to provide explicit ordering. If there is an unacknowledged write in the store queue, the membar instruction will suspend the current thread until the L2 cache acknowledges the write, which guarantees all other L1 caches reflect the store.

Any pending writes in the store queue will be visible to the thread that issued them via bypass logic from the store queue. However, other threads running on the same core will not see the value until the L2 cache acknowledges it. 

### Writeback
This stage performs the following functions
- Generates signals to update the register file. For vector results, a mask signal with one bit per lane will indicate which lanes should be updated.
- Extract and align cache line data for memory loads. 
- Assert the rollback control signals, which either be raised by earlier pipeline stages or triggered in teh writeback stage by interrupts.

Interrupts cause a rollback to ensure that any pending instructions that could cause rollbacks for the previous code path have been squashed. If a thread is currently blocked (waiting for a memory access), the interrupt will reset its program counter, but it will remain blocked until the previous wait was satisfied to avoid race conditions with spurious wakeups further on.

## L2 Cache and Interconnect
The L1 data cache uses a write-through, snooping write-update design.  The L2 cache is non-inclusive/non-exclusive (NINE). This means lines in the L1 cache may or may not have corresponding lines in the L2 cache (and vice versa). 

The cores communicate with the L2 cache using a split transaction protocol. Each message placed on the bus is referred to as a packet. When there is a packet to send from the core to the L2 cache (for example, a L1 data cache miss), the core asserts the 'valid' signal and puts its signals on the L2 request interface (l2req). Each packet contains an entire 64 byte cache line for loads and stores. The 64 bit store mask is also contained in store packets.

Multiple transactions may be pending and transactions may be completed out of order (they are reordered by the restart mechanism described below). When the L2 cache has finished processing a request, it will put a packet on the L2 response interface (l2rsp) and assert the 'valid' signal. All units that communicate with the L2 cache monitor the L2 response interface. Identifier fields in the packet indicate which request the response is associated with.

When a cache miss occurs, the L2 cache places the request in a request queue. A state machine loads the data from external memory. When the transaction finishes, the packet is restarted at the beginning of the L2 cache pipeline (along with the loaded data).  There is also a separate writeback queue for data that must be stored back to main memory.  The writeback queue takes precedence over the load miss queue to avoid loading stale data.

The L2 cache uses the AMBA AXI protocol to talk to main memory, but this is entirely encapsulated in one Verilog module and could be easily replaced.

The L2 cache is pipelined and has four stages:
* Arbitrate - Pick one request to process from all of the cores and the restarted request  (the latter always takes priority)
* Tag - Issue memory address to tag memory which has one cycle of latency.  Dirty bits are also checked here.
* Read - If this is an L2 cache hit, read the existing data in the cache line.  If it is a fill, read data that should be written back in a dirty evicted line.  Assert signals that will update tag memory if needed.
* Update - issue signals that will update cache memory, combining with previously read data per byte based on the store mask. 

### Cache Coherence

Because this system uses a write-through cache, there is no notion of 'dirty' or 'exclusive' cache line states as there would be in a system with a write-back cache. As such, we don't need a complex coherence protocol to obtain exclusive access to a line. However, we do still need a way of updating L1 data cache lines when a write occurs. 

Writes are not applied directly to the L1 cache but are instead latched into a store queue and eventually sent to the L2 cache. The L2 cache updates its own internal cache line (the L2 cache is write-back and allocates both on read and write misses). The L2 then broadcasts the update to all cores.  Each core snoops the L2 responses.  It takes three cycles to process an L2 response.  
- The first stage sends the address from the response to tag memory to determine if it is the cache.  
- A cycle later, the result comes back from tag RAM.  If this is a new cache line fill, it will assert signals that will update tag RAM.
- Data memory is updated a cycle after tag memory.  This ensures there isn't a hazard in this implementation that reads from data memory a cycle after checking the tag.

There is an optimization in the L2 cache where, if a full line is written as a block vector store and the line is not cache resident, it won't bother to try to load it from memory; it will just put the new data into the line.

### Synchronized load/stores

Synchronized load/stores are used to enable primitives such as spinlocks or atomic counters.

When a synchronized load memory instruction is performed, an internal register in the L2 cache latches the address of the load (one register is reserved per thread). If another write occurs to that cache line, the internal register is invalidated. When a synchronized store is performed, the value is checked. If it does not match or is not valid, the store will fail and zero will be stored in the source register. If it does match, the store proceeds and a one is stored in the source register.

To guarantee proper operation, a synchronized load must atomically set the internal register in the L2 _and_ return the current data in that line. Synchronized loads always act like L1 cache misses to ensure atomicity.

Synchronized loads perform a round trip, blocking the thread until a response has been received from the L2 cache. To reuse logic, the cache load miss hardware is used to perform this operation.