## Higher level

- JTAG loader currently limited to 8k of code.  Need to address this or add a second stage serial loader.
- Symbolic debugging
 * Modify simulator to support GDB remote debugging protocol (http://www.embecosm.com/appnotes/ean4/embecosm-howto-rsp-server-ean4-issue-2.html#id3083970)
 * Port LLDB (http://lists.cs.uiuc.edu/pipermail/lldb-dev/2012-January/000770.html), (http://lldb.llvm.org/)
 * JTAG?  GDB nub?
- Hardware texture sampling unit (see [here](http://www-graphics.stanford.edu/papers/texture_prefetch/texture_prefetch_comp.pdf))
- Build GLSL or HLSL compiler front end on top of LLVM. 
- Could [LLVM Pipe](http://www.mesa3d.org/llvmpipe.html) target this LLVM backend?
- Request official EM_ ELF machine type (https://groups.google.com/forum/#!forum/generic-abi)
- Synthesize with https://github.com/cliffordwolf/yosys and http://opencircuitdesign.com/qflow/index.html to determine area requirements, perform gate level simulations, and estimate power.

## Bugs
- Doing a setlt.f 1.13418960571, inf results in false (not handling inf properly)
- If a branch is made to the error label in tests/fpga/memory_test, the LEDs will not light up.  It appears IO writes are getting dropped.
- Intermittent, possibly related, FPGA bugs:
 * Hang in texture test: race condition with atomic add in barrier.  Two threads receive the same count.
 * texture source address incorrect in texture test.  Appears that a load returned incorrect value for one thread.
 * in Mandelbrot test, thread ID is incorrect (writes to wrong offset)

### Instructions to investigate adding
- Floating point negation
- Unsigned integer to floating point.  Hardware is currently signed only, compiler inserts additional code to handle the unsigned case.
- Saturated add/subtract
- Integer modulus
- Need a way to get high 32 bits of multiplication (this also requires having signed and unsigned versions of multiply)
- combined bit mask/shift operation to (un)pack color values.

### Instructions to investigate removing
- Strided memory access mode is not very useful.  Perhaps eliminate it.
- Complement instruction can be emulated by xoring with constant -1.  Probably redundant.

## Microarchitecture/Verilog
 * Parameterize more microarchitecture options:
   - Number of ways for L1/L2 caches
   - Vector width/number of execution lanes

### Caches
 * dflush/stbar does not (and really cannot currently) wait for the data to be actually be committed to RAM.  It only waits for it to be enqueued into the writeback buffer.
 * XXX_is_restarted_request in L2 cache should probably be renamed to is_fill or something like that.
  There are requests that are technically restarted that aren't fills, and the name is misleading.
 * Implement dpreload - Should presumably be similar to a normal data cache miss, but there are a few notable differences (especially handling subsequent misses to outstanding requests)
 * Handle errors from the system memory interface.  Need to propagate error in restarted L2 request and add additional error fields in l2rsp interface (ultimately, these will raise an exception). _This can't really work for writebacks_
 * Currently, the system memory queue (l2cache_smi) always prioritizes writes over reads to avoid a hazard.  If it could dynamically detect collisions, it could allow them to run in any order and even have multiple transactions active (which would hide main memory latency better) and process responses out of order (which could reduce SDRAM page misses). 

### Instructions (speced but) not implemented
- Integer division
- floor
- frac
- abs

### Other
- Add rounding stage to floating point pipeline (?)
- Fault on invalid instructions
  * getlane or shuffle with scalar operand
  * Invalid branch type
- External interrupts
- Inter-strand/CPU interrupts?
- Need to figure out a way to arbitrate IO bus transactions
- Split transactions for IO bus? (perhaps related to above)
- Expose performance counters to software
- Performance counters currently only work for first core: expand to multiple cores.

### Performance Optimization Ideas
- More sophisticated hardware locking primitives (eg transactional locks)
- Optimize spinlocks (http://citeseerx.ist.psu.edu/viewdoc/download?doi=10.1.1.158.273&rep=rep1&type=pdf)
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
- Investigate MPLRU: http://www.ece.iupui.edu/~johnlee/ECE565/papers/ModifiedPseudoLRU.pdf Existing benchmarks are almost entirely cache resident, would need new ones to measure impact of this change.
- Multiple, banked L2 caches
- A ring bus might be more efficient between L1 caches and L2 cache
- Possibly replace existing register file with a multi-banked register file/operand collector
- If store queue in L2 cache fills up, all cores will probably stop running in short order (because they can't write).

## Simulator
- Merge directed tests into co-simulator.
- To properly simulate interleaved memory accesses, need to simulate store buffer C simulator and have cosimulator events for L2 stores and loads. Modify randomizer so tests all write to the same shared memory segment.
- Add ability to generate memory reference traces from instruction set simulator and run through simulations of various cache architectures (count compulsory/capacity/conflict misses, etc)
- Display framebuffer output from C simulator in a window (Use libSDL?)

## Tools/Misc
- Unify so programs that run in functional simulator also run unmodified on FPGA
- Make common startup and runtime modules that are included in all programs.
- Build cache stress test app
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
- Verilator hardware coverage testing
- Better floating point conformance tests (a lot of cases need to be fixed)
- Make randomizer generate floating point instructions.
- Directed test harness is hard coded to operate on four strands (because of the way it handles register files).  Fix so it can use an arbitrary number.

## FPGA
- Flag rx FIFO overruns and framing errors in UART
- Allow polling for vsync from VGA and setting framebuffer base address
- Add register to disable VGA controller for performance testing
- Ability to debug in FPGA (over JTAG?)

## New 3d engine
(Interesting ideas [here](http://graphics.stanford.edu/papers/gramps-tog/))