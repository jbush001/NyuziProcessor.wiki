# todo
- Make rtl test able to target C emulator
- Handle nan and inf for multiplies
- Handle (exponent) overflow and underflow for floating point multiplies and adds
- pipelined fp reciprocal/division
   http://ee.istanbul.edu.tr/eng/jeee/main/pages/issues/is21/21011.pdf
- Finish implementing store conditional 
  * Change writeback stage to write success value into register
  * Modify decode stage to mark this as a writeback
  * This has a RAW conflict like a load.  Treat the same as a load in the strand select stage and stall strand.
  * Taking an interrupt should probably clear the address register
- Implement count leading zeroes
  * Need to restructure the single_cycle_alu so it's easy to instantiate modules for each lane.  Everything is kind of mixed together now.
- Saturation arithmetic?
  * SHARC uses a global bit to enable/disable this.  Could be done using control register.  Should this only clamp to 32 bits or smaller types?
- Interrupts/Traps
  * Use rollback mechanism.  Allocate control registers to store a trap handler address and store the fault location and type.
- Implement multiple strands
- Add a control register that will halt the processor to signal the end of a test.
- Strided and scatter stores end up being rolled back for each lane because of the store buffer.  
- Implement copy operation that just uses op2 as result.  Can be used for small immediate loads or register transfer.

### Caches
 * Currently memory access stage directly resumes/suspends the thread in the strand select stage in the event of a cache miss.  This could cause problems if the writeback stage does a rollback in the same cycle (because of a PC load). These signals should be arbitrated through rollback control unit.
 * Memory access stage should not assert a read or write to data cache if a rollback is in progress.
 * Need to implement flush/invalidate/preload.  Perhaps add a command field to the request FIFO.
 * Add assertion if a cache request is queued when the FIFO is full
 * If there is a cache read miss, the instruction will continue down the pipeline and end up storing a zero in the destination register.  Not sure if this is a problem or not.
 * There is a race condition in the data cache where, if a request is made in the cycle that L2 acks a load to the same address, the data will be reloaded into a different way.  Create a test to reproduce the issue and resolve.