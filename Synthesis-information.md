_The current design has not been proven to work on an FPGA yet, but it does successfully synthesize. These figures give some rough information_.

Here is the output of synthesizing the design in Quartus for the Cyclone IV FPGA family, as of commit b1fd6cfc8aca2d6881.

### FPGA Resource Usage
<table>
 <tr><th>Resource<th>Usage
 <tr><td>Estimated Total logic elements<td>86,112
 <tr><td>Total combinational functions<td>69,892
 <tr><td>Logic element usage by number of LUT inputs<td>
 <tr><td>&nbsp;&nbsp;-- 4 input functions<td>44,395
 <tr><td>&nbsp;&nbsp;-- 3 input functions<td>19,804
 <tr><td>&nbsp;&nbsp;-- &lt;=2 input functions<td>5,693
 <tr><td>Logic elements by mode<td>
 <tr><td>&nbsp;&nbsp;-- normal mode<td>63,823
 <tr><td>&nbsp;&nbsp;-- arithmetic mode<td> 6,069
 <tr><td>Total registers<td>30,142
 <tr><td>&nbsp;&nbsp;-- Dedicated logic registers<td>30,142
 <tr><td>Total memory bits<td>1,548,819
 <tr><td>Embedded Multiplier 9-bit elements<td>128 
 <tr><td>Maximum fan-out node<td>clk
 <tr><td>Maximum fan-out<td>37,475
 <tr><td>Total fan-out<td>434,006
 <tr><td>Average fan-out<td>4.04
</table>

### Resource usage by component

<table>
 <tr><th>Component<th>Combinationals<th>Registers<th>Memory Bits
 <tr><td>core<td>58525<td>14140<td>279571
 <tr><td>&nbsp;dcache<td>543<td>276<td>68352
 <tr><td>&nbsp;icache<td>511<td>269<td>68352
 <tr><td>&nbsp;execute_stage<td>43271<td>6601<td>0
 <tr><td>&nbsp;&nbsp;multi_cycle_vector_alu<td>15199<td>5336<td>0
 <tr><td>&nbsp;&nbsp;single_cycle_vector_alu<td>11706<td>0<td>0
 <tr><td>l2_cache<td>11209<td>15949<td>548352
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