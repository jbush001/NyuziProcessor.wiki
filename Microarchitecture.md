# 
<center>![Pipeline Diagram](pipeline-diagram.png)</center>

The processor uses a six-stage, in-order, single issue pipeline. The pipeline does not stall.  Instead, if an instruction is unable to execute in a cycle, it is rolled back. When this occurs, any subsequent instructions from that thread will invalidated in the pipeline and the program counter will be reset to that of the offending instruction.  When the instruction can run without stalling, it will be re-issued.

## Pipeline Stages

### __Instruction Fetch__
Maintains program counters for four hardware threads (strands) and issues addresses to the instruction cache.  Each strand has a small FIFO of instructions, which the instruction fetch stage attempts to keep full. Each cycle, the instruction fetch stage issue a program counter from one thread to the instruction cache. 

Each strand logically looks like a separate processor to software.  Code can find out which strand it is running on by reading from control register 0.

### __Strand Select__
Each cycle, the strand select stage selects a strand to issue an instruction from.  In most cases, it will select a different strand each cycle.  The strand ID is propagated down the pipeline with the instruction.  

The main point of having multiple strands is to keep the pipeline utilized in a situation where an instruction cannot be issued for a strand, which can occur because of:

 - Data cache misses.
 - Instruction cache misses.
 - RAW hazards for floating point instructions.  Floating point instructions have four cycles of latency.  If the result is referenced immediately after, it will not be available.  The strand scheduler will mark these instruction unable to run for that number of cycles and will fetch other strands.
 - RAW hazards for load instructions.  Load instructions have two cycles of latency because the result will not be available until after the memory access stage.

Note that the system doesn't explictly detect RAW hazards by looking at operands, but rather always inserts an appropriate number of clocks of delay after an instruction that could have a RAW hazard.  This simplifies the strand select stage, but could potentially be a future optimization. 

### __Instruction Decode__

Decodes the destination register type and index, which is propagated down the pipeline and used for bypassing.  It also decodes the register addresses.  The register file contains a set of vector registers (with two read ports and one write port) and a set of scalar registers (also with two read ports and and one write port). The decode stage then issues these 4 register addresses to the register file.  The register file has one cycle of latency, and runs in parallel with the instruction decode stage.

The register file contains a full set of registers for each strand.  The strand ID (0-3) is concatenated with the register index to form the actual register address.

### __Execute__

Performs bypassing of results and selects the appropriate store value, mask, and operand values from the register file results.  It also houses the arithmetic pipelines.  There are 16 pipelines that run in parallel, one for each vector lane.  If a scalar operand is selected, it is duplicated to all of the lanes.

There are two paths through the execute stage.  Single cycle instructions (integer addition, logical operations) run through a single cycle ALU.  More complex floating point instructions and integer multiply run through a 4 stage pipeline.  At the end of these pipelines, a mux selects a result from one of the pipelines to send to the next stage.  

![Pipeline Diagram](ex-stage.png)

This presents a structural hazard.  Imagine the following scenario:

    f0 = f1 + f2    ; 4 cycles of latency
    s2 = s3 + s4    ; 1 cycle of latency
    s5 = s6 + s7    ; 1 cycle of latency
    s8 = s9 + s10   ; 1 cycle of latency
    s11 = s12 + s13 ; 1 cycle of latency

The result for the last instruction will arrive at the same time the first instruction arrives.  In order to avoid this problem, the strand scheduler will maintain a shift register that has a single bit when a result needs to be committed to the pipeline.  When it sees that a value will conflict, it will avoid issuing that instruction.  In the case above, the strand scheduler will either issue a NOP instruction when the last instruction is available, or it will issue another long latency instruction from another threads that will not conflict.

The execute instruction will also issue the address to the data cache, which will perform a tag memory check in parallel.  Tag memory has one cycle of latency.

### __Memory Access__

Memory access issues the actual cache read or write instruction.  It will issue the write value, aligning byte and short reads as necessary.  The data cache memory has one cycle of latency, which will run in parallel with this stage.  The data cache has a 512 bit wide interface (the same size as a cache line), so a block vector load or store can complete in a single cycle, which is very efficient.

Strided and scatter/gather memory transactions present a bit more of a challenge.  As stated earlier, the pipeline does not stall.  However, since either of these transaction types will likely touch multiple cache lines, they will take an unknown number of cycles to execute.  The mask and pointer values are not available until the execute stage, so we cannot know how many cycles it will take at that point, where there will be other instructions backed up behind it.

 The solution that was chosen was to have the strand select stage detect one of these vector transfer types and issue 16 instructions for each one with a separate lane select signal that is pushed down the pipeline.  If a rollback occurs, the lane select signal is latched and the transfer will resume from there.

The implication of this is that these operations will always take exactly 16 cycles, even if some of the lanes are masked out or if multiple values reside on the same cache line. So, a potential optimization is missed.  It is expected that this will be relatively rare, and that performance critical inner loops will use block transfers, but empirical data will be necessary to determine if this is a valid assumption.

### __Writeback__

Generates control signals to write values back to the register file.  It also handles aligning results from the data cache, which will arrive in this cycle.

## Cache 

Since the cores will all be working on the same task at a time, and there is a single address space controlled by a protected mode driver on the host system, we can simplify the system and reduce area by putting address translation in a bridge between the L2 cache and main memory and avoid having TLBs in the L1/L2 caches.  This will introduce a problem with cache homonyms if the same physical page frame is mapped into multiple virtual addresses, but it is expected that a single host side driver will control virtual address space allocation and mapping and will explicitly prevent this from happening by reusing existing mappings.

![Pipeline Diagram](memory-architecture.png)

### L1 instruction cache

  * 4-way set associative
  * virtually indexed/virtually tagged

The L1 cache has one cycle of latency.  Each cycle, an address is presented to four ways of tag RAM, and four banks of cache memory in parallel.  One cycle later, the tags are compared to the latched address and the appropriate fetched data element is returned, if there is a cache hit.  The cache is non-blocking.

### L1 data cache

  * 4-way set associative
  * write through/no-write-allocate
  * virtually indexed/virtually tagged
  
The cache is pipelined and has two cycles of latency overall. In the first cycle, the line index is issued to tag ram (which in this case includes both a valid bit for each line and the upper bits of the address).  Since there are four ways, there are also four separate tag RAM blocks, which the address is issued to in parallel.  Tag ram has one cycle of latency.  The address is issued by the execute stage, but is not registered, so the results from tag ram will arrive at the beginning of the memory access cycle. 

In the second stage, the results from tag RAM are checked to see if any of the ways have the data. A hit/miss signal will be delivered to the memory access stage.

In the first cycle, the index is issued to SRAM that stores the pseudo-LRU bits (three bits per line).  The result arrives in the second cycle, where the new LRU is computed and written back.

If there is a cache read miss, the memory access stage will issue a rollback signal for the current strand and the strand select stage will mark the thread as un-runnable.  If there is a cache hit, the address will be issued to the cache data RAM.  The cache data RAM has one cycle of latency, so, for a memory read, the address will be issued and the data will be returned in the writeback cycle.

For a memory write, the write data and address will be issued to a store buffer in the memory access cycle. If the store buffer is full, the strand will be rolled back.

The cache interface is 512 bits wide (the same size as a cache line).  There are 64 write enable lines, one for each byte.

### L2 Cache

The L1 caches communicate with the L2 cache with a transaction based protocol.  Each message placed on the bus is referred to as a packet.  When there is a message to send from the L1 cache, it asserts the 'valid' signal and puts its signals on the PCI interface (processor-cache-interface).  It will continue to assert this line until the 'ack' signal goes high from the L2 cache interconnect.

At this point, it will update its state machine to signify that it is waiting for response and continue.  Multiple transactions may be pending.  When the cache has finished processing the request, it will put a packet on the CPI interface and asserts the valid signals.  All units that communicate with the cache listen on the CPI bus, and the appropriate unit will handle the signal.  The ID field is used to indicate which unit should be serviced.

#### Processor->Cache Interface (PCI)

(all items are outputs from processor except for ack)

<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Valid<td>1<td>There is valid data on this interface
  <tr><td>Ack<td>1<td>Acknowledgement from cache
  <tr><td>ID<td>4<td>ID of the requestor (0-11)
  <tr><td>Operation<td>2<td>Operation code:
    <ul>
      <li>00 - Load
      <li>01 - Store
      <li>10 - Flush
      <li>11 - Invalidate
    </ul>
  <tr><td>Way<td>2<td>Way that data should be stored in (valid only for load)
  <tr><td>Address<td>26<td>Address of data to access (line + tag)
  <tr><td>Data<td>512<td>Data to be stored
  <tr><td>Mask<td>64<td>Mask of which data bits are valid
</table>
* _barrier operations presumably don't need to interface with the L2 cache, since they can check the store buffer._

The recipient ID refers to:
  - A slot in the load miss queue for the instruction or data caches
  - A store buffer entry.

0-3 are for instruction cache load entries
4-7 are for data cache load entries
8-11 are for store buffer entries

#### Cache->Processor Interface (CPI)

<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Valid<td>1<td>There is valid data on this interface
  <tr><td>ID<td>4<td>ID of recipient (0-11).  Will be copied from ID of request.
  <tr><td>Operation<td>2<td>Operation code:
    <ul>
      <li>00 - Load Ack
      <li>01 - Store Ack
      <li>10 - Write Invalidate
    </ul>
  <tr><td>Allocate<td>1<td>True if a store ack should update the L1 cache line (store RAW)
  <tr><td>Way<td>2<td>Way that data shoudl be stored in
  <tr><td>Data<td>512<td>Return data or invalidate address (low 5 bits) 
</table>



