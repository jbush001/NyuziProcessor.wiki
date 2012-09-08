# todo

## ISA
- Renumber instruction opcodes so floating point instructions start at 1100000 (give more integer types)
- Change sitof and sftoi to simple itof and ftoi.  Having to provide a second operand (especially floating point) makes code more cumbersome and consumes cycles needlessly in many cases.

### Potential Instructions to investigate
- combined bit mask/shift operation to (un)pack color values.
- 64 bit multiplication
- Saturated add/subtract
- Signed integer multiplication/division
- Floating point negation

## Microarchitecture/Verilog
### Caches
 * Implement dinvalidate instruction - The only tricky part is that tag memory is currently read and updated in the same stage.  Since an invalidate needs to do a read (to determine which way, if any, contains the line) followed by a write a cycle later, this needs to be restructured.  Either the write to tag memory can be done in the directory stage or an invalidate instruction should be restarted.
 * Implement iinvalidate instruction - The L2 cache does not currently track which lines are in the instruction cache (only the data cache), so it cannot currently invalidate lines directly.  In instruction invalidate will also take two cycles to complete (in the L1 cache): one to find if the line is resident and another to remove it.
 * Implement dpreload - Should presumably be similar to a normal data cache miss.
 * Implement uncached stores/loads - For stores, can put in store buffer.  For loads, probably need to have an additional state for load miss buffer entries (since these will necessarily cause a strand rollback).  The load buffer miss entry would hold the value that was read until the strand can retrieve it.
 * dflush should also invalidate line

### L2 cache
 * Stall incoming l2req packets if the system memory queue fills up. Need to account for packets in earlier stages of L2 pipeline (since you don't know it will fill up until a few cycles later). Note that this isn't a problem with one core, since the system memory queue is currently large enough to handle all 12 possible outstanding requests, but will be a problem with multiple cores.  
 * Implement write invalidate/update supported (for SMP).  This could either:
  - Stall the L2 cache pipeline to send multiple l2rsp invalidate packets (one for each core).
  - Have a field for each core in the packet that indicates the way and whether an invalidate is necessary.
 * Handle errors from the system memory interface.  Need to propagate error in restarted L2 request and add additional error fields in l2rsp interface.

### Instructions not implemented
- Integer division
- Floating point division
- floor
- frac
- abs

### Other

- Fix sync_fifo to not use continuous assignment to read back values (explicitly discouraged by Altera).
- Handle nan and inf for multiplies
- Handle (exponent) overflow and underflow for floating point multiplies and adds
- Finish fp reciprocal/division
  * Explore pipelined version w/ NR refinement stage (may take a lot of area)
  * Could do multi-cycle version, tracking allocation/conflicts in strand select stage.
- Move control registers out of memory access stage.  Instead, have a set of signals come out of memory access stage to read/write registers (like they are an external memory device)
- Fault on invalid instructions?
  * getfield or shuffle with scalar operand
  * Invalid branch type
- Fault on unaligned memory access
- Interrupts/Traps
  * Use rollback mechanism.  Allocate control registers to store a trap handler address and store the fault location and type.  These should be handled in the writeback stage when the offending instruction is retired to ensure they are "precise" (specifically that a prefetched instruction, instruction after a mispredicted branch, or instruction after a L1 cache miss don't incorrectly trigger a fault).

### Performance optimizations
- Strands seem to spend a lot of time waiting on the icache.  The current round robin, single instruction fetch may not be optimal.  Investigate fetching multiple instructions per cycle from the cache. 
- Make instruction fetch stage automatically fetch from target address for unconditional branches 
  * Note that call instructions may still need a rollback because link register is not forwarded properly
- Predict conditional branches
  * Will need to properly ignore exceptions that arise from mispredicted instruction paths.
- Suspend in strand select stage automatically when an instruction that will take a compulsory rollback is issued.
- Make memory address offsets be a multiple of the access size to increase range (reduces need to separately load address literals)
- Multi-cycle pipeline has a lot of delay in the 4th stage (normalize):
   mux selects from multiplier/adder pipeline
   priority encoder finds leading bit in unnormalized significand
   barrel shifter/adder to adjust exponent and significand
   another mux to select result of multi-cycle pipeline
   another mux to select between single and multi-cycle pipelines
- A rollback occurs for each lane for strided and scatter stores.  Should improve somehow.
- Write combining in store buffer (may help with above).
- Explicitly detect RAW hazards (for multi-cycle instructions or loads) instead of inserting NOPs unconditionally.
- Restructure vector transfers so the strand is suspended and restarted once the transfer is complete with an updated mask.  Aggressively fill as many lanes as possible from each cache result.  This would add more latency, but would ensure using the minimum number of issue cycles possible.

## Tools/Misc
- Make randomizer generate floating point instructions (need emulator to also support these using constraints in machine FPU like rounding modes, subnormal support, etc.)
- Switch to using verilator for simulation (http://www.veripool.org/wiki/verilator)
- Coverage testing (also verilator)
- Add literal pool support to assembler
- Disassembler does not bounds check certain fields that do table lookups, so it crashes on invalid instructions or data