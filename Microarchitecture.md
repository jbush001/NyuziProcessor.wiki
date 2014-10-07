<!--- Begin Auto Generated TOC --->
## Contents
<li><a href="#introduction">Introduction</a></li>
<ol>
  <li><a href="#execution-pipeline">Execution Pipeline</a></li>
  <ol>
    <li><a href="#instruction-fetch-tag">Instruction Fetch Tag</a></li>
    <li><a href="#instruction-fetch-data">Instruction Fetch Data</a></li>
    <li><a href="#instruction-decode">Instruction Decode</a></li>
    <li><a href="#thread-select">Thread Select</a></li>
    <li><a href="#operand-fetch">Operand fetch</a></li>
    <li><a href="#multi-cycle-arithmetic-pipeline">Multi-cycle arithmetic pipeline</a></li>
    <li><a href="#single-cycle-arithmetic-pipeline">Single-cycle arithmetic pipeline</a></li>
    <li><a href="#data-cache-tag">Data Cache Tag</a></li>
    <li><a href="#data-cache-data">Data Cache Data</a></li>
    <li><a href="#writeback">Writeback</a></li>
  </ol>
  <li><a href="#l2-cache-subsystem">L2 Cache Subsystem</a></li>
  <ol>
    <li><a href="#l1l2-cache-interconnect">L1/L2 Cache Interconnect</a></li>
    <li><a href="#l2-cache">L2 cache</a></li>
    <li><a href="#cache-coherence">Cache Coherence</a></li>
    <li><a href="#synchronized-loadstores">Synchronized load/stores</a></li>
</ol>
<!--- End Auto Generated TOC --->

# Introduction

This processor is optimized for highly parallel, uniform workloads. It uses a number of forms of parallelism: there are multiple cores, each with multiple threads and wide 16-lane SIMD vector arithmetic unit.  It is deeply pipelined, with 13 stages for floating point instructions and 8 stages for integer instructions.

## Execution Pipeline

Each core has a single-issue, in-order execution pipeline. Multiple hardware threads are used to keep arithmetic units busy. When a thread cannot issue an instruction because of a cache miss or data dependency, the core schedules other threads. Each hardware thread looks like a separate processor to software, with a full set of general purpose registers. However, the threads share L1 caches and arithmetic pipelines, alternating access each cycle.

When a data cache miss, branch, or exception occurs, the core *rolls back* the thread. It *squashes* (removes) instructions in the pipeline that were issued after the offending instruction and resets the program counter to the appropriate location. If a branch instruction caused the rollback, it resets the program counter to the target of the branch and continues execution from there.  If a cache miss caused the rollback, it resets the program counter to the memory instruction that caused the miss and suspends execution of the thread until the memory subsystem satisfies it. When it has, it reissues the memory instruction.

There are 16 parallel arithmetic pipelines, one for each vector lane. Instructions can mix scalar and vector operands. Scalar operands are duplicated across all pipelines. Scalar-only instructions use the lowest lane. The processor supports *predication*, which allows writing back results to a subset of vector lanes, specified with a mask register.

Here is a diagram of the execution pipeline for a single core (click to expand):

[![](https://github.com/jbush001/NyuziProcessor/wiki/v2-execute-pipeline.png)](https://github.com/jbush001/NyuziProcessor/wiki/v2-execute-pipeline.png)

### Instruction Fetch Tag

This stage contains a program counter for each hardware thread. It selects one to issue to tag memory each cycle, skipping threads that are waiting on instruction cache misses or who's instruction FIFOs in the thread select stage are full. It increments the program counter that was issued, thereby always predicting branches are not taken.

There is a separate bank of tag memory for each way of the instruction cache. The cache reads these in parallel, using the low bits of the instruction address (the set index) as the tag memory address. These memories have one cycle of latency, so the next stage processes the result. Tag memory has independent read and write ports, so it can process a read the same cycle the memory subsystem is fulfilling a cache miss.

The pipeline is designed so a TLB could be inserted into this stage to support virtual memory, but that is not currently implemented.

### Instruction Fetch Data

This stage compares each of the way tags read in the last stage to the requested tag. If there is a cache hit, the instruction cache data address--formed from the way and the set indices--is issued to the instruction cache data memory, which also has one cycle of latency.  If there is a miss, it enqueues a fill request in the instruction cache load miss queue. Both the L1 instruction and data caches are _lockup free_: they can continue to process cache requests while misses are pending. This allows thread to hide the latency of memory requests.

### Instruction Decode

The decode stage determines which register operands are needed for the instruction, uses multiplexers to extract the register indices from the proper location within the instruction, and maps them to register file ports. It determines the latency of the instruction (number of execution stages in the pipeline). The thread selection uses decoded information to update its scoreboard and track register writeback conflicts.

### Thread Select

Each cycle, the thread select stage picks an instruction from one of the threads to issue. It skips threads that are unable to run, which occurs because of operand dependencies, structural hazards, and cache misses. It uses a round robin selection policy, switching threads each cycle when possible.

It tracks operand dependencies using *scoreboards*. An operand dependency occurs when an operand to an instruction is result of a previous one.  For example, in the following example, the second instruction uses register s0, which is the result of the first instruction. It takes several cycles for the result of an instruction to be computed, so if thread select stage were to issue the dependent instruction issued too soon after, it would not get the proper value:

```asm
    add_f s0, s1, s2
    add_f s3, s0, s4
```

Each thread has its own scoreboard, which contains a pending bit for each register. The scoreboard operates as follows:

1. When the thread select stage issues an instruction, it sets the pending bit for the destination register. 
2. When the writeback stage updates the register file with the result of an instruction, it clears the pending bit for the destination register.  The thread select stage also clears pending bits for instructions that are squashed in the pipeline when a rollback occurs.
3. Before issuing an instruction, the thread select stage checks the pending bit for the sources and destination registers of that instruction. If they are not clear, it doesn't issue the thread that cycle.

There is a hazard at the writeback stage because the execution pipelines have different lengths. This makes it possible for instructions issued in different cycles to arrive at the writeback stage during the same cycle. This must be avoided because the writeback stage can only retire one instruction per cycle. The thread select stage handles this by delaying issuing instructions that conflict. A shift register, shared between all threads, tracks which stages have active instructions. Each thread checks the appropriate shift register bit based on the latency of the next instruction to be issued.

The thread select stage tracks if a thread is waiting because the store queue is full or a data cache miss has occurred. It doesn't issue instructions from a waiting thread until a signal from the data cache marks it runnable again.

Some instructions need to be issued more than once to complete. For example, scatter/gather vector memory operations perform a separate cache access for each lane. The thread select stage issues these instructions multiple times with a separate subcycle counter signal. When a rollback occurs, the thread select stage resets the subcycle to the one that triggered the rollback. The subcycle mechanism is generic and could be used to support having fewer execution units than vector lanes or other complex instructions.

This stage has two substages.  The first cycle after an instruction comes out of the instruction FIFO, its scoreboard mask is computed.  In the next cycle the instruction is selected.

### Operand fetch

In the operand fetch stage, the source register indices are issued to the register file, which has one cycle of latency. This stage contains vector and scalar register files, each with two read ports and one write port. The register file contains a full set of registers for each thread. The thread ID is combined to the register index to form the read address for register memory. 

There are two substages internally: the first cycle, the operands are fetched and the second cycle multiplexers select steer the results the appropriate operand slots.

It directs the operands to one of the following pipelines:

### Multi-cycle arithmetic pipeline
This pipeline has 5 stages and is used for floating point operations and integer multiplication.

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

### Single-cycle arithmetic pipeline
Simple operations (integer, logical) that execute in one stage. This also checks for branches.

### Data Cache Tag
Like the instruction cache, the first stage performs a tag lookup on all ways in parallel. However, tag memory in this stage has two read ports and one write port. The second read port allows cache snoop operations (described in the cache coherence section below) to occur without interrupting normal read accesses.

### Data Cache Data
If there is a cache hit, this stage reads the data from cache SRAM.  Data SRAM has a 512 bit wide read interface, so a contiguous vector load occurs in one cycle.  

The data cache is write through and doesn't load a cache line on store misses (it is "write-no-allocate").  Stores are inserted into a request queue to be sent to the L2 cache. The store queue is also 512 bits wide. This stage aligns smaller writes and sets a 64 bit write mask (which has a single bit for each 8 bit lane).

If there is a load miss or a store occurs and the store queue is full, it rolls back the thread and suspends it. When a load miss is filled, the load miss queue issues a signal to the thread select stage to wake the threads up.

### Writeback
This stage performs the following functions:
- Generates signals to update the register file. For vector results, a mask signal with one bit per lane indicates which lanes to update.
- Extracts and aligns cache line data for memory loads. 
- Asserts the rollback control signals, which either be raised by earlier pipeline stages or triggered in the writeback stage by interrupts. Rollbacks are only asserted from this stage for simplicity.  Because instructions are serialized before arriving here, this ensures only one rollback needs to be handled at a time.

Exceptions are "precise" in this architecture. When an exception occurs, the processor guarantees that all instructions before the instruction that caused the exception are retired, and no instructions after it are. Although instructions are issued in-order, because the execution pipelines have different lengths, they may be *retired* (have their results written back to the register file) out of order. The rollback logic must consider this to keep exceptions precise.

Interrupts cause a rollback to ensure that any pending instructions that can cause rollbacks for the previous code path have been squashed. If a thread is currently blocked (waiting for a memory access), the interrupt resets its program counter, but the thread remains blocked until the previous wait was satisfied.  This avoids race conditions that can occur when the wakeup is signaled.

## L2 Cache Subsystem
To simplify software, this processor supports a coherent physical memory space shared across all threads and cores. Each core has its own L1 instruction and data caches, and all the cores share the L2 cache.

### L1/L2 Cache Interconnect
The cores communicate with the L2 cache using a split transaction protocol. This document refers to the message placed on the bus as a packet. When there is a packet to send from a core to the L2 cache (for example, a L1 data cache miss) the core asserts the 'valid' signal and puts its signals on the L2 request interface (l2req). The L2 cache asserts an acknowledgement signal when it can process the request (there is a separate acknowledgement per requestor to allow arbitration among multiple simultaneous requests). Each packet contains an entire 512 bit cache line for loads and stores. The 64 bit store mask is also contained in store packets.

When a load miss occurs, a parallel lookup occurs on all valid entries in the load miss queue (keyed by tag/line). If there is a match, the appropriate bit in the thread bitmap are set to indicate the thread is waiting on the entry. If there is a cache miss, a new load miss queue entry is allocated.

The L1 data cache is write-through. Stores do not immediately update the L1 cache but are instead inserted into a store queue and eventually sent to the L2 cache. The L2 cache updates its own internal cache line,  then broadcasts the update to all cores. 

### L2 cache
The L2 cache is write-back and allocates both on read and write misses. When a cache miss occurs, the L2 cache places the request in a queue. A state machine loads the data from external memory. When the transaction finishes, the packet is restarted at the beginning of the L2 cache pipeline along with the loaded data. There is also a writeback queue for data that must be stored back to main memory.  Requests in the writeback queue are processed before those in the load miss queue to avoid loading stale data. The L2 cache uses the AMBA AXI protocol to communicate with main memory, but this is encapsulated in one module that can be replaced to support different protocols.

Multiple transactions may be pending and the L2 cache may complete transactions out of order; transactions are reordered by the restart mechanism described below. When the L2 cache finishes processing a request, it puts a packet on the L2 response interface (l2rsp) and assert the 'valid' signal. All units that communicate with the L2 cache monitor the L2 response interface. Identifier fields in the packet indicate which request the response is associated with.

The L2 cache is pipelined and has four stages:

[![](https://github.com/jbush001/NyuziProcessor/wiki/l2-pipeline.png)](https://github.com/jbush001/NyuziProcessor/wiki/l2-pipeline.png)

* Arbitrate - Picks one request to process from all of the cores and the restarted request (the latter always takes priority to avoid deadlock in the case that the miss queue fills up).
* Tag - Issues memory address to tag memory which has one cycle of latency.  Dirty bits are also checked here.
* Read - If this is an L2 cache hit, reads the existing data in the cache line.  If it is a fill, read data to write back in a dirty evicted line.  Assert signals that update tag memory if needed.
* Update - Issues signals that update cache memory, combining with previously read data per byte based on the store mask. 

The L2 cache is not *inclusive* or *exclusive*: A cache line may only be in the L1 cache, only in the L2 cache, or in both. 

### Cache Coherence
The L1 data cache uses a snooping write-update protocol. Because this system uses a write-through cache, there is no notion of 'dirty' or 'exclusive' L1 cache line states as there are with a write-back cache. Therefore it doesn't need a complex coherence protocol to obtain exclusive access to a line. However, it does need to update L1 data cache lines in other L1 caches when a write occurs. There are three rules that a coherence protocol must adhere to:

1. If a processor writes to a memory location and later reads back from it, and no other processors writes to that location in between, it must get the same value back. 
2. When a processor writes to a location other processors must eventually "see" it (read the new value if they access the same address). 
3. All processors must see writes in the same order--although not necessarily the order written. If one processor reads A then read B from a memory location, another processor cannot read B then read A. 

Rule 1 is enforced by bypass logic in the store queue that makes a pending write visible to the thread that issued it. The write update mechanism enforces rule 2. Because all writes go first to the L2 cache (without updating the L1D cache), which serializes the results and broadcasts it to all cores, rule 3 is observed. The store bypass logic also does not make writes visible to other threads on the same core to enforce this rule.

Each core "snoops" L2 responses for store updates.  It takes three cycles to process a message from the L2 cache.  The response logic handles both store updates and L1 load miss fills: 
- The first stage sends the address from the response to L1D tag memory to determine if it is the cache. L1D tag memory has two read ports so this occurs in parallel with accesses from the instruction pipeline. 
- A cycle later, the result comes back from tag RAM.  If this is a new cache line fill, it asserts signals that update tag RAM.
- Data memory is updated a cycle after tag memory.  This ensures there isn't a race condition, as the CPU pipeline reads data memory a cycle after checking the tag.

This processor uses a relaxed consistency model. Because the pipelines issue memory instructions in-order, read-to-read, and write-to-write ordering is consistent. However, write-to-read ordering is relaxed between threads because execution of a thread can proceed while a write is pending in the store queue. This is known as "processor consistency" (PC). The **membar** (memory barrier) instruction enforces explicit ordering. If there is an pending store in the store queue, the membar instruction suspends the current thread until the L2 cache acknowledges it. This guarantees all other L1 caches reflect the store.

There is an optimization in the L2 cache: if a full line is written as a block vector store and the line is not cache resident, it doesn't load it from memory but rather puts the new data into the line.

### Synchronized load/stores
Synchronized load/stores are used to enable primitives such as spinlocks or atomic counters. When a synchronized load memory instruction is performed, the L2 cache latches the address of the load in an internal register (one register is reserved per thread per core). If a write occurs to that cache line by another thread, it invalidates the internal register. Synchronized store operations check this register: if the address has been invalidated, the synchronized store fails and zero is written back to the source register. If it does match, the store proceeds and a one is written back to the source register.

To guarantee proper operation, a synchronized load must atomically set the internal register in the L2 _and_ return the current data in that line. Synchronized loads always behave like L1 cache misses to ensure atomicity. The cache load miss queue handles this request.