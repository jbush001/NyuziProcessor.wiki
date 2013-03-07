The current implementation supports two basic forms of branch prediction:
 * Predict Never: Branches are never predicted taken (even unconditional branches). The next instruction is always prefetched from PC+4.
 * Static Prediction: Unconditional branches are predicted taken.  Conditional branches are predicted taken if they are backward, not taken if they are forward. This is optimized for loops. The next instruction is prefetched from the branch target if the branch is taken, from PC+4 if not.

The preprocessor define DISABLE_BRANCH_PREDICTION in instruction_fetch_stage.v will select 'Predict Never' if set, otherwise static prediction by default.

The following is a run of the copy benchmark (benchmarks/copy), which does a bytewise copy of 2k of data from one memory area to another. One variant copies the entire area with a single hardware thread (strand).  The second breaks the area into four equal sized chunks and uses one of the hardware strands for each. Using multiple threads will outperform a single thread because they help hardware memory latency (this is discussed in more depth in the analysis of [[Alpha Blend Benchmark]])

![branch prediction](branch-prediction-perf.png)

_(Note that the version with branch prediction takes slightly longer when multiple strands are enabled.  This is because the strands busy wait at the end of the copy, and the strands that finish first steal more cycles from the remaining strands that are doing actual work. For the most part, the total performance is roughly equivalent)_

Branch prediction doesn't make a large improvement when multiple strands are in use. There are two reasons for this:
 * There is a two cycle restart penalty for a mis-predicted branch. With a single strand, no instruction can be issued during this time and the execution units will be idle. When there are multiple threads, another thread is usually ready to issue during the reload.
 * Because an instruction from a different thread is usually issued each cycle, there usually aren't instructions that need to be squashed in the multi-threaded case.

We can see that by looking at the number of squashed instructions in each scenario:

![branch prediction](branch-prediction-squash.png)

It should be noted that the number of mispredicted branches are roughly the same whether one or four threads are used, so the difference in performance is solely the cost of a mispredicted branch:

Mispredicted Branches:
<table>
 <tr><th><th>Predict Never<th>Static Prediction
 <tr><th>1 thread<td>2048<td>1
 <tr><th>4 threads<td>2155<td>9
</table>

The main loop contains six instructions:

<pre>
loop:   temp = mem_b[source]
        mem_b[dest] = temp
        source = source + 1
        dest = dest + 1
        count = count - 1
        if count goto loop
</pre>

This diagram captures the ID of the strand in the decode and execute stages (which were outputted into a CSV file with $display), with the horizontal axis representing time. Note that this shows the case where we get a cache hit.  Misses will occur periodically as we hit new cache lines.

![branch prediction](branch-predict-trace.png)

Three different scenarios are shown here. The black rectangle shows a single iteration through the copy loop.  

- The topmost trace shows a single threaded copy with 'predict never' (ie no branch prediction).  The x in this case shows where an instruction is squashed. There is a gap after this where the pipeline must wait for the instruction FIFO to refill after this (note that the first gap you see is the RAW wait after the load)
- The middle trace shows the single threaded copy with static prediction. There is no longer a gap after the branch, since it is predicted correctly. The time per loop iteration has been reduced by 3 cycles, a savings of 21%. 
- The bottom trace shows the multi-threaded scenario.  In this case, the pipeline is always busy because the strands are taking turns. It's interesting to note that it takes over twice as long for each single strand to complete the loop (latency has increased), but it copies four times as much data per loop iteration as the single threaded case (throughput has also increased)

There are still some scenarios where static branch prediction can improve performance by keeping more ready threads available to cover latency from other sources. However, this analysis suggests that investment in more sophisticated forms of branch prediction (for example, maintaining a history of branches) will not net much improvement.