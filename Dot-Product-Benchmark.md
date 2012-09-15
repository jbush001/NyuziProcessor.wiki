The dot product benchmark ([dot_product.asm](https://github.com/jbush001/VectorProc/blob/master/benchmarks/dot_product/dot_product.asm)) computes the dot product of an array of vectors with a fixed vector.  It uses a simple formula:

<pre>
    d . u = dX * uX + dY * uY + dZ * uZ
</pre>

This test exercises accessing an array of structures (AOS), as well as floating point math.

<pre>
***HALTED***
ran for       17984 cycles
 instructions issued                15508
 instructions retired                 9918
strand states:
 RAW conflict                 3338
 wait for dcache/store                33211
 wait for icache                 1491
L1 icache hits                 7902 misses                    9
L1 dcache hits                 6163 misses                  549
L1 store count                 2055
L2 cache hits                 2060 misses                  521
</pre>

2048 dot products are performed, takes an average of ~8.8 cycles per dot product.  

### Pipeline utilization

In this case, around 30% of the instructions are rolled back. A bit part of this is probably due to the way strided stores work (every lane takes a rollback because the store buffer is full).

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

![Instruction Ref](dot-state-trace.png)

The longer red bars represent the load misses and the shorter red bars are waits on the 
store buffer, which occur for every lane.  This is a design issue.
There are a few potential approaches that could be considered to improve this:

 * Adding write combining into store buffer would reduce the number of rollbacks by 4 in this example.
 * A deeper store buffer may also reduce rollbacks.
 * The strand select unit could delay the strided stores to give the store buffer time to empty.

Note that strands are being suspended for RAW waits quite a bit.  The code could be structured to avoid true RAW dependencies by grouping the multiplies first, but the processor cannot currently take advantage because it doesn't detect dependencies dynamically.  However, in this example, that optimization would not make a big difference because the pipeline is generally able to issue around those, as seen in the second trace.

### Effect of strand scheduling policy

By default, the processor picks a new strand each cycle.  However, we can change the policy to switch strands only when a strand is no longer runnable by setting the RUN_UNTIL_BLOCK parameter in strand_select_stage.v. The results are as follows (note that the number of retired instructions may vary a bit because there is a synchronization loop at the end of the program; the number of 'useful' instructions should be the same).

<table>
<tr><th>Policy<th>Total Cycles<th>Instructions Issued<th>Instructions Rolled back
<tr><td>Switch every cycle<td>17984<td>15508<td>5590
<tr><td>Run until block<td>21943<td>19323<td>9489
</table>

Switching every cycle helps minimize the effect of rollbacks: running a strand
until it blocks makes it run about 22% slower and it ends up rolling back twice
as many instructions.
