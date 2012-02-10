# todo

## Implement multiple strands

[[New Cache Design]]

### IFU

- When there is an icache miss, need to track that a thread is blocked and not issue address to icache.  When icache signals load complete, make the thread runnable again.  This will require some thought.

### SSU

- Strand select needs a shift register to track structural hazard between single and multi-cycle instructions at end of execute stage and stall specific threads that would conflict (requires decoding latency of the four incoming instructions).

### MAU

- If a strand that is waiting for a memory request is rolled back, may need to remove entries from request buffer (can this happen?)

### Simulation test harness

- Modify all arithmetic tests to run all four threads in the same code
- Add new class of memory tests that have interactions between threads (for example, producer/consumer)

### Caches
 * Need to implement flush/invalidate/preload.  Perhaps add a command field to the request FIFO.
 * Add assertion if a cache request is queued when the FIFO is full
 * If there is a cache read miss, the instruction will continue down the pipeline and end up storing a zero in the destination register.  Not sure if this is a problem or not.
 * Uncached stores/loads.  Need a bypass path.
 * Implement L2 cache with writeback logic (need to resolve L2/main memory interconnect first)

### Other
- Move control registers out of memory access stage.  Instead, have a set of signals come out of memory access stage to read/write registers (like they are an external memory device)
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
  * SHARC uses a global bit to enable/disable this.  Could be done using control register.  
- Interrupts/Traps
  * Use rollback mechanism.  Allocate control registers to store a trap handler address and store the fault location and type.
- FP absolute value
- FP floor/frac
- Strided and scatter stores end up being rolled back for each lane because of the store buffer.  
