# todo

## Higher level

- Bring up on FPGA (DE2-115).  Implemented, need to debug.
  * Use block RAM as system memory for bringup
  * Implement SDRAM controller (can reuse block from 'display' project, need to create an AXI interface)
  * Implement serial device for loading code into memory
  * Debug interface?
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
- Integer modulus

## Microarchitecture/Verilog
### Caches
 * dflush/dinvalidate don't currently wait for the operation to complete. A stbar is required to do that.  Should make them wait.  The challenge is that rollbacks from the store buffer currently always restart at the current instruction, so making these block will result in an infinite loop.  Need additional signals to indicate which address to roll back to.
 * Implement dpreload - Should presumably be similar to a normal data cache miss, but there are a few notable differences (especially handling subsequent misses to outstanding requests)
 * reset currently does not clear cache valid bits (which are stored with tags).  These should be moved out of SRAM into regular flops and explicitly cleared.

### L2 cache
 * Implement write update supported (for SMP).  This could either:
  - Stall the L2 cache pipeline to send multiple l2rsp invalidate packets (one for each core).
  - Have a field for each core in the packet that indicates the way and whether an invalidate is necessary.
 * Handle errors from the system memory interface.  Need to propagate error in restarted L2 request and add additional error fields in l2rsp interface.
 * Currently, the system memory queue (l2cache_smi) always prioritizes writes over reads to avoid a hazard.  If it could dynamically detect collisions, it could allow them to run in any order and even have multiple transactions active and process responses out of order (which could reduce SDRAM page misses).  Note that we already track active misses, so that logic may be able to be leveraged.

### Instructions (speced but) not implemented
- Integer division
- floor
- frac
- abs

### Other
- Fault on invalid instructions
  * getfield or shuffle with scalar operand
  * Invalid branch type
- External interrupts
- Inter-strand/CPU interrupts?
- Make writes to cr31 suspend only the current strand (could be useful for verification tests)
- Investigate changing mask register index field to hard code index 31 (normally PC) as all ones.  This would allow not having to encode mask usage in the instruction format and save on instruction bits.
 * B-opcodes extend immediate field when mask is not present.  Perhaps do this for scalar only?
- Floating point add and multiply do not need to share the normalization stage.  The normalizer for multiplication is much simpler and only needs to shift up to two bits.  Separate these out.
- There's no need to convert significands to 2s complement to add them.  The swap operation will already have put the larger value into the first operand slot, so the second one can be added if necessary.

### Performance optimizations
- Suspend in strand select stage automatically when an instruction that will take a compulsory rollback is issued (for example, branch to a register address)
- Make memory address offsets be a multiple of the access size to increase range (reduces need to separately load address literals)
- Multi-cycle pipeline has a lot of delay in the 4th stage (normalize):
   mux selects from multiplier/adder pipeline
   priority encoder finds leading bit in unnormalized significand
   barrel shifter/adder to adjust exponent and significand
   another mux to select result of multi-cycle pipeline
   another mux to select between single and multi-cycle pipelines
- A rollback occurs for each lane for strided and scatter stores.  Should improve somehow.
- Write combining in store buffer (may help with above).
- Use a scoreboard to track RAW dependencies (for multi-cycle instructions or loads) instead of always suspending strand.
- Restructure vector transfers so the strand is suspended and restarted once the transfer is complete with an updated mask.  Aggressively fill as many lanes as possible from each cache result.  This would add more latency, but would ensure using the minimum number of issue cycles possible.
- It's possible to co-issue multiple scalar instructions.  Basically, modify the FIFO so both instructions are accessible. This would also require another scalar bypassing path. It will be possible to issue the instruction down the next vector lane (or possible multiple lanes) if the following conditions are true:
 * Both instructions are scalar arithmetic
 * There is no dependency between the destination of the first instruction and the source of the second.
 * The instructions have one cycle of latency
- Making L1D cache have two stages (tag check then data) could improve things in a few ways:
 * Remove the large 512x4 mux that selects the hit way, decreasing gate count and delay in the writeback stage
 * Lower power usage because fewer data banks are accessed.
- Investigate MPLRU: http://www.ece.iupui.edu/~johnlee/ECE565/papers/ModifiedPseudoLRU.pdf Existing benchmarks are almost entirely cache resident, would need new ones to measure this.

## Tools/Misc
- Merge directed tests into co-simulator.
- Simulate memory latency in axi_sram, including page miss/hit.
- Improved/more sophisticated benchmarks.
- Enhance visualizer program (allow tracking things like states of pipeline stages, cache state, etc)
- Make assembler support writing a listing file (instead of post processing using make_listing.py)
- Make randomizer generate floating point instructions.
- Make randomizer take the number of instructions to execute as a parameter to allow longer tests (needs a way to terminate test cleanly, generate prolog code).
- Switch to using verilator for verilog simulation (http://www.veripool.org/wiki/verilator)?
- Coverage testing (also verilator?)
- Add literal pool support to assembler
- Disassembler does not bounds check certain fields that do table lookups, so it crashes on invalid instructions or data
- Make emulator take the number of instructions to run as a command line parameter
- Fix Eclipse plugin to work with multiple strands in emulator
- Better floating point conformance tests
- Synthesis fails on Xilinx tools because they don't like having memories in sensitivity lists (a number of the implied CAMs do not).  
- Self checking tests
- To properly simulate interleaved memory accesses, need to emulate store buffer C simulator and have cosimulator events for L2 stores and loads.