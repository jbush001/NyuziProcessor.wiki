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
- Saturation arithmetic?
  * SHARC uses a global bit to enable/disable this.  Could be done using control register.  Should this only clamp to 32 bits or smaller types?
- Interrupts/Traps
  * Use rollback mechanism.  Allocate control registers to store a trap handler address and store the fault location and type.
- Implement multiple strands
- Strided and scatter stores end up being rolled back for each lane because of the store buffer.  

### Caches
 * Currently memory access stage directly resumes/suspends the thread in the strand select stage in the event of a cache miss.  This could cause problems if the writeback stage does a rollback in the same cycle (because of a PC load). These signals should be arbitrated through rollback control unit.
 * Memory access stage should not assert a read or write to data cache if a rollback is in progress.
 * Need to implement flush/invalidate/preload.  Perhaps add a command field to the request FIFO.
 * Add assertion if a cache request is queued when the FIFO is full
 * If there is a cache read miss, the instruction will continue down the pipeline and end up storing a zero in the destination register.  Not sure if this is a problem or not.
 * There is a race condition in the data cache where, if a request is made in the cycle that L2 acks a load to the same address, the data will be reloaded into a different way.  Create a test to reproduce the issue and resolve.
 * Uncached stores/loads.  Need a bypass path.

### Instruction Implementation Status

| Opcode | Instruction | Satus |
| ----- | -----| ------------------------------|
| 000000 | \| | done |
| 000001 | & | done |
| 000010 | &~ | done |
| 000011 | ^ | done |
| 000100 | ~ | done |
| 000101 | + (int) | done |
| 000110 | - (int) | done |
| 000111 | * (int) | done |
| 001000 | / (int) | done |
| 001001 | >> | done |
| 001010 | >> | done |
| 001011 | << | done |
| 001100 | clz() | done |
| 001101 | shuffle() | done  |
| 001110 | ctz() | done  |
| 001111 | _(copy)_ | done |
| 010000 | == | done |
| 010001 | <> | done |
| 010010 | > (signed int) | done |
| 010011 | >= (signed int) | done |
| 010100 | < (signed int) | done |
| 010101 | <= (signed int) | done |
| 010110 | > (unsigned int) | done |
| 010111 | >= (unsigned int) | done |
| 011000 | < (unsigned int) | done |
| 011001 | <= (unsigned int) | done |
| 011001 | <= (unsigned int) | done |
|  ...   |  reserved |  |
| 011111 | reserved | |
| 100000 | + (float) | done |
| 100001 | - (float) | done |
| 100010 | * (float) | done |
| 100011 | / (float) |  |
| 100110 | floor() |   |
| 100111 | frac() |  |
| 101000 | reciprocal() | partial |
| 101001 | abs() float |  |
| 101010 | sitof(i, f) | done  |
| 101100 | > (float) | done |
| 101101 | >= (float) | done |
| 101110 | < (float) | done |
| 101111 | <= (float) | done |
| 110000 | sftoi | done  |