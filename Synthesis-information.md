_The current design has not been proven to work on an FPGA yet, but it does successfully synthesize. These figures give some rough information_.

## Cyclone IV
commit b38705f8c6efb67.

### FPGA Resource Usage
<table>
 <tr><th>Resource<th>Usage
 <tr><td>Estimated Total logic elements<td>71,600
 <tr><td>&nbsp;&nbsp;-- Total combinational functions<td>64,784
 <tr><td>&nbsp;&nbsp;-- Dedicated logic registers<td>19,220
 <tr><td>Total registers<td>19,220
 <tr><td>Total memory bits<td>1,558,547
 <tr><td>Embedded Multiplier 9-bit elements<td>128 
</table>

### Resource usage by component

<table>
 <tr><th>Component<th>Combinationals<th>Registers<th>Memory Bits
 <tr><td>core<td>59,149<td>13,869<td>280,195
 <tr><td>&nbsp;dcache<td>407<td>723<td>68,448
 <tr><td>&nbsp;icache<td>386<td>183<td>68,448
 <tr><td>&nbsp;execute_stage<td>43,485<td>6,607<td>0
 <tr><td>&nbsp;&nbsp;multi_cycle_vector_alu<td>15,442<td>5336<td>0
 <tr><td>&nbsp;&nbsp;single_cycle_vector_alu<td>11,486<td>0<td>0
 <tr><td>l2_cache<td>5,434<td>5,287<td>557,456
</table>

### Estimated clock speed

1200 mV, Slow model
<table>
 <tr><th>Temp<th>Fmax 
 <tr><td>85C<td>38.28 Mhz
 <tr><td>0C<td>41.67 MHz
</table>

### Critical Path

core:core|pipeline:pipeline|memory_access_stage:memory_access_stage|ma_writeback_reg to core:core|pipeline:pipeline|execute_stage:execute_stage|ex_result

## Virtex-5

As of commit 153d4b05df566ae8d75

<table>
 <tr><td>Number of Slice Registers<td>26848
 <tr><td>Number of Slice LUTs<td>108766
 <tr><td>Number of fully used LUT-FF pairs<td>18654
 <tr><td>Number of Block RAM/FIFO<td>17
 <tr><td>Number of BUFG/BUFGCTRLs<td>3
</table>