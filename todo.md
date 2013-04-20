# todo

## Higher level

- Bring up on FPGA (DE2-115).  Implemented, need to debug.
  * Use block RAM as system memory for bringup
  * Implement SDRAM controller (can reuse block from 'display' project, need to create an AXI interface)
  * Implement serial device/boot ROM for loading code into memory
  * ...or virtual JTAG
  * For rendering more than one frame, need VGA controller to support a programmable based address (via register)
- More sophisticated runtime/3d engine (Interesting ideas [here](http://graphics.stanford.edu/papers/gramps-tog/))
- Better toolchain/SPMD style compiler
  * Work in progress porting LLVM [here](https://github.com/jbush001/LLVMVectorProc)
  * See also Intel's [ISPC](https://github.com/ispc/ispc), which is built on LLVM
- Hardware texture sampling unit (Morton order textures, four bank cache)

## ISA

### Potential Instructions to investigate
- combined bit mask/shift operation to (un)pack color values.
- 64 bit multiplication
- Saturated add/subtract
- Signed integer multiplication/division (currently unsigned only)
- Floating point negation
- Unsigned integer to floating point (currently signed only)
- Integer modulus

## Microarchitecture/Verilog
### Caches
 * dflush/dinvalidate don't currently wait for the operation to complete. A stbar is required to do that.  Should make them wait.  Since rollbacks from the store buffer currently always restart at the current instruction, making these block will result in an infinite loop in the current design: need additional signals to indicate which address to roll back to.
 * Implement dpreload - Should presumably be similar to a normal data cache miss, but there are a few notable differences (especially handling subsequent misses to outstanding requests)

### L2 cache
 * Handle errors from the system memory interface.  Need to propagate error in restarted L2 request and add additional error fields in l2rsp interface.
 * Currently, the system memory queue (l2cache_smi) always prioritizes writes over reads to avoid a hazard.  If it could dynamically detect collisions, it could allow them to run in any order and even have multiple transactions active (which would hide main memory latency better) and process responses out of order (which could reduce SDRAM page misses).  Note that we already track active misses, so that logic may be able to be leveraged.

### Instructions (speced but) not implemented
- Integer division
- floor
- frac
- abs

### Other
- Think about unordered vs. ordered comparisons for floating point.  Document which is done now, which should be default, and if there should be an instruction option to do the other.
- Fault on invalid instructions
  * getfield or shuffle with scalar operand
  * Invalid branch type
- External interrupts
- Inter-strand/CPU interrupts?
- Investigate changing mask register index field to hard code index 31 (normally PC) as all ones.  This would allow not having to encode mask usage in the instruction format and save on instruction bits.
 * B-opcodes extend immediate field when mask is not present.  Perhaps do this for scalar only?
- Need to figure out a way to arbitrate IO bus transactions
- Split transactions for IO bus? (perhaps related to above)

### Performance Optimization Ideas
- Floating point add and multiply do not need to share the normalization stage.  The normalizer for multiplication is much simpler and only needs to shift up to two bits.  Separate these out to reduce delay from the extra mux stages.
- There's no need to convert significands to 2s complement to add them.  The swap operation will already have put the larger value into the first operand slot, so the second one can be added if necessary.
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
- Investigate MPLRU: http://www.ece.iupui.edu/~johnlee/ECE565/papers/ModifiedPseudoLRU.pdf Existing benchmarks are almost entirely cache resident, would need new ones to measure impact of this change.
- There is quite a bit of delay in the l2req path.  There is an arbiter to select strands for load miss queue/store buffer, then another arbiter to select between icache/dcache/store buffer.  These both operate in the same cycle.  This will have a lot of delay. Should somehow collapse these and perhaps add another cycle of latency.
- Replace register file with a multi-banked register files/operand collector

## Tools/Misc
- Merge directed tests into co-simulator.
- Simulate memory latency in axi_sram, including page miss/hit (or just use a real SDRAM controller/testbench model).
- Improved/more sophisticated benchmarks.  Here are some examples:
  * [Livermore Loops](http://www.netlib.org/benchmark/livermorec)? 
  * [PARKBENCH](http://www.netlib.org/parkbench/) (would need to be ported)
  * [NAS Parallel Benchmarks](http://www.nas.nasa.gov/publications/npb.html) 
  * [PARSEC](http://parsec.cs.princeton.edu/download.htm) Seems pretty heavy, but paper is interesting
  * Barnes-Hut.
  * Parallel radix sort
- Enhance visualizer program (allow tracking things like states of pipeline stages, cache state, etc). 
  * Make Java program a more generic Gantt chart viewer and have standard hooks in the simulator for reporting various states. Perhaps post process VCD or LXT files.
  * See also [Performance Analysis Using Pipeline Visualization,  Weaver et. al.](http://www.cs.virginia.edu/kim/tortola/papers/weaver01performance.pdf) 
  * See also [Visualizing Complex Dynamics in Many-Core Accelerator Architectures (Ariel et. al.)](http://www.ece.ubc.ca/~aamodt/papers/aerialvision.ispass2010.pdf)
- Make assembler support writing a listing file (instead of post processing using make_listing.py)
- Make randomizer generate floating point instructions.
- Make randomizer take the number of instructions to execute as a parameter to allow longer tests (needs a way to terminate test cleanly, generate prolog code).
- Switch to using verilator for verilog simulation (http://www.veripool.org/wiki/verilator)?
- Coverage testing (also verilator?)
- Add literal pool support to assembler (may be necessary for compiler)
- Disassembler does not bounds check certain fields that do table lookups, so it crashes on invalid instructions or data
- Make emulator take the number of instructions to run as a command line parameter
- Fix Eclipse plugin to work with multiple strands in emulator
- Better floating point conformance tests
- Synthesis fails on Xilinx tools because they don't like having memories in sensitivity lists (a number of the implied CAMs do this).  
- Self checking tests
- To properly simulate interleaved memory accesses, need to simluate store buffer C simulator and have cosimulator events for L2 stores and loads. Modify randomizer so tests all write to the same shared memory segment.
- Output performance counters in CSV file?  Standard performance counter module type?
- Add ability to generate memory reference traces from instruction set simulator and run through simulations of various cache architectures (count compulsory/capacity/conflict misses, etc)

## Software
- 3D engine rasterizer doesn't handle edge overlap properly (need to chose coverage based on which side it is)
- Programmable pixel shader for 3D engine (prototyped in C++ in firmware/3d-engine/ref_impl, needs to be recoded in asm)