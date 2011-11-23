# todo
- Make rtl test able to target C emulator
- Handle nan and inf for multiplies
- Handle (exponent) overflow and underflow for floating point multiplies and adds
- pipelined fp reciprocal/division
   http://ee.istanbul.edu.tr/eng/jeee/main/pages/issues/is21/21011.pdf
- Finish implementing store conditional (change in writeback stage to write 1)
- Implement count leading zeroes
- Saturation arithmetic?
- Interrupts/Traps
- Implement multiple strands

### Caches
 * If a multi-cycle load/store instruction is rolled back (strided or scatter gather), it doesn't resume from the appropriate byte lane.  Need to stash these values.
 * Currently memory access stage directly sets the PC to resume into the instruction fetch stage.  This won't work with collided rollbacks.  These should be arbitrated through rollback control unit.
 * The cache miss FIFO doesn't check for duplicate entries, which can result in the same line being fetched to different ways.
 * Memory access stage should not assert a read or write to data cache if a rollback is in progress.
 * Logic should not be checking state_nxt.  Break into separate combinational blocks that are used both by the state machine and other random logic.
 * Need to implement flush/invalidate/preload.  Perhaps add a command field to the request FIFO.
 * Find a way to fix tests that check memory, perhaps by putting explicit flushes in code.
 * Add assertion if a cache request is queued when the FIFO is full




 