# todo

### Implement multiple strands
**IFU**

- When there is an icache miss, need to track that a thread is blocked and not issue address to icache.  When icache signals load complete, make the thread runnable again.  This will require some thought.
- Handle collided icache loads.  This will probably obviate the naeed for the hack that is currently in to detect when a load finishes the same cycle the same line is requested.

**SSU**

- Strand select needs a shift register to track structural hazard between single and multi-cycle instructions at end of execute stage and stall specific threads that would conflict (requires decoding latency of the four incoming instructions).

**MAU/DCache**

- Need extra store buffer entries
  * Need to keep track if whether a strand is blocked on the store buffer vs. just has a write queued.
- Need four entries for load misses.
- If a load miss occurs while an entry is in the store buffer, then the line will be stale once the store buffer entry is flushed.  Need a mechanism for resolving this.  One idea would be to have the L2 cache update the L1 cache line when a write occurs instead of doing it directly in the L1 cache.  This would use the same mechanism as a normal cache line fill.  The directory would determine if it needed to update the line or not.
- When dcache signals a load is complete, it needs to also flag a strand ID so we only wake up the appropriate thread.
- Need a way to handle collided cache line misses. Since the L2 will eventually trigger load completion based on a strand ID, perhaps a set of ancillary bits in each entry that tag other threads that are waiting for a specific line.
- If a thread that is waiting for a memory request is rolled back, may need to remove entries from request buffer.
- Create a new L2 arbiter that handles requests from new sources (12)
  * Store Buffers (4)
  * Load request buffers (4)
  * Instruction cache request buffer (4) 
- ~~There is a race condition in the data cache where, if a request is made in the cycle that L2 acks a load to the same address, the data will be reloaded into a different way.  This will be exposed with multiple strands. Create a test to reproduce the issue and resolve (this is already fixed in the instruction cache with an extra register.  Could probably just copy/paste rtl).~~ _Actually, this will be handled by the collided load logic.  We just need to be careful about the timing of removing a strand from the load miss queue_



**Simulation test harness**

- Create some glue code in the test harness that branches to a separate entry point for each strand: strand0, strand1, strand2, strand3.
- Modify all arithmetic tests to run all four threads in the same code
- Forwarding tests don't cover all cases with multiple threads enabled. Need a way to get other threads out of the way to simulate differing number of cycles of latency.
- Existing memory tests need to park other threads
- Add new class of memory tests that have interactions between threads (for example, producer/consumer)

### Caches
 * Currently memory access stage directly resumes/suspends the thread in the strand select stage in the event of a cache miss.  This could cause problems if the writeback stage does a rollback in the same cycle (because of a PC load). These signals should be arbitrated through rollback control unit.
 * Memory access stage should not assert a read or write to data cache if a rollback is in progress.
 * Need to implement flush/invalidate/preload.  Perhaps add a command field to the request FIFO.
 * Add assertion if a cache request is queued when the FIFO is full
 * If there is a cache read miss, the instruction will continue down the pipeline and end up storing a zero in the destination register.  Not sure if this is a problem or not.
 * Uncached stores/loads.  Need a bypass path.
 * Create a new L2 interface that is packet based (rather than an ACK signal and single outstanding request).
 * Implement L2 cache with writeback logic (need to resolve L2/main memory interconnect first)

### Other
- Make rtl test able to target C emulator
- Handle nan and inf for multiplies
- Handle (exponent) overflow and underflow for floating point multiplies and adds
- Pipelined fp reciprocal/division
   http://ee.istanbul.edu.tr/eng/jeee/main/pages/issues/is21/21011.pdf
- Finish implementing store conditional 
  * Change writeback stage to write success value into register
  * Modify decode stage to mark this as a writeback
  * This has a RAW conflict like a load.  Treat the same as a load in the strand select stage and stall strand.
  * Taking an interrupt should probably clear the address register
- Saturation arithmetic?
  * SHARC uses a global bit to enable/disable this.  Could be done using control register.  Should this only clamp to 32 bits or smaller types?
- Interrupts/Traps
  * Use rollback mechanism.  Allocate control registers to store a trap handler address and store the fault location and type.
- FP absolute value
- FP floor/frac
- Strided and scatter stores end up being rolled back for each lane because of the store buffer.  
