# todo

### Implement multiple strands
IFU

- Currently IFU delivers instruction directly from cache.  Need a FIFO.  Since there will be two cycles of latency between the strand select's instruction request signal and an instruction arriving from the cache (one cycle in the cache and one for the flop in the FIFO), the FIFO needs at least two entries. More than this are probably not required, since the cache is non-blocking.<font color="green"><b>DONE</b></font>
- Clone the FIFO to create four instruction outputs from the IFU.<font color="green"><b>DONE</b></font>
- Modify icache interface to be able to service multiple FIFOs.  Each cycle, we issue the address for one strand, and latch the result for the previous fetch into the appropriate FIFO.<font color="green"><b>DONE</b></font>
- Need an arbiter that determines which thread to fetch (this will be used in at least two other places).  Basically, it takes 4 signals indicating something is ready to do work and should use the least recently selected one.<font color="green"><b>DONE</b></font>
- When there is an icache miss, need to track that a thread is blocked and not issue address to icache.  When icache signals load complete, make the thread runnable again.  This will require some thought.

SSU

- Create four copies of strand state logic in strand select stage (one for each strand).  Probably move instance into a separate module.<font color="green"><b>DONE</b></font>
- Modify FSM logic in strand select modules so that it has a grant/request signals that arbitrate to issue an instruction.  If it does not issue, it should not update its state.<font color="green"><b>DONE</b></font>
- Strand select needs a shift register to track structural hazard between single and multi-cycle instructions at end of execute stage and stall specific threads that would conflict (requires decoding latency of the four incoming instructions).
- Add strand scheduling, using arbiter from above and a mux in the strand select stage.<font color="green"><b>DONE</b></font>
- Thread ID should be propagated down pipeline along with instruction.<font color="green"><b>DONE</b></font>

DU

- Create an extended register ID which has two bits for the strand and 5 bits for the selected thread ID.<font color="green"><b>DONE</b></font>
  * Writeback register index needs to be include new bits<font color="green"><b>DONE</b></font>
  * Increase size of register files<font color="green"><b>DONE</b></font>
  * Dispatch extended register index to register file for selection.<font color="green"><b>DONE</b></font>

EXU

- Bypass units should use wider register ID.<font color="green"><b>DONE</b></font>
- Make cr0 return the strand ID (parameterize core ID while in here).<font color="green"><b>DONE</b></font>

MAU/DCache

- Memory access unit needs 4 store buffer entries and 4 latches for read misses.
- When dcache signals a load is complete, it needs to also flag a strand ID so we only wake up the appropriate thread.
- Need a way to handle collided page misses. Since the L2 will eventually trigger load completion based on a strand ID, perhaps a set of ancillary bits in each entry that tag other threads that are waiting for a specific line.
- If a thread that is waiting for a memory request is rolled back, may need to remove entries from request buffer.
- Create a new L2 arbiter that handles requests from new sources (12)
  * Store Buffers (4)
  * Load request buffers (4)
  * Instruction cache request buffer (4) 
- There is a race condition in the data cache where, if a request is made in the cycle that L2 acks a load to the same address, the data will be reloaded into a different way.  This will be exposed with multiple strands. Create a test to reproduce the issue and resolve (this is already fixed in the instruction cache with an extra register.  Could probably just copy/paste rtl).

Rollback Control Unit

- Need separate paths for each thread when doing rollbacks (can have multiple rollbacks in the same cycle).<font color="green"><b>DONE</b></font>

Simulation test harness

- Need to handle extra registers both when initializing simulation and reading back results<font color="green"><b>DONE</b></font>
- Need a way of specifying which strands register specs refer to in the tests<font color="green"><b>DONE</b></font>
- Create some glue code in the test harness that branches to a separate entry point for each strand: strand0, strand1, strand2, strand3.
- Modify all arithmetic tests to run all four threads in the same code
- Need forwarding tests to stop other threads somehow? <font color="green">_n/a_</font>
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
