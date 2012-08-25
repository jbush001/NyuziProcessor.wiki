The alpha benchmark (tests/alpha_benchmark) alpha blends a source bitmap.  It uses the vector unit to compute values for 16 pixels at a time and has four hardware threads, which process pixels in an interleaved fashion.  It features a mix of memory accesses and computation.

Here is a basic run of the test.
<pre>
$ ./runtest.sh 
WARNING: testbench/simulator_top.v:169: $readmemh(WORK/alpha.hex): Not enough words in the file for the requested range [0:262143].
***HALTED***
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

The test image is 64x64 pixels, so we see that we can blend about one pixel every 4 cycles.  The 'no issue cycles' count measures the number of cycles where there is no instruction available to be issued because all strands are blocked.  In this case, it shows that the processor is idle about 25% of the cycles, with the remaining 75% of cycles issuing some instruction.

The next three lines measure the amount of time strands spend in different blocked states.  Note that this is the total across all four strands.  So, for examples, strands spent 28315/(16473 * 4) = 43% percent of their time waiting on a dcache miss or because the store buffer is full (we multiply total cycles by four).

![Instruction Ref](strand-states.png)

The RAW wait occurs when there is a dependency on the result of a long latency instruction (in this case, the multiplications):

<pre>
    dstComponent = dstComponent * oneMinusSrcAlpha
    dstComponent = dstComponent + srcComponent
</pre>

