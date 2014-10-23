- Improve librender
  * Add support for draw calls with state
  * More efficient bin assignment
  * Generic task dispatcher.  Allow geometry and pixel phases from different frames to overlap.
  * Mip mapping in TextureSampler.  Determine pitch between first two samples in 4x4 grid.
- Interrupts/traps
  * Currently limited by ability to only rollback one thread per cycle. Perhaps make a separate trap logic unit that allows multiple rollbacks and reconciles interrupts/exceptions.
  * Add ability to raise inter-thread/inter-CPU interrupts, perhaps with a control register.
  * Need an interrupt controller that handles prioritizing/identifying external interrupts.
  * An interrupt can cause an IO address to be written or read twice.
- Floating point
 * BUG: -inf <= -inf returns false.  Should return true.  Special case.
 * Need floating point equal and not equal. Currently it uses integer versions, but those don't properly consider unordered (NaN) floating point compares. 
 * Handle FP addition overflow
 * Handle FP multiplication exponent underflow
 * Better floating point conformance tests (a lot of edge cases probably need to be fixed)
 * Turn on floating point instructions in randomizer
- Illegal instruction tests.  Many places probably don't qualify with 'invalid' field in instruction, which could cause odd effects.
- Implement dinvalidate/iinvalidate 
- Debugging Improvments
 * Get LLDB working with simulator remote gdb protocol.
 * Add JTAG debugging support to hardware pipeline (ICE).  Allow suspending thread issue from the instruction fetch stage, allow injection of instructions from there.  Expose a control register who's contents can be read/written and are visible as JTAG register.  Instruction sequences can be injected to perform debug actions (read/write registers and memory, etc)
 * Single step trap?
- Move bootloader into ROM, or make JTAG loader be able to load images into SDRAM
- Simulator realtime framebuffer window only works on Mac.  Switch to using cross platform library like wxWidgets.
- L2 cache automatic hardware prefetch
- Simple RTOS for dispatching jobs to multiple cores
- Special function unit for square root, trigonometric, etc. ?
- Filesystem access to allow loading larger data files  
  * SD card hardware interface
  * Filesystem software library
- Hardware texture sampling unit (see [here](http://www-graphics.stanford.edu/papers/texture_prefetch/texture_prefetch_comp.pdf))
- Virtual Memory Support?
  * Add TLBs to ifetch_tag_stage and dcache_tag_stage, perform virtual to physical mapping in parallel with tag lookup. The L1 cache would be virtually mapped, physically tagged.
  * Add logic to raise page fault logic. Most already exists for data alignment exceptions, need to pass through from instruction fetch
  * Add software TLB management instructions or control registers
- Port glslang to this architecture.
  * Front end here: http://www.opengl.org/sdk/tools/glslang/.  The code to output platform specific code
    is in glslang/MachineIndependent/intermOut.cpp
  * An example of code that emits parallelized LLVM IR is here: https://github.com/jbush001/LLVM-GPGPU/tree/master/tools/spmd-compile (specifically SPMDBuilder)
- Need a way to get high 32 bits of multiplication (this also requires having signed and unsigned versions of multiply)
- Implement dpreload (simulate to determine if this would be useful)
- To properly simulate interleaved memory accesses, need to simulate store buffer in C simulator and have cosimulator events for L2 stores and loads. Modify randomizer so tests all write to the same shared memory segment.
- Unify so programs that run in functional simulator can also run unmodified on FPGA (same memory layout)
  * Add discontiguous memory range support so simulator, or
  * Modify JTAG loader so it can read into SDRAM, eliminate boot SRAM, and put SDRAM at address 0
- Improved/more sophisticated benchmarks.  Some examples:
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