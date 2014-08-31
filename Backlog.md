- BUG: -inf <= -inf returns false.  Should return true.
- Illegal instruction tests.  Many places don't qualify with 'invalid' field in instruction, which will cause odd effects.
- Clean up exception/interrupt instruction handling.  Need a return from exception instruction. Restore interrupts on return from interrupt handler. 
- dinvalidate/iinvalidate not implemented yet in V2 architecture
- Better floating point conformance tests (a lot of edge cases probably need to be fixed)
- Handle FP addition overflow
- Handle FP multiplication exponent underflow
- Turn on floating point instructions in randomizer
- Symbolic debugging
 * Modify simulator to support GDB remote debugging protocol (http://www.embecosm.com/appnotes/ean4/embecosm-howto-rsp-server-ean4-issue-2.html#id3083970)
 * Port LLDB (http://lists.cs.uiuc.edu/pipermail/lldb-dev/2012-January/000770.html), (http://lldb.llvm.org/)
 * Add debugging support to hardware pipeline (JTAG)
- Hardware texture sampling unit (see [here](http://www-graphics.stanford.edu/papers/texture_prefetch/texture_prefetch_comp.pdf))
- Virtual Memory Support 
  * Add TLBs to ifetch_tag_stage and dcache_tag_stage, perform virtual to physical mapping in parallel with
    tag lookup. The L1 cache will be virtually mapped, physically tagged.
  * Each TLB is an instance of 'cam' module, as well as a LRU to control replacement.
  * Queue TLB misses in load_miss_queue. Add an additional flag to each entry to mark as such.
  * Add logic to the L2 bus interface state machine to walk page tables and satisfy TLB misses.  The L2 cache
    is physically mapped/physically tagged.
  * A secondary TLB in the L2 cache as an optimization to avoid system memory accesses.
  * Add logic to raise page fault logic. Most already exists for data alignment exceptions, need to 
    pass through from instruction fetch
- Inter-thread/CPU interrupts
- Need floating point equal and not equal. Currently it uses integer versions, but those don't properly consider unordered (NaN) floating point compares. 
- Need a way to get high 32 bits of multiplication (this also requires having signed and unsigned versions of multiply)
- combined bit mask/shift operation to (un)pack color values.
- dpreload
- To properly simulate interleaved memory accesses, need to simulate store buffer in C simulator (V1 microarchitecture) and have cosimulator events for L2 stores and loads. Modify randomizer so tests all write to the same shared memory segment.
- QEMU?
- Unify so programs that run in functional simulator can also run unmodified on FPGA (same memory layout)
- Make common startup and runtime modules that are included in all programs (integer division/modulus, etc)
- Cache stress test app
- Improved/more sophisticated benchmarks.  Here are some examples:
  * [Livermore Loops](http://www.netlib.org/benchmark/livermorec)? 
  * [PARKBENCH](http://www.netlib.org/parkbench/) (would need to be ported)
  * [NAS Parallel Benchmarks](http://www.nas.nasa.gov/publications/npb.html) 
  * [PARSEC](http://parsec.cs.princeton.edu/download.htm) Seems pretty heavy, but paper is interesting
  * Barnes-Hut.
  * Parallel radix sort
  * Image filtering/processing (dilation, erosion, canny edge detection, Hough transform, etc)
  * FFT/Wavelet transform 
- Enhance visualizer program (allow tracking things like states of pipeline stages, cache state, etc). 
  * Make Java program a more generic Gantt chart viewer and have standard hooks in the simulator for reporting various states. Perhaps post process VCD or LXT files.
  * See also [Performance Analysis Using Pipeline Visualization,  Weaver et. al.](http://www.cs.virginia.edu/kim/tortola/papers/weaver01performance.pdf) 
  * See also [Visualizing Complex Dynamics in Many-Core Accelerator Architectures (Ariel et. al.)](http://www.ece.ubc.ca/~aamodt/papers/aerialvision.ispass2010.pdf)
- Verilator hardware coverage testing
- Flag rx FIFO overruns and framing errors in UART
- Add register to disable VGA controller for performance testing
- Build GLSL or HLSL compiler front end on top of LLVM?

