The dot product benchmark ([dot_product.asm](https://github.com/jbush001/VectorProc/blob/master/benchmarks/dot_product/dot_product.asm)) computes the dot product of an array of vectors with a fixed vector.  It uses a simple formula:

<pre>
    dotProduct = (dX ** 2 + dY ** 2 + dZ ** 2)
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

At the start of execution, we take some long cache misses on all threads.

![Instruction Ref](dot-state-trace1.png)

Once the threads get into their main loops, they have a more interesting staggered pattern, most likely waiting on the store buffer for each lane to be written back to the L2 cache:

![Instruction Ref](dot-state-trace2.png)

