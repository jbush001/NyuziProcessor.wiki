The alpha benchmark ([alpha.asm](https://github.com/jbush001/VectorProc/blob/master/tests/alpha_benchmark/alpha.asm)) blends a source bitmap into a destination buffer.  It uses a basic formula:

<pre>
    dR = dR * (1.0 - sA) + sR * sA
    dG = dG * (1.0 - sA) + sG * sA
    dB = dB * (1.0 - sA) + sB * sA
</pre>

There d is the destination, s is the source, and each pixel has four components: RGBA.

The test program uses the vector unit to compute values for 16 pixels at a time and has four hardware threads, which process pixels in an interleaved fashion.  It features a mix of memory accesses and computation.

Here is a basic run of the test.
<pre>
$ ./runtest.sh 
...
ran for       16473 cycles
 no issue cycles                 4116
 RAW conflict                 5535
 wait for dcache/store                28315
 wait for icache                 7178
L1 icache hits                13805 misses                   13
L1 dcache hits                  562 misses                  524
L1 store count                  271
L2 cache hits                  283 misses                  517
</pre>

The test image is 64x64 pixels, so we see that we can blend about one pixel every 4 cycles.  

### Processor Pipeline Utilization

The 'no issue cycles' count measures the number of cycles where there is no instruction available to be issued because all strands are blocked.  In this case, it shows that the processor is idle about 25% of the cycles, with the remaining 75% of cycles issuing some instruction.

The next three lines measure the amount of time strands spend in different blocked states.  Note that this is the total across all four strands.  So, for examples, strands spent 28315/(16473 * 4) = 43% percent of their time waiting on a dcache miss or because the store buffer is full (we multiply total cycles by four).  This ends up being the average time _each strand_ spends in each state.

![Instruction Ref](strand-states.png)

The RAW wait occurs when there is a dependency on the result of a long latency instruction (in this case, the multiplications):

<pre>
    dstComponent = dstComponent * oneMinusSrcAlpha
    dstComponent = dstComponent + srcComponent
</pre>

The visualizer app (tools/visualizer) gives us a better view of what's happening.  In this diagram, the horizontal axis is time, with each vertical line representing a clock cycle.  The rows represent the four strand running on the core.  

* Red indicates a strand that is waiting either on a L1 cache load miss or on a full store buffer.  
* Yellow marks a strand that is waiting because of a RAW dependency
* Green represents a strand that is ready to issue.  
* Black represents a strand that is waiting for an instruction from the instruction cache

The narrower blue bar at the bottom indicates where instructions from any strand are actually issued.

<pre>
java -jar visualizer.jar ../../tests/alpha_benchmark/statetrace.txt
</pre>

![Instruction Ref](strand-state-trace.png)

Memory accesses have quite a bit of latency, but the accesses tend to be staggered with computation, so there are generally strands ready to run. However, it seems clear that the instruction fetch stage is failing to keep all of the strand FIFOs full, as indicated by the black strips in the middle of the trace.  These aren't true instruction cache misses (there are only 13 true instruction misses total). Note that this is expected after a mispredicted branch, which have an effective penalty of 2 cycles (After the strand instruction FIFO is emptied, there is one cycle of latency in the L1 instruction cache and one in the FIFO).  Since the processor currently always assumes the branch is not taken, every branch is mispredicted in this program.

### Memory bus utilization

There are 4096 pixels in the source and destination bitmaps. For each pixel, we must fetch one pixel each from the source and destination and write the result back to the destination.  In the best case, this is 12288 cycles.  The memory bus is capable of transferring one pixel per cycle (32 bits wide).  This means we are utilizing about 75% of the theoretical memory bus bandwidth.