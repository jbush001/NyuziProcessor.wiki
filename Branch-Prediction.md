The current implementation supports two basic forms of branch prediction:
 * Predict Never: Branches are never predicted taken (even unconditional branches). The next instruction is always prefetched from PC+4.
 * Static Prediction: Unconditional branches are predicted taken.  Conditional branches are predicted taken if they are backward, not taken if they are forward. This is optimized for loops. The next instruction is prefetched from the branch target if the branch is taken, from PC+4 if not.
  
The preprocessor define DISABLE_BRANCH_PREDICTION in instruction_fetch_stage.v will select 'Predict Never' if set, otherwise static prediction by default.

The following is a run of the copy benchmark (benchmarks/copy), which copies 2k of data from one memory area to another, with various options:

![branch prediction](branch-prediction-perf.png)

_Note that the version with branch prediction takes slightly longer when multiple strands are enabled.  This is because the strands busy wait at the end of the copy, and the strands that finish first steal more cycles from the remaining strands that are doing actual work. For the most part, the total performance is roughly equivalent_

Branch prediction makes a much smaller difference when multiple strands are in use.
There are two reasons for this:
 * There is a two cycle restart penalty for a mis-predicted branch. When there are multiple threads, another thread is usually ready to issue during the reload.
 * Because a new thread is usually issued each cycle, there usually aren't instructions that need to be squashed in the multi-threaded case.

We can see that by looking at the number of squashed instructions in each scenario:

![branch prediction](branch-prediction-squash.png)

It should be noted that the number of mispredicted branches are roughly the same whether one or four threads are used, so the difference in performance is solely the cost of a mispredicted branch:

Mispredicted Branches:
<table>
 <tr><th><th>Predict Never<th>Static Prediction
 <tr><th>1 strand<td>2150<td>9
 <tr><th>4 strands<td>2048<td>1
</table>
