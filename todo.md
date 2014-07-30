- Symbolic debugging
 * Modify simulator to support GDB remote debugging protocol (http://www.embecosm.com/appnotes/ean4/embecosm-howto-rsp-server-ean4-issue-2.html#id3083970)
 * Port LLDB (http://lists.cs.uiuc.edu/pipermail/lldb-dev/2012-January/000770.html), (http://lldb.llvm.org/)
 * JTAG?  GDB nub?
- Hardware texture sampling unit (see [here](http://www-graphics.stanford.edu/papers/texture_prefetch/texture_prefetch_comp.pdf))
- Build GLSL or HLSL compiler front end on top of LLVM. 
- Could [LLVM Pipe](http://www.mesa3d.org/llvmpipe.html) target this LLVM backend?

### ISA/programming model improvements to investigate
- Need floating point equal and not equal. Currently it uses integer versions, but those don't properly consider unordered (NaN) floating point compares. 
- Make shift operators wrap shift amount (by ignoring high bits) rather than clamping, which requires extra loic and muxes.
- Floating point negation
- Unsigned integer to floating point.  Hardware is currently signed only, compiler inserts additional code to handle the unsigned case.
- Saturated add/subtract
- Integer modulus
- Need a way to get high 32 bits of multiplication (this also requires having signed and unsigned versions of multiply)
- combined bit mask/shift operation to (un)pack color values.
- External interrupts
- Inter-strand/CPU interrupts?

### Instructions (speced but) not implemented (V1 microarchitecture)
- Integer division (?)
- floor
- frac
- abs
- dpreload

## Simulator
- Merge directed tests into co-simulator.
- To properly simulate interleaved memory accesses, need to simulate store buffer in C simulator (V1 microarchitecture) and have cosimulator events for L2 stores and loads. Modify randomizer so tests all write to the same shared memory segment.
- Add ability to generate memory reference traces from instruction set simulator and run through simulations of various cache architectures (count compulsory/capacity/conflict misses, etc)
- Allow simulation in QEMU

## Tools/Misc
- Unify so programs that run in functional simulator can also run unmodified on FPGA (same memory layout)
- Make common startup and runtime modules that are included in all programs (integer division/modulus, etc)
- Build cache stress test app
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
- Better floating point conformance tests (a lot of edge cases probably need to be fixed)
- Make randomizer generate floating point instructions.
- Directed test harness is hard coded to operate on four strands (because of the way it handles register files).  Fix so it can use an arbitrary number.

## FPGA
- Flag rx FIFO overruns and framing errors in UART
- Allow polling for vsync from VGA and setting framebuffer base address
- Add register to disable VGA controller for performance testing
- Ability to debug in FPGA (over JTAG?)

## 3d engine
(Interesting ideas [here](http://graphics.stanford.edu/papers/gramps-tog/))