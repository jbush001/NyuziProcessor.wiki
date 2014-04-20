# 

## Processor Pipeline
Each core uses a simple single issue, in-order pipeline with multiple hardware threads. The types of tasks this processor is designed for are naturally amenable to being heavily multi-threaded, eliminating the need for more complex multiple issue or out-of-order issue logic. This is philosophically similar to Sun's Niagara architecture.

When an instruction is unable to continue (for example, because of a data cache miss), the pipeline cannot be stalled, since that would hold up other threads and defeat the whole purpose of multi-threading.  Instead, the thread is "rolled back." Any subsequent instructions for that thread in the pipeline will turned into NOPs and the program counter will be reset to that of the offending instruction. Instructions from other threads within the pipeline will continue to execute to completion. When the thread can run without blocking, it will be restarted.

This design also uses a unified pipeline. Vector and scalar operations use the same arithmetic unit, with 16 independent scalar lanes. The vector and scalar versions of an instruction use the same instruction format and share decoding logic, so most operations are available for both operand types. When a vector operand is processed, its values are split to each lane.  Scalar operands are duplicated across all pipelines.  When there is a scalar result, the value from the lowest pipeline is used. This allows mixing scalar and vector operands. 

The core pipeline has six stages:

<center>![Pipeline Diagram](v1-pipeline-diagram.png)</center>

### Instruction Fetch
Maintains program counters for four hardware threads (which the rest of this document will refer to as strands). Each strand has a small FIFO of instructions which the instruction fetch stage attempts to keep full. Each cycle, the instruction fetch stage issues a program counter from one strand to the instruction cache. 

Each strand logically looks like a separate processor to software. It has an independent program counter and set of architectural registers.

<center>![Instruction Fetch](v1-instruction-fetch.png)</center>

This stage tracks instruction cache misses on a per strand basis.  When a miss occurs, it will set a flag to mark it waiting and will stop issuing its PC to the instruction cache.  When the miss is fulfilled, the instruction cache will assert a signal which will clear the waiting flag and allow the instruction fetch stage to continue fetching instructions for that strand.

The instruction fetch stage utilizes a simple static branch prediction scheme. Forward conditional branches are predicted not taken and backward conditional branches are predicted taken. This scheme is optimized for loops. When a branch is predicted taken, the instruction fetch stage will automatically begin fetching from the target address. A bit is set to indicate which way the branch was predicted, and it travels down the pipeline with the instruction. The execute stage will determine if the branch was actually taken and whether the branch was predicted correctly, based on register values, which aren't known until then.

### Strand Select
Each cycle, this stage selects a strand to issue an instruction from (i.e. to send to the decode stage). The strand select stage uses a round robin algorithm to select the next strand. The strand ID is propagated down the pipeline with the instruction. 

The main point of having multiple strands is to keep the pipeline utilized in a situation where an instruction cannot be issued for a strand, which can occur because of:

 - Data cache misses.
 - Instruction cache misses.
 - RAW dependencies for floating point instructions. Floating point instructions have four cycles of latency. If the result is referenced immediately after, it will not be available. The strand scheduler will mark these instruction unable to run for that number of cycles and will fetch other strands.
 - RAW dependencies for load instructions. Load instructions have two cycles of latency because the result will not be available until after the memory access stage.

Note that the system doesn't explictly detect or track RAW dependencies, but instead always inserts some number of clocks of delay after an instruction that could have a RAW dependency. This simplifies the strand select stage, but will suspend a strand in some cases where could possibly continue.

The strand select stage is also responsible for handling of strided and scatter/gather memory operations.  When one of these instructions is issued, the strand select stage will stop fetching new instructions for that strand, and will issue the same instruction 16 times (one for each lane).  It also generates extra signals that indicate which register lane the instruction is for.

Each strand has a finite state machine that tracks its current state:

<center>![Strand FSM](v1-strand-fsm.png)</center>

* __READY__ The strand can be scheduled, assuming there is an instruction available from
the fetch stage.
* __VECTOR_LOAD__/__VECTOR_STORE__ As described above, while the strand is in the midst of transferring vector lanes, it is in the state. Note that a cache miss may occur in the middle of a transfer.  In this case, the strand FSM keeps track of the last word that was transferred successfully and will begin issuing from that index when the strand is resumed.
* __RAW_WAIT__ As described above, when a long latency instruction has been issued, it will go into this state for 3 cycles.  When those are finished, it will return to the READY state (note, it is possible that a cache miss will occur during this, which will transfer into the CACHE_WAIT state).
* __CACHE_WAIT__ The strand will be in this state if the store buffer is full or if a data cache read miss occurs. It will remain in this state until the cache signals it to wake up.

### Instruction Decode

Decodes the destination register type and index, which is propagated down the pipeline and used for bypassing. The register file contains vector and scalar register files (each with two read ports and one write port). The decode stage issues four read addresses to the register file. The register file has one cycle of latency, and runs in parallel with the instruction decode stage--the latter sends unregistered control signals to the register files.

The register file contains a full set of registers for each strand. The strand ID (0-3) is concatenated to the register index to form the full register address.

### Execute

Selects the appropriate store value, mask, and operand values from the register file results.  This also performs bypassing of arithmetic results that have not been written to the register file from downstream stages. Because the processor supports masking, each vector lane has a separate bypassing multiplexer. It is possible for a vector source operand to have values bypassed from every pipeline stage.

The execute unit also contains the arithmetic pipelines. There are 16 pipelines that run in parallel, one for each vector lane. If a scalar operand is selected, it is duplicated to all of the lanes.

_Note that sequences of scalar instructions would by default use more power in this arrangement than if there were a dedicated scalar pipeline.  However, we could track which lanes are active by using the mask register that is passed down the pipeline, and this could be used as a clock enable for the used lanes._

There are two paths through the execute stage. Simple instructions (integer addition, logical operations) run through a single stage ALU. Memory access instructions also run through this path, using the ALU to compute the memory address. More complex floating point instructions and integer multiply run through a 4 stage pipeline. At the end of these pipelines, a mux selects a result from one of the pipelines to send to the next stage. 

![Pipeline Diagram](v1-ex-stage.png)

This presents a structural hazard. Imagine the following scenario:

<table>
<tr><th>Strand 0<th>Strand 1<th>Latency (Cycles)
<tr><td>f0 = f1 + f2<td><td>4
<tr><td><td>s2 = s3 + s4<td>1
<tr><td><td>s5 = s6 + s7<td>1
<tr><td><td>s8 = s9 + s10<td>1 
<tr><td><td>s11 = s12 + s13<td>1
</table>

The result for the last instruction will arrive at the multiplexer at the same time the first instruction arrives. In order to avoid this problem, the strand scheduler maintains a shift register that has a single bit for each stage in the execute pipeline. A bit is set each time an instruction is queued. When a conflict is detected, the strand scheduler will avoid issuing that instruction. Instead, the strand scheduler will either issue a NOP or it will issue another long latency instruction from another thread that will not conflict.

The execute stage also detects mispredicted conditional branches and sets rollback signals appropriately.

Note that there are two other potential hazards, which are also resolved by the schedule as described above:
 
- A RAW hazard exists (in the same strand) if the result register is used within 4 cycles of the instruction.  This is handled around by suspending the strand for three cycles after a long latency instruction is issued (note that it doesn't explicitly detect the dependency, but always suspends)
<pre>
	mul_f s0, s1, s2
	mul_f s2, s0, s3
</pre>
- A WAW hazard exists (in the same strand) if a long and short latency instruction access the same destination.  The delay mechanism above effectively handles this.  For example, the following code sequence would normally write the result of the add instruction before the result of the multiplication.

<pre>
mul_i s0, s1, s2
add_i s0, s1, s2
</pre>

### Memory Access

The memory access stage issues the read or write command to the data cache. It will issue the write value, aligning byte and short reads as necessary. The data cache memory has one cycle of latency and runs in parallel with the memory access stage. The data cache has a 512 bit wide interface (the same size as a cache line), so a block vector load or store can complete in a single cycle.

Strided and scatter/gather memory transactions present a bit more of a challenge. As stated earlier, the pipeline does not stall. However, since either of these transaction types will likely touch multiple cache lines, they will take an unknown number of cycles to execute. The mask and pointer values are not available until the execute stage, so we cannot know how many cycles it will take at that point, where there will be other instructions backed up behind it.

The solution that was chosen was to have the strand select stage detect one of these vector transfer types and issue 16 instructions for each one with a separate lane select signal that is pushed down the pipeline.  If a rollback occurs, the lane select signal is latched and the transfer will resume from there.

The implication of this is that these operations will always take exactly 16 cycles, even if some of the lanes are masked out or if multiple values reside on the same cache line. So, a potential optimization is missed. It is expected that this will be relatively rare, and that performance critical inner loops will use block transfers, but empirical data will be necessary to determine if this is a valid assumption.

The memory access stage will detect memory mapped device IO, which are normal scalar load/stores to the address range 0xffff0000-0xffffffff.  These will be transferred on a separate IO bus.  The IO interface does not support split transactions or rollbacks, so operations must currently complete in a single cycle.

### Writeback

Generates control signals to write values back to the register file. It also handles aligning load results from the data cache, which will arrive at this stage.  If the destination is a scalar register, the lowest lane of the result is used as the writeback value.

The writeback stage detects data cache misses and store buffer full conditions.

## Caches

### System Memory Interface

The intended use case for this system is as a co-processor.  It is expected that a host processor will dispatch tasks to this processor, and that this will act as another bus master, sharing memory with the host processor.  A kernel mode driver on the host will control all access to the hardware.

Since the cores will all be working on the same task at a time, and there is a single address space controlled by a protected mode driver on the host system, we can simplify the system and reduce area by putting address translation in a bridge between the L2 cache and main memory and avoid having TLBs in the L1/L2 caches. 

This will introduce a problem with cache homonyms if the same physical page frame is mapped into multiple virtual addresses, but it is expected that a single host side driver will control virtual address space allocation and mapping and will explicitly prevent this from happening by tracking and reusing existing mappings.

![Pipeline Diagram](v1-memory-architecture.png)

The design does not support memory protection, but could by adding additional permission bits to each cache line.

### L1 instruction/data caches

There are separate L1 instruction and data caches, which are similar in structure.

  * 4-way set associative
  * virtually indexed/virtually tagged
  * Lockup free (non-blocking)
  * Write-through (data)

The L1 caches have one cycle of latency. The cache is non-blocking and supports hit-under-miss behavior.   Each cycle, an address is presented to four ways of tag RAM, and four banks of cache memory in parallel.  On the next cycle, the tags are compared to the latched address and a multiplexer selects the appropriate way if there is a cache hit. The L1 cache has a 64 byte wide interface and always returns the entire cache line to the pipeline. The writeback stage will align the data as necessary for a word load, or will copy the entire cache line into the destination vector register for a block load. 

A pseudo-LRU is used for cache line replacement.  In the first cycle, the index is issued to SRAM that stores the pseudo-LRU bits (three bits per line).  The result arrives in the second cycle, where the new LRU is computed and written back.

The data cache is write through/no-write-allocate, although the term "write through" a bit misleading as writes don't actually flow through the cache. Instead, writes go into the store buffer where they are eventually committed to the L2 cache. When the L2 cache acknowledges the cache write, it will push an updated line back to the L1 data cache, performing necessary masking and mixing. Logic in the store buffer will bypass pending writes when reads are performed to the same address. It may seem a bit circuitous to have the writes go all the way through the L2 cache instead of being committed directly to the L1 cache, but there are a few reasons for this design decision:
  1. This saves having to do masking and have an extra write port for L1 cache data memory.  By consolidating this functionality in the (shared) L2 cache, we save space for each core that is instantiated.
  2. It neatly works around the following race condition:
    <ul>
     <li>Processor issues a write that doesn't hit the cache.  Since this is no-allocate, a cache line is not loaded and the request goes directly to the L2 cache (via the store buffer)
     <li>While waiting for the store response, another strand on the same core issues a load for the same line. This sends a request to the L2 cache to load the data.
     <li>Since loads and stores are not strictly ordered (there are separate load miss and store queues), the load may be handled immediately and will return the current value of the L2 cache data.
     <li>Store writes to L2 cache.  It now has newer data than the L1 cache, which does not reflect the store.
    </ul>
    By having the L2 cache always update the L1 cache, we guarantee they will be in sync in a simple way.  The same mechanism is used for cache coherence.

Like the L1 and L2 cache interfaces, the store buffer is 64 bytes wide.  The memory access unit will properly align smaller writes and set a 64 bit write mask (which has a single bit for each 8 bit lane). 

If there is a data cache read miss or a write occurs to a full store buffer, the writeback stage will issue a rollback signal for the current strand and the strand select stage will mark the thread as un-runnable.  

When a load miss occurs, a parallel lookup occurs on all valid entries in the load miss queue (keying on tag/line).  If there is a match, the appropriate bit in the strand mask are set to indicate multiple strands are waiting on the entry.  If there is not a hit, a new load miss queue entry is allocated.

When a load miss is filled (specifically, when an acknowledgement is received from the L2 cache), the load miss queue will check with strands are waiting on that request and will issue a signal to the strand finite state machine to resume the strand(s).

### Memory consistency model

The processor uses a relaxed consistency model. Because the pipelines issue and retire instructions in-order, R->R, and W->W ordering is consistent.  However, W->R ordering is relaxed between strands because execution of a strand can proceed while a write is pending in the store buffer. This is technically known as "processor consistency" (PC). The stbar instruction can be used to provide explicit ordering.  If there is an unacknowledged write in the store buffer, the stbar instruction will suspend the current strand until the L2 cache acknowledges the write, which guarantees all other L1 caches reflect the store.

Any pending writes in the store buffer will be visible to the thread that issued them via bypass logic from the store buffer.  However, other strands running on the same core will not see the value until the L2 cache acknowledges it.  

### L2 Cache

  * 4-way set associative
  * virtually indexed/virtually tagged
  * Lockup free (non-blocking)
  * Write-back

#### Basic Operation

The cores communicate with the L2 cache using a split transaction protocol. Each message placed on the bus is referred to as a packet. When there is a packet to send from the core to the L2 cache (for example, a L1 data cache miss), the core asserts the 'valid' signal and puts its signals on the L2 request interface (l2req). The L2 cache interface will assert l2ready when it is capable of accepting a packet.  Both of these signals are registered and don't depend combinatorially on the other.  When both signals are asserted, the peers will consider the packet transferred. This design minimizes delay because there is no combinatorial loop between cores and L2 and allows a transfer every cycle.

Each packet contains an entire 64 byte cache line for loads and stores. The 64 bit store mask is also contained in store packets.

Multiple transactions may be pending and transactions may be completed out of order. When the L2 cache has finished processing a request, it will put a packet on the L2 response interface (l2rsp) and assert the 'valid' signal. All units that communicate with the L2 cache monitor the L2 response interface. Identifier fields in the packet indicate which request the response is associated with.

Here is an example of L2 handshaking (for simplicity, the control signals are grouped
together).

![Waveform](v1-l2req-waveform.png)

* In cycle 2, a request packet a presented on the bus and l2req&#95;valid is asserted, but l2req&#95;ready is not, so the transfer has not occurred.
* The requestor continues to transmit the packet until the ready signal goes high in cycle 4.  On the next clock edge, the packet is transferred (each station will assume the packet has been sent when (l2req&#95;ready &amp;&amp; l2req&#95;valid) is true).  
* In cycle 5, having nothing more to send, the requestor deasserts the valid line.  
* In cycle 6, the requestor reasserts the valid line to send request b.  In this case, ready is already high, so the packet is transferred on the next clock edge
* In cycle 7, it sends packet c, immediately after the previous cycle. 

You can then see the responses on the l2rsp interface, which are qualified with l2rsp&#95;valid. Each takes a single cycle. Note that the responses can come in any order, as can be seen with transactions c and b.

Each core contains an arbiter chooses between three sources that may want to issue a request to a cache:

  - Instruction cache load miss queue
  - Data cache load miss queue
  - Store buffer

The L2 cache uses a directory based coherence protocol.  Since the L1 data cache is write-through, it never has dirty lines.  All that is necessary is to update all copies of a line in L1 caches when a write is made by a core.

The L2 directory is essentially a copy of the tags from all of the L1 data caches. The instruction cache does not participate in coherency and will need to be manually synchronized using invalidate instructions if code is updated.

The L2 cache is non-inclusive/non-exclusive (NINE).  This means lines in the L1 cache may or may not have corresponding lines in the L2 cache (and vice versa).  When a write request is made to L2, the directory is checked.  If there are L1 caches in any cores that also contain the line that is being written to, it will issue a command to update them.

Currently, the L2 cache uses the AMBA AXI protocol to talk to main memory, but this is entirely encapsulated in one Verilog module and could be easily replaced.

The L2 cache is pipelined and has six stages:

<center>![L2 cache pipeline](v1-l2-cache-pipeline.png)</center>

<ul>
<li><b>Arbitrate</b><br>
Selects which packet to send to the next L2 stage: either a request from the l2req interface or a restarted command from the system memory interface.  If the system request queue is full, this will not accept new
requests from the l2req interface (but still may process restarted requests).
<li><b>Tag</b><br>
All of the cache metadata is stored in SRAMs in this stage.  Each has one cycle of latency, so this stage issues requests to them and the next stage will interpret the responses.  The following information is stored here:
<ul>
 <li>LRU information for each of the L2 cache sets.
 <li>Valid bits and tag information for each of the L2 cache lines.
 <li>Dirty bits for each of the L2 cache lines.
 <li>Directories for each of the L1 data caches (which mirror tag information in the latter).
</ul>
<li><b>Directory</b><br>
Currently a bit mis-named. This interprets responses from the tag stage and sets signals that update those:
 <ul>
  <li>If this is a cache hit, update directory to reflect line that will be pushed to L1 cache.
  <li>Update dirty bits as necessary (clear if this is a fill or flush, set if this is a store)
  <li>If this is a restarted request, update L2 valid and tag bits
  <li>Update LRU
 </ul>
<li><b>Read</b><ul>
<li>Handle synchronized loads/stores
<li>Cache hit: read data from L2 cache line
<li>Restarted request, replacing dirty line: read line to write back
</ul>
<li><b>Write</b><br>Write to cache data memory<ul>
<li>If this is a store, combine the requested write data with the previous data in the line.  Otherwise just pass data through.
<li>For restarted requests, write the new data back to cache data memory 
</ul>
<li><b>Response</b><ul>
<li>Cache Read Hit: send an acknowledgement.
<li>Cache Write Hit: send an acknowledgement and the new contents of the line.  If there are lines in other cores that match, need to send write updates for those.  
<li>Cache miss: don't send anything.
</ul>
</ul>

Cache misses and writebacks are enqueued after the read stage in corresponding queues. The load miss queue contains the complete l2req packet. Completed loads will be reissued to arbitrate stage with the fetched data.  Completed stores do not need to be reissued (since stores are either flushes or evicted writeback data that are enqueued after the load request has been restarted and run through the pipeline a second time).

#### Duplicate Requests

One scenario that needs to be handled is having two requests queued for the same missed L2 cache line.  In the best case, this would be inefficient, since the same data would be fetched twice from system memory.  However, this will also cause consistency issues. Imagine the following scenario:

1. Processor issues a store.  This misses the L2 cache and is put in the system memory interface queue.
2. L1 cache issues a load for the same line.  This is also a miss and is put in the system memory interface queue.
3. The first entry is processed.  It is reissued to the pipeline.  The data fetches from system memory mixed with the written data from L1 is written to the L2 cache data.
4. The second entry is processed. It fetches the old data from system memory and overwrites the changes the processor is made.

We still need to restart request 2 in the L2 cache pipeline after request 1 has completed.  For simplicity, we reuse the system memory queue, but we add an additional bit that signals that the command should only be reissued and no memory transaction should occur.

We then need a mechanism when duplicated requests are in the pipeline.  At first blush, it seems like just having a lookup for the presence of a duplicate request in the system memory queue should be sufficient, but imagine the case that the store has just been reissued the pipeline when the load enters the system memory queue.  It would not find the duplicated request.

The solution is to have a unit that tracks requests as they pass out of the memory read stage.  Each time it sees a cache miss, it will mark the address in internal memory.  Each time it sees a restarted command, it will clear that entry. For each cycle, it will also perform a lookup and set a bit to indicate if a cache miss is currently in its marked address list.  This bit is passed into the system memory queue to indicate that the request should not perform a memory transfer.

### Synchronized load/stores

Synchronized load/stores are used to enable primitives such as spinlocks or atomic counters.

When a synchronized load memory instruction is performed, an internal register in the L2 cache latches the address of the load (one register is reserved per strand).  If another write occurs to that cache line, the internal register is invalidated.  When a synchronized store is performed, the value is checked.  If it does not match or is not valid, the store will fail and zero will be stored in the source register.  If it does match, the store proceeds and a one is stored in the source register.

In order to guarantee proper operation, a synchronized load must atomically set the internal register in the L2 _and_ return the current data in that line. Synchronized loads always act like L1 cache misses. If they did not, the following scenario could occur:
  1. Strand A performs a store and issues a l2req packet to the cache.  This is queued but not processed yet.
  2. Strand B performs a synchronized load and sends a l2req packet to the cache.  Since this is a cache hit, the cached contents of that location (which do not reflect the update made by strand A) are returned to the program.
  3. Strand B performs a synchronized store. It would be successful since B would complete second, but would have used a stale value.

Synchronized loads perform a round trip, blocking the strand until a response has been received from the L2 cache.  To reuse logic, the cache load miss hardware is used to perform this operation.  However, there are a few complications.  There are certain side effects of a cache miss that we don't want to occur in the case where there is a cache hit.  For example, a cache miss will allocate a new way to put data into.  If we did this in the synchronized load case, we would end up with the same data into multiple ways.  There is logic in the L2 load miss hardware that explicitly disables these side effects for the cache-hit case.  Because the RTL code is distributed across multiple modules, it is not always clear in context why it is there, so this is a potential source of subtle bugs.

### Cache coherence

Because this system uses a write-through cache, there is no notion of 'dirty' or 'exclusive' cache line states as there would be in a system with a write-back cache.  As such, we don't need a complex coherence protocol to obtain exclusive access to a line.  However, we do still need a way of updating L1 data cache lines when a write occurs.  A directory based protocol is used to do this. 

Whenever a cache line is loaded into an L1 cache, the L2 cache will record this by updating the directory.  The directory is basically just a copy of all of the tags from the L1 data caches (the instruction caches do not participate in coherency and must be manually invalidated).  When a write occurs, the L2 cache will perform a directory lookup to determine which L1 cache lines need to be updated.

Most signals in the L2 response interface are broadcast to all cores. However, two of the signals have a dedicated signal for each core: the 'update' and 'way' signals.  Whenever a core sees the 'update' signal set, it will update the appropriate line within its data cache with data from the cache.

The following simulation trace illustrates this in action:

![Coherence Waveform](v1-coherence.png)

At marker 1, a store is sent from core 1 to the L2 cache. At marker 2, the response comes back from the L2 cache.  In this case, the l2rsp_update signal (which has a bit for each core) sets bit 0 to indicate that core0 needs to update its L2 cache.  l2rsp_way (which contains two bits for each core) is set to zero because that is the way where the data happens to be stored in this case.  Core 1 does not contain this data in its L1 cache (which is possible because this architecture is 'no write allocate'), so the corresponding bit 1 in l2rsp_update is not set.

The stbar instruction will block execution of the current strand until all L1 caches have been updated with the newly written data.

#### Example scenarios:

##### Cache Hit:
1. l2req packet enters arbitrate stage and is selected
2. Tag stage: selects 4 tags and valid bits for the set
3. Directory stage: checks that this is a cache miss and which way it hit.  Selects directory entry for this line to determine which L1 caches contain the line.
4. Read stage: read the data for this line.
5. Write stage: If this is a write, update the cache data, masking and combining with old line data if necessary
6. Response stage: send a l2rsp packet.  May also send updates to other L1 caches if this is a write.

##### Cache Miss:
1. l2req packet enters arbitrate stage and is selected
2. Tag stage: selects 4 tags and valid bits for the set.  Also determines LRU way, which is passed down the pipeline.
3. Directory stage: Finds that this is a miss.
4. Read stage: no effect.
5. System memory interface: enqueues request, then satisfies load from system memory
6. l2req packet is reissued to arbitrate stage.
7. restarted request enters arbitrate stage and is selected
8. Tag stage: update tag ram to reflect new contents of line.
9. Directory stage: Update directory to reflect this line is now in L1 cache.  
10. Read stage: no effect
11. If the old line was dirty, queue a request in writeback queue.
12. Write stage: Update cache data with new information
13. Response stage: send a l2rsp packet.  May also send updates to other L1 caches if this is a write.

### Interface 

#### L2 Request Interface (l2req)

This is the interface for request from a core to the L2 cache. All items are outputs from L1 cache except for ready.

<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Valid<td>1<td>There is a valid packet on this interface
  <tr><td>Core<td>4<td>Core that is making this request
  <tr><td>Ready<td>1<td>Cache is ready to accept a request
  <tr><td>Unit<td>2<td>Unit ID of the requestor (ex. store buffer, data cache, etc.) (0-2)
  <tr><td>Strand<td>2<td>Strand ID of the requestor (0-3)
  <tr><td>Operation<td>3<td>Operation code:
    <ul>
      <li>000 - Load
      <li>001 - Store
      <li>010 - Flush
      <li>011 - Invalidate Data Cache
      <li>100 - Load synchronized
      <li>101 - Store synchronized
      <li>110 - Invalidate Instruction Cache
    </ul>
  <tr><td>Way<td>2<td>Way that data should be stored in (valid only for load)
  <tr><td>Address<td>26<td>Address of data to access (tag + set)
  <tr><td>Data<td>512<td>Data to be stored
  <tr><td>Mask<td>64<td>Mask of which data bits should be stored
</table>

#### L2 Response Interface (l2rsp)

This is the interface for responses/requests from the L2 cache to a core.

<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Valid<td>1<td>There is valid data on this interface
  <tr><td>Core<td>4<td>Core to which this response is directed
  <tr><td>Status<td>1<td>1 if successful.  Currently will return 0 for synchronized stores if the data has been updated.
  <tr><td>Unit<td>2<td>Unit ID of the original requestor (0-2)
  <tr><td>Strand<td>2<td>Strand ID of the original requestor (0-3)
  <tr><td>Operation<td>2<td>Operation code:
    <ul>
      <li>00 - Load Ack
      <li>01 - Store Ack
      <li>10 - Invalidate Data Cache Ack
      <li>11 - Invalidate Instruction Cache Ack
    </ul>
  <tr><td>Update<td>num cores<td>
   There is one update line for each core.
   <ul>
     <li>For stores, true if the L1 cache line should be updated
     <li>For dinvalidates, true if the L1 tag should be updated
   </ul>
  <tr><td>Way<td>2 * num cores<td>Way that data should be stored in.  There is a separate way for each core, used for updating caches in the store ack message.
  <tr><td>Address<td>26<td>Address of data to access (tag + set)
  <tr><td>Data<td>512<td>Return data 
</table>