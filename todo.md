# todo

## Higher level

- More sophisticated runtime/3d engine (Interesting ideas [here](http://graphics.stanford.edu/papers/gramps-tog/))
- Better toolchain/SPMD style compiler
  * Work in progress porting LLVM [here](https://github.com/jbush001/LLVM-GPGPU)
  * See also Intel's [ISPC](https://github.com/ispc/ispc), which is built on LLVM
- Hardware texture sampling unit (see [here](http://www-graphics.stanford.edu/papers/texture_prefetch/texture_prefetch_comp.pdf))

## ISA

### Potential Instructions to investigate
- Floating point negation
- Unsigned integer to floating point (currently signed only)
- Saturated add/subtract
- Integer modulus
- 64 bit multiplication
- combined bit mask/shift operation to (un)pack color values.

## Microarchitecture/Verilog
 * Parameterize more microarchitecture options:
   - Number of sets/ways for L1/L2 caches
   - Vector width/number of execution lanes

### Caches
 * dflush/dinvalidate don't currently wait for the operation to complete. A stbar is required to do that.  Should make them wait.  Since rollbacks from the store buffer currently always restart at the current instruction, making these block will result in an infinite loop in the current design: need additional signals to indicate which address to roll back to. _On further thought, there is a performance advantage to not blocking.  Perhaps rename stbar to something like 'sync' and update documentation_
 * Implement dpreload - Should presumably be similar to a normal data cache miss, but there are a few notable differences (especially handling subsequent misses to outstanding requests)

### L2 cache
 * dflush/stbar does not (and really cannot currently) wait for the data to be actually be committed to RAM.  It only waits for it to be enqueued into the writeback buffer.
 * Handle errors from the system memory interface.  Need to propagate error in restarted L2 request and add additional error fields in l2rsp interface (ultimately, these will raise an exception).
 * Currently, the system memory queue (l2cache_smi) always prioritizes writes over reads to avoid a hazard.  If it could dynamically detect collisions, it could allow them to run in any order and even have multiple transactions active (which would hide main memory latency better) and process responses out of order (which could reduce SDRAM page misses).  Note that we already track active misses, so that logic may be able to be leveraged.

### Instructions (speced but) not implemented
- Integer division
- floor
- frac
- abs

### Other
- Clean up accounting for strand states. Currently hard coded to four strands.
- Back out change to multiply pointer addresses by 4.  This would preclude unaligned accesses if it were desired at some point in the future.
- Review handling of unordered vs. ordered comparisons for floating point.  Document which is done now, which should be default, and if there should be an instruction option to do the other.
- Support multi-cycle arithmetic ops (that is, ones that aren't pipelined but stop the current strand and occupy an execution unit for multiple cycles).
- Fault on invalid instructions
  * getfield or shuffle with scalar operand
  * Invalid branch type
- External interrupts
- Inter-strand/CPU interrupts?
- Need to figure out a way to arbitrate IO bus transactions
- Split transactions for IO bus? (perhaps related to above)
- Expose performance counters to software
- Performance counters currently only work for first core: think about how to expand to multiple cores.

### Performance Optimization Ideas
- More sophisticated hardware locking primitives (eg transactional locks)
- Optimize spinlocks (http://citeseerx.ist.psu.edu/viewdoc/download?doi=10.1.1.158.273&rep=rep1&type=pdf)
- Floating point add and multiply do not need to share the normalization stage.  The normalizer for multiplication is much simpler and only needs to shift up to two bits.  Separate these out to reduce delay from the extra mux stages.
- FP add currently converts significands to 2s complement before adding them. This may not be the best implementation. The swap operation can already have put the larger value into the first operand slot (with an additional compare), so the second one can be subtracted if necessary. Experiment to determine which approach is faster/smaller.
- Suspend in strand select stage automatically when an instruction that will take a compulsory rollback is issued (for example, branch to a register address, which cannot be predicted)
- Multi-cycle pipeline has a lot of delay in the 4th stage (normalize):
   mux selects from multiplier/adder pipeline
   priority encoder finds leading bit in unnormalized significand
   barrel shifter/adder to adjust exponent and significand
   another mux to select result of multi-cycle pipeline
   another mux to select between single and multi-cycle pipelines
- Making L1D cache have two stages (tag check then data) could improve things in a few ways:
 * Remove the large 512x4 mux that selects the hit way, decreasing gate count and delay in the writeback stage
 * Lower power usage because fewer data banks are accessed.
- A rollback occurs for each lane for strided and scatter stores.  Should improve somehow.
- Write combining in store buffer (may help with above).
- Use a scoreboard (or other mechanism) to track RAW dependencies for multi-cycle instructions or loads instead of always suspending strand.
- Restructure vector transfers so the strand is suspended and restarted once the transfer is complete with an updated mask.  Aggressively fill as many lanes as possible from each cache result.  This would add more latency, but would ensure using the minimum number of issue cycles possible.
- It's possible to co-issue multiple scalar instructions.  Basically, modify the FIFO so both instructions are accessible. This would also require another scalar bypassing path. It will be possible to issue the instruction down the next vector lane (or possible multiple lanes) if the following conditions are true:
 * Both instructions are scalar arithmetic
 * There is no dependency between the destination of the first instruction and the source of the second.
 * The instructions have one cycle of latency
- Investigate MPLRU: http://www.ece.iupui.edu/~johnlee/ECE565/papers/ModifiedPseudoLRU.pdf Existing benchmarks are almost entirely cache resident, would need new ones to measure impact of this change.
- There is quite a bit of delay in the l2req path.  There is an arbiter to select strands for load miss queue/store buffer, then another arbiter to select between icache/dcache/store buffer.  These both operate in the same cycle.  This will have a lot of delay. Should somehow collapse these and perhaps add another cycle of latency.
- A ring bus would be more efficient between L1 caches and L2 cache, but current architecture precludes this because it requires broadcasting store acks/write updates.  Research how L2 cache/protocol could be modified to support alternative interconnects.
- Possibly replace existing register file with a multi-banked register file/operand collector
- If store queue in L2 cache fills up, all cores will probably stop running in short order (because they can't write).

## Tools/Misc
- directed test harness is hard coded to operate on four strands (because of the way it handles initial/final register values).  Fix so it can use an arbitrary number.
- Doing s0 = 0x1000 will result in assembler error. This is disagreement between code generator and parser about sizes that can be emitted without using literal pool.
- Merge directed tests into co-simulator.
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
- Make randomizer take the number of instructions to execute as a parameter to allow longer tests (needs a way to terminate test cleanly, generate prolog code).  Also make instruction probability profile a parameter.
- Switch to using verilator for verilog simulation (http://www.veripool.org/wiki/verilator)?
- Coverage testing (also verilator?)
- Disassembler does not bounds check certain fields that do table lookups, so it crashes on invalid instructions or data
- Make emulator take the number of instructions to run as a command line parameter
- Fix Eclipse plugin to work with multiple strands in emulator
- Better floating point conformance tests (a lot of cases need to be fixed)
- Make randomizer generate floating point instructions.
- Synthesis fails on Xilinx tools because they don't like having memories in sensitivity lists (a number of the implied CAMs do this).  
- Self checking tests
- To properly simulate interleaved memory accesses, need to simluate store buffer C simulator and have cosimulator events for L2 stores and loads. Modify randomizer so tests all write to the same shared memory segment.
- Add ability to generate memory reference traces from instruction set simulator and run through simulations of various cache architectures (count compulsory/capacity/conflict misses, etc)
- Merge duplicate literal pool entries in assembler
- Display framebuffer output from C simulator in a window (animation)
- Support C preprocessor file and line directives in assembler so it creates debug info properly.
- Sampling profiler.  Make assembler build some kind of output that indicates where functions start and stop (perhaps need some new keywords).  Program could postprocess VCD waveform to read program counters.  Could even give detailed breakdown of "virtual performance counters" on a per function basis (for example, this function spent a lot of time waiting on cache).

## FPGA
- Flag rx FIFO overruns and framing errors in UART
- Allow polling for vsync from VGA and setting framebuffer base address
- Ability to debug in FPGA (over JTAG?)

## Software
- Programmable pixel shader for 3D engine (prototyped in C++ in firmware/3d-engine/ref_impl, needs to be recoded in asm)
- When 'fence' is in FIFO, can often livelock if the same strand keeps acquiring the spinlock.
- Contention for single lock has a large performance impact.  Should perhaps instead have each strand just fully render all primitives for a tile on the screen.