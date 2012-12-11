# todo

## Higher level

- Bring up on FPGA (DE2-115).  Implemented, need to debug.
  * Use block RAM as system memory for bringup
  * Implement SDRAM controller (can reuse block from 'display' project, need to create an AXI interface)
  * Implement serial device for loading code into memory
  * JTAG debug capabilities? 
- Get SMP/cache coherence working in simulation (started in 'smp' branch).  Fairly close, need to implement update messages, l2rsp state machine.
- More sophisticated runtime/3d engine
- Better toolchain/SPMD style compiler
- Hardware texture sampling unit (Morton order textures, four bank cache)

## ISA

### Potential Instructions to investigate
- combined bit mask/shift operation to (un)pack color values.
- 64 bit multiplication
- Saturated add/subtract
- Signed integer multiplication/division
- Floating point negation
- Unsigned integer to floating point
- Hardware modulus

## Microarchitecture/Verilog
### Caches
 * Implement dinvalidate instruction - The only tricky part is that tag memory is currently read and updated in the same stage.  Since an invalidate needs to do a read (to determine which way, if any, contains the line) followed by a write a cycle later, this needs to be restructured.  Either the write to tag memory can be done in the directory stage or an invalidate instruction should be restarted.
 * Implement iinvalidate instruction - The L2 cache does not currently track which lines are in the instruction cache (only the data cache), so it cannot currently invalidate lines directly.  In instruction invalidate will also take two cycles to complete (in the L1 cache): one to find if the line is resident and another to remove it.
 * Implement dpreload - Should presumably be similar to a normal data cache miss.
 * Implement uncached stores/loads - Use a separate data path, since it is very different from the cached path. Need to determine if this should use split transactions or single cycle only.
 * dflush should also invalidate line

### L2 cache
 * Implement write update supported (for SMP).  This could either:
  - Stall the L2 cache pipeline to send multiple l2rsp invalidate packets (one for each core).
  - Have a field for each core in the packet that indicates the way and whether an invalidate is necessary.
 * Handle errors from the system memory interface.  Need to propagate error in restarted L2 request and add additional error fields in l2rsp interface.
 * Currently, the system memory queue (l2cache_smi) always prioritizes writes over reads to avoid a hazard.  If it could dynamically detect collisions, it could allow them to run in any order and even have multiple transactions active (which could reduce SDRAM page misses).  Note that we already track active misses, so that logic may be able to be leveraged.

### Instructions not implemented
- Integer division
- Floating point division
- floor
- frac
- abs

### Other
- Investigate changing mask register index field to hard code index 31 (normally PC) as all ones.  This would allow not having to encode mask usage in the instruction format and save on instruction bits.
 * B-opcodes extend immediate field when mask is not present.  Perhaps do this for scalar only?
- If the instruction format were rearranged so the format field occurred first, decoding could be done with a simple ROM that indexed on the first 7 bits of the instruction (bits that are not part of the format field or type specifier would be ignored by duplicating entries).  For example, format A/scalar/scalar would be in the lookup table as 7'b110000x
 * May need to change compare instructions to have an explicit format type so decode stage doesn't need to look at opcode.
- sram_1r1w is modeled (in most cases) as read-before-write. When the same address is read and written the same cycle, the old value at the location is returned.  This is fine for FPGAs, but is not generally applicable.  Should modify all places to avoid reads/writes to the same location.
 * cache_lru: read during write occurs because updates occur one cycle after reads. Potentially replace this with flops.
 * L1 cache data and tags: when a line is replaced, the old value in that line may be read in the same cycle.  Should probably bypass new data (which should presumably have a higher hit rate anyway).
 * L2 cache tag/data: when a write to a line is one cycle ahead of a read, this can happen.  Should create an explicit bypass path.
 * L2 cache dirty bits: when a line is replaced by a write miss, we need to know if the old line is dirty and set the dirty bit for the new value.  Perhaps replace sram with flops.
 * L2 cache dir: Probably don't care about read value when a write occurs (the latter occurs on a cache miss).
 * sync_fifo: I don't think simultaneous read/write can occur in the same cycle because full_o is registered.
- Handle nan and inf for multiplies
- Handle (exponent) overflow and underflow for floating point multiplies and adds
- Finish fp reciprocal/division
  * Need to return inf/nan properly when dividing by zero
  * Explore pipelined version w/ NR refinement stage (may take a lot of area)
  * Could do multi-cycle version, tracking allocation/conflicts in strand select stage.
  * Possibly stick with an estimate and have software code refinement (each step doubles the number of bits of precision, so would need to have a LUT with 6 bits, then have two refinements, for a total of 7 instructions).  Would want to move this to the single cycle arithmetic pipeline.
- Move control registers out of memory access stage.  Instead, have a set of signals come out of memory access stage to read/write registers (like they are an external memory device)
- Fault on invalid instructions?
  * getfield or shuffle with scalar operand
  * Invalid branch type
- Fault on unaligned memory access
- Interrupts/Traps
  * Use rollback mechanism.  Allocate control registers to store a trap handler address and store the fault location and type.  These should be handled in the writeback stage when the offending instruction is retired to ensure they are "precise" (specifically that a prefetched instruction, instruction after a mispredicted branch, or instruction after a L1 cache miss don't incorrectly trigger a fault).
- Make writes to cr31 suspend only the current strand.

### Performance optimizations
- Strands seem to spend a lot of time waiting on the icache.  The current round robin, single instruction fetch may not be optimal.  Investigate fetching multiple instructions per cycle from the cache. 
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
- It's possible to co-issue multiple scalar instructions.  Basically, modify the FIFO so both instructions are accessible. This would also require another scalar bypassing path. It will be possible to issue the instruction down the next vector lane (or possible multiple lanes) if the following conditions are true:
 * Both instructions are scalar arithmetic
 * There is no dependency between the destination of the first instruction and the source of the second.
 * The instructions have one cycle of latency
- Making L1D cache have two stages (tag check then data) could improve things in a few ways:
 * Remove the large 512x4 mux that selects the hit way, decreasing gate count and delay in the writeback stage
 * Lower power usage because fewer data banks are accessed.
- When a L2 write miss occurs and the mask is set to all ones, arguably it should not read the data from memory because it will just be overwritten anyway.  Perhaps special case this.

## Tools/Misc
- Improved/more sophisticated benchmarks.
- Enhance visualizer program (allow tracking things like states of pipeline stages, cache state, etc)
- Make assembler support writing a listing file (instead of post processing using make_listing.py)
- Make randomizer generate floating point instructions.
- Make randomizer take the number of instructions to execute as a parameter
- Switch to using verilator for simulation (http://www.veripool.org/wiki/verilator)
- Coverage testing (also verilator?)
- Add literal pool support to assembler
- Disassembler does not bounds check certain fields that do table lookups, so it crashes on invalid instructions or data
- Make emulator take the number of instructions to run as a command line parameter
- Fix Eclipse plugin to work with multiple strands in emulator
- Better floating point conformance tests
- Synthesis fails on Xilinx tools because they don't like having memories in sensitivity lists (a number of the implied CAMs do not).  
- Self checking tests
- Build a co-simulation environment for architectural state checking (instead of post-processing the register transfers with a Python script). This will allow timing dependent tests in the randomizer test harness.