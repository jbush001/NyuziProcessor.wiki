# todo

## Implement multiple strands

[[New Cache Design]]

### IFU

- When there is an icache miss, need to track that a thread is blocked and not issue address to icache.  When icache signals load complete, make the thread runnable again.  This will require some thought.

### SSU

- Strand select needs a shift register to track structural hazard between single and multi-cycle instructions at end of execute stage and stall specific threads that would conflict (requires decoding latency of the four incoming instructions).

### MAU

- If a strand that is waiting for a memory request is rolled back, may need to remove entries from request buffer.

### Simulation test harness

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
 * Implement L2 cache with writeback logic (need to resolve L2/main memory interconnect first)
 * Make L1 data cache be single cycle, with parallel tag and data lookup.  Put it after the memory access stage.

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
