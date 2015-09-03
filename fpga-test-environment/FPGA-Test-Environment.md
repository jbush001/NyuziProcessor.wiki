The Nyuzi core is a component for larger SoC designs. The FPGA project is a test environment that includes a VGA controller, memory interface, and some peripherals. 

<center>![FPGA Architecture Diagram](fpga-test-environment/fpga-config.png)</center>

The internal memory bus uses the AMBA AXI protocol. The CPU and VGA controller are AXI masters. There are two AXI slaves, separated by physical addresses: The SDRAM controller and a boot ROM. The CPU starts execution at the beginning of boot ROM region (source code is in software/bootrom). The boot rROM waits for the host computer to load a program over the serial interface into the beginning of SDRAM, then jumps to address 0.

The timings for the SDRAM are hardcoded as synthesis parameters, so configuration is not necessary at boot. The UART format is also hard coded: 115200 baud, 8 data bits, 1 stop bit, no parity. This project utilizes around 80k logic elements for a single core on an Altera Cyclone IV chip. It has a maximum frequency of ~60 Mhz, but everything runs at 50 Mhz.

Physical Address space:
<table>
 <tr><th>Range<th>Address<th>Function
 <tr><td rowspan="6">SDRAM (128M)<td>00000000<td rowspan="2">Free Memory
 <tr><td>001FFFFF
 <tr><td>00200000<td rowspan="2">VGA Frame Buffer
 <tr><td>0032BFFF
 <tr><td>0032C000<td rowspan="2">Free memory
 <tr><td>07FFFFFF
 <tr><td rowspan="2">Boot ROM (8k)<td>FFFEE000<td rowspan="2">
 <tr><td>FFFEFFFF
 <tr><td rowspan="2">Device Registers<td>FFFF0000<td rowspan="2">
 <tr><td>FFFFFFFF
</table>