A module tracks counts of discrete performance related events.  These are printed to the console when a verilog simulation finishes.  Here is a description of the counters:

<table>
 <tr><th>Counter Name<th>Description
 <tr><td>l2_wait<td>Number of times processor attempts to send a request to the level 2 cache and it isn't ready because its system memory request queue is full or it is processing a restarted request that has just been returned form system memory.
 <tr><td>l2_hit<td>Number of times an level 2 request is made and data is present in the level 2 cache.
 <tr><td>l2_miss<td>Number of times an level 2 request is made and data is absent from the level 2 cache.
 <tr><td>l1d_hit<td>Number of times a load request is made to the level 1 data cache and the data is present.
 <tr><td>l1d_miss<td>Number of times a load request is made to the level 1 data cache and the data is absent.
 <tr><td>l1d_collided_load<td>Number of times a load request is made to the data cache and a load for the data from another strand is already pending.
 <tr><td>l1i_hit<td>Number of times a load request is made to the level 1 instruction cache and the data is present.
 <tr><td>l1i_miss<td>Number of times a load request is made to the level 1 instruction cache and the data is absent.
 <tr><td>l1i_collided_load<td>Number of times a load request is made to the level 1 instruction cache and a load for the data from another strand is already pending.
 <tr><td>store<td>Total number of store instructions executed
 <tr><td>instruction_issue<td>Number of instructions that are sent to decode stage of pipeline.
 <tr><td>instruction_retire<td>Number of instructions that run to completion without being rolled back.
 <tr><td>dram_page_miss<td>Number of times a request is made to SDRAM and the row must be opened.
 <tr><td>dram_page_hit<td>Number of times a request is made to SDRAM and the row is already opened.
 <tr><td>mispredicted_branch<td>Number of times a branch is not properly followed in the instruction fetch stage and the strand must be rolled back restarted from the proper instruction address.
 <tr><td>uncond_branch<td>Number of issued unconditional branch instructions.
 <tr><td>cond_branch_taken<td>Number of conditional branches that are actually taken (regardless of prediction)
 <tr><td>cond_branch_not_taken<td>Number of conditional branches that are not taken (regardless of prediction)
</table>