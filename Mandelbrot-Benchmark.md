The mandelbrot benchmark ([mandelbrot.asm](https://github.com/jbush001/VectorProc/blob/master/benchmarks/mandelbrot/mandelbrot.asm)) computes
the mandelbrot set in a 64 x 64 bitmap.  This test does a lot of computation in a loop, but has performs relatively little memory access.

![Instruction Ref](mandelbrot.png)

Here is a run of the test:

<pre>
***HALTED***
ran for      247321 cycles
 instructions issued               187097
 instructions retired               186630
strand states:
 RAW conflict               263713
 wait for dcache/store                 6654
 wait for icache               288239
L1 icache hits               241603 misses                   11
L1 dcache hits                   33 misses                   16
L1 store count                  257
L2 cache hits                   11 misses                  258
</pre>

The overall pipeline breakdown utilization is not very surprising: the pipeline is idle for about 25% of cycles.  Instructions are issued for the remaining ~75%.  The number of rolled back instructions is relatively small.

Here is a chart of the average time for each strand in a state:

![Instruction Ref](mandelbrot-strand-states.png)

The RAW conflict state isn't surprising given the number of floating point operations.  Each strand does spend almost 30% of its time waiting for the icache.  This happens after the mispredicted loop branch: there is a 2 cycle penalty where the instruction FIFO need to be refilled.

State trace:

![Instruction Ref](mandelbrot-state-trace.png)

