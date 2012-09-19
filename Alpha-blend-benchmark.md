The alpha benchmark ([alpha.asm](https://github.com/jbush001/VectorProc/blob/master/benchmarks/alpha_blend/alpha.asm)) blends a source bitmap into a destination buffer.  It uses a basic formula:

<pre>
    dR = dR * (1.0 - sA) + sR * sA
    dG = dG * (1.0 - sA) + sG * sA
    dB = dB * (1.0 - sA) + sB * sA
</pre>

Where d is the destination, s is the source, and each pixel has four components: RGBA.

The test program uses the vector unit to compute values for 16 pixels at a time and has four hardware threads, which process pixels in an interleaved fashion.  It features a mix of memory accesses and computation.

Here is a basic run of the test.
<pre>
$ ./runtest.sh 
...
***HALTED***
ran for       16591 cycles
 instructions issued                12350
 instructions retired                10958
strand states:
 RAW conflict                 6898
 wait for dcache/store                29156
 wait for icache                 4204
L1 icache hits                13769 misses                   13
L1 dcache hits                  521 misses                  518
L1 store count                  265
L2 cache hits                  270 misses                  517
</pre>

The test image is 64x64 pixels, so we see that we can blend about one pixel every ~3.8 cycles.  

### Processor Pipeline Utilization

This chart describes pipeline utilization.  23% of cycles have nothing issued because there
are no strands available.  11% of the instructions are issued, but rolled back before they
are retired.  The remaining 66% are retired.

![Instruction Ref](alpha-issue-pie.png)

The next three lines measure the amount of time strands spend in different states.  Note that this is the total across all four strands. This ends up being the average time _each strand_ spends in each state.

![Instruction Ref](alpha-strand-states.png)

The RAW wait occurs when there is a dependency on the result of a long latency instruction (in this case, the multiplications):

<pre>
    dstComponent = dstComponent * oneMinusSrcAlpha
    dstComponent = dstComponent + srcComponent
</pre>

We can see the effect of using multi-threading by rerunning the test with fewer strands:

<table>
<tr><th>Num Strands<th>Total Cycles<th>Instructions Issued<th>Utilization<th>Speedup
<tr><td>1<td>45026<td>12823<td>28.4%<td>
<tr><td>2<td>26359<td>12473<td>47.3%<td>1.7x
<tr><td>4<td>16649<td>12385<td>74.3%<td>2.7x
</table>

The visualizer app (tools/visualizer) gives us a better view of what's happening.  In this diagram, the horizontal axis is time, with each vertical line representing a clock cycle.  The rows represent the four strand running on the core.  

* Red indicates a strand that is waiting either on a L1 cache load miss or on a full store buffer.  
* Yellow marks a strand that is waiting because of a RAW dependency
* Green represents a strand that is ready to issue.  
* Black represents a strand that is waiting for an instruction from the instruction cache

The narrower blue bar at the bottom indicates where instructions from any strand are actually issued.

<pre>
java -jar visualizer.jar ../../tests/alpha_benchmark/statetrace.txt
</pre>

![Instruction Ref](alpha-state-trace.png)

If we look closely, we can see a repeating pattern that represents each iteration through the loop:

![Instruction Ref](alpha-sst-highlight.png)

- The two long red strips represent the two loads (the source and destination pixels) at the top of the loop.  These will always be (compulsory) cache misses because we load an entire cache line into a vector register each time.  
- After the second red strip, we see a strip of two yellow lines.  These represent a RAW wait after the second load.  The strand select stage currently always inserts this delay to cover the latency of the load (two cycles), whether there is a true dependency or not.  
- After this, we see a large green patch interrupted by six sets of three yellow lines.  
  * Each of the yellow strips represents one of the the multiply instructions (two multiplies per component times six components: R, G, B). These have four cycles of latency, so the strand is stalled to avoid RAW dependencies.  Like the load, this occurs whether there is a true dependency or not.
- Near the end of the loop, the black line represents the mispredicted branch.  The processor always predicts branches not taken, so it will always be wrong for this loop.  A mispredicted branch has a two cycle penalty (one comes from the icache, which has a cycle of latency and the second is in the per-strand instruction FIFO).
- In some of the cases, we do see a shorter red strip in the before the end of the loop.  This is a wait on the store buffer.  In most cases, the store buffer will be flushed by the end of the next iteration of the loop, but in the cases that it is not (because of contention for the memory interface), the store will block the strand.

Even though there is a lot of latency for the loads (over 130 cycles), we can see from the blue strip at the bottom that there is usually a strand ready.  The strands are doing a good job of hiding latency from main memory.

There are a few obvious choices for optimization in this example:

 * Detect RAW hazards dynamically for loads and long latency instructions like multiplication.  Currently, delays are always inserted regardless of whether a true dependency exists or not.  This would require more logic, but would allow the programmer or compiler to schedule code to avoid these delays.
 * There are a lot of extra black lines in the middle, which indicate the instruction fetch unit is not doing the best job at keeping the instruction FIFOs full.  It could fetch more than one word at a time, which would allow it to get ahead of instruction issue.
 * Better branch prediction would avoid the gap at the end, but that is arguably very small compared to memory latency.
 * Having more hardware threads available might improve utilization more.

### Memory bus utilization

There are 4096 pixels in the source and destination bitmaps. For each pixel, we must fetch one pixel each from the source and destination and write the result back to the destination.  In the best case, this is 12288 cycles.  The memory bus is capable of transferring one pixel per cycle (32 bits wide).  This means we are utilizing about 78% of the theoretical memory bus bandwidth.

### Effect of strand scheduling policy

By default, the processor picks a new strand each cycle.  However, we can change the policy to switch strands only when a strand is no longer runnable by setting the RUN_UNTIL_BLOCK parameter in strand_select_stage.v. The results are as follows (note that the number of retired instructions may vary a bit because there is a synchronization loop at the end of the program; the number of 'useful' instructions should be the same).

<table>
<tr><th>Policy<th>Total Cycles<th>Instructions Issued<th>Instructions Rolled back
<tr><td>Switch every cycle<td>16591<td>12350<td>1392
<tr><td>Run until block<td>16835<td>12537<td>1592
</table>

There isn't a huge difference in this case; running until a strand is blocked is about 1.5% slower than switching every cycle. The theoretical advantage of switching every cycle is that, when a strand is rolled back, there are often fewer instructions for that strand in the pipeline, thus fewer wasted slots.
