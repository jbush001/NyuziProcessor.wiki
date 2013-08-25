There are four basic environments in which programs targeting this instruction set can be run (all times measured on 2.3 Ghz Intel Core i5 laptop)

<table>
  <tr><th>Environment<th>Effective Clock Speed<th>Accuracy<th>Inspectability
  <tr><td>C Instruction Set Simulator<td>35 Mhz<td>Low (instruction accurate, not cycle accurate)<td>Medium (register transfers per instruction)
  <tr><td>FPGA<td>25 Mhz<td>High (synthesized)<td>Low
  <tr><td>Verilator<td>78 kHz<td>Medium (2-state, cycle accurate System C)<td>High (full waveform dump)
  <tr><td>Icarus Verilog<td>408 hz<td>High (4-state, event driven, sub cycle accurate)<td>High (full waveform dump)
</table>