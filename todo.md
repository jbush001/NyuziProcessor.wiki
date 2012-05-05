# todo

- Switch to using verilator for simulation (http://www.veripool.org/wiki/verilator)
- Add literal pool support to assembler
- Random instruction verification test
  * Break emulator out into a library that does emulation and a Eclipse front-end
  * Create a new executable using emulator library that prints a trace of memory transactions and register
    stores
  * Update pipeline sim to also dump a trace of memory transactions and register stores to a file
  * Create a python script that will verify the verilog simulation output matches that from the C emulator
  * The script should also be able to generate random instruction sequences and invoke the assembler
  * The tricky part is generating valid instruction sequences that don't just jump into the weeds.  There is a lot of published research in this area.
- Pipeline visualizer (on a per cycle basis, show color coded values for strand states, strands in pipeline stages, memory queues, etc).

### Caches
 * Need to implement flush/invalidate/preload.
 * Uncached stores/loads.  Need a bypass path.
 * Barrier instruction.  This just waits until all stores have been acknowledged by the L2 cache. An easy approach would be to enqueue a dummy store in the store buffer.  It won't create a memory access, but will suspend and wake the strand if there is already an entry in the store buffer.

### L2 cache
 * If the system memory queue fills up, the L2 pipeline will deadlock (since it needs to be able to reissue a request to finish a transaction). 
 * write invalidate/update not supported (for SMP)
 * When flushing a cache line, perform check in directory stage to maintain inclusion (also only an issue with multi-core).
 * Record hit/miss statistics similar to L1 caches

### Additional Potential Instructions

- getfield, which will copy a single lane of a vector register into a scalar register
- combined bit mask/shift operation to (un)pack color values.
- Call to a register (will save link register as a side effect)

### Other

- Handle nan and inf for multiplies
- Handle (exponent) overflow and underflow for floating point multiplies and adds
- Pipelined fp reciprocal/division
   http://ee.istanbul.edu.tr/eng/jeee/main/pages/issues/is21/21011.pdf
- Saturation arithmetic
- Interrupts/Traps
  * Use rollback mechanism.  Allocate control registers to store a trap handler address and store the fault location and type.
- FP absolute value
- FP floor/frac
- Strided and scatter stores end up being rolled back for each lane because of the store buffer.  
- Move control registers out of memory access stage.  Instead, have a set of signals come out of memory access stage to read/write registers (like they are an external memory device)
- Make rtl test able to target emulator

### Performance optimizations
- Strands seem to spend a lot of time waiting on the icache.  The current round robin, single instruction fetch may not be optimal.  Investigate fetching multiple instructions per cycle from the cache to reduce contention. 
- Make instruction fetch stage automatically fetch from target address for unconditional branches (note that call instructions must still have a rollback because link is not forwarded properly)
- Predict conditional branches
- Suspend in strand select stage automatically when an instruction that will take a compulsory rollback is issued.
- Make memory address offsets be a multiple of the access size to increase range (reduces need to separately loading address literals)
- Multi-cycle pipeline has a lot of delay in the 4th stage (normalize):
   mux selects from multiplier/adder pipeline
   priority encoder finds leading bit in unnormalized significand
   barrel shifter/adder to adjust exponent and significand
   another mux to select result of multi-cycle pipeline
   another mux to select between single and multi-cycle pipelines