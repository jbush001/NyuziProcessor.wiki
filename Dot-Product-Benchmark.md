The dot product benchmark ([dot_product.asm](https://github.com/jbush001/VectorProc/blob/master/benchmarks/dot_product/dot_product.asm)) computes the dot product of an array of vectors with a fixed vector.  It uses a simple formula:

<pre>
    d . u = dX * uX + dY * uY + dZ * uZ
</pre>

This test exercises accessing an array of structures (AOS), as well as floating point math.

<pre>
***HALTED***
ran for        2401 cycles
 instructions issued                 1991
 instructions retired                 1443
strand states:
 RAW conflict                  541
 wait for dcache/store                 2941
 wait for icache                  829
L1 icache hits                 1186 misses                    9
L1 dcache hits                  789 misses                   28
L1 store count                  265
L2 cache hits                  271 misses                   22
</pre>

256 dot products are performed, takes ~9.3 cycles per vector.  

### Pipeline utilization

In this case, almost a quarter of the instructions are rolled back.  Part of this is probably due to the way strided stores work (every lane takes a rollback because the store buffer is full).

![Instruction Ref](dot-issue-pie.png)

### Strand state breakdown
![Instruction Ref](dot-strand-states.png)


### State trace

In this diagram, the horizontal axis is time, with each vertical line representing a clock cycle.  The rows represent the four strand running on the core.  

* Red indicates a strand that is waiting either on a L1 cache load miss or on a full store buffer.  
* Yellow marks a strand that is waiting because of a RAW dependency
* Green represents a strand that is ready to issue.  
* Black represents a strand that is waiting for an instruction from the instruction cache

The narrower blue bar at the bottom indicates where instructions from any strand are actually issued.

At the start of execution, we take some long cache misses on all threads.

![Instruction Ref](dot-state-trace1.png)

Once the threads get into their main loops, they have a more interesting staggered pattern.  The greens sections represent the (cache hit) loads of values into lanes.  There are 16 cycles per vector load.  These also represent issue of floating point instructions.  The yellow strips are RAW waits for the floating point operations.  The red strips are areas where the strand is waiting on the store buffer for each lane to be written back to the L2 cache:

![Instruction Ref](dot-state-trace2.png)

The largest bottleneck in this example seems to be that strided stores take a rollback per lane (this causes a lot of instructions to be rolled back).  There are a few potential approaches that could be considered:

 * Adding write combining into store buffer would reduce the number of rollbacks by 4 in this example.
 * A deeper store buffer may also reduce rollbacks.
 * The strand select unit could delay the strided stores to give the store buffer time to empty.

Note that strands are being suspended for RAW waits quite a bit.  The code could be structured to avoid true RAW dependencies by grouping the multiplies first, but the processor cannot currently take advantage because it doesn't detect dependencies dynamically.  However, in this example, that optimization would not make a big difference because the pipeline is generally able to issue around those, as seen in the second trace.

### Effect of strand scheduling policy

By default, the processor picks a new strand each cycle. However, we can change the policy to switch strands only when a strand is no longer runnable by setting the RUN_UNTIL_BLOCK parameter in strand_select_stage.v. The results are as follows (note that the number of retired instructions may vary a bit because there is a synchronization loop at the end of the program; the number of 'useful' instructions should be the same).

<table>
<tr><th>Policy<th>Total Cycles<th>Instructions Issued<th>Instructions Rolled back
<tr><td>Switch every cycle<td>2401<td>1991<td>548
<tr><td>Run until block<td>2809<td>2454<td>1026
</table>

In this case, the test is about 17% slower if we run until blocking. Almost twice as many instructions are rolled back. Since this test tends to take a lot of rollbacks in general, having instructions from more strands active in the pipeline reduces the number of invalidated instructions.