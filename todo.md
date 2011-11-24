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
- Implement count leading zeroes
  * Need to restructure the single_cycle_alu so it's easy to instantiate modules for each lane.  Everything is kind of mixed together now.
- Saturation arithmetic?
  * SHARC uses a global bit to enable/disable this.  Could be done using control register.  Should this only clamp to 32 bits or smaller types?
- Interrupts/Traps
  * Use rollback mechanism.  Allocate control registers to store a trap handler address and store the fault location and type.
- Implement multiple strands
- Update branch syntax, which is inconsistent with other instructions.  Something 'if s1 goto label1' or 'if !s1 goto label1'.  Need syntax for ball

### Caches
 * If a multi-cycle load/store instruction is rolled back (strided or scatter gather), it doesn't resume from the appropriate byte lane.  Need to stash these values.
 * Currently memory access stage directly sets the PC to resume into the instruction fetch stage.  This won't work with collided rollbacks.  These should be arbitrated through rollback control unit.
 * The cache miss FIFO doesn't check for duplicate entries, which can result in the same line being fetched to different ways.
 * Memory access stage should not assert a read or write to data cache if a rollback is in progress.
 * Logic should not be checking state_nxt.  Break into separate combinational blocks that are used both by the state machine and other random logic.
 * Need to implement flush/invalidate/preload.  Perhaps add a command field to the request FIFO.
 * Find a way to fix tests that check memory, perhaps by putting explicit flushes in code.
 * Add assertion if a cache request is queued when the FIFO is full

