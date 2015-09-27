The Nyuzi core is a component for larger system-on-chip designs and can't do much by itself. To run on FPGA, I've created a reference design with some simple peripherals, including:
- SDRAM controller, single data rate (128 MB on the DE2-115 board)
- VGA controller, 640x480@60hz, 32 bits per pixel
- UART (921600 baud, 8 data bits, no parity, 1 stop bit)
- PS/2 keyboard controller
- LED/HEX display
- SDMMC controller (not yet functional)

Device registers are described [here](https://github.com/jbush001/NyuziProcessor/blob/master/hardware/README.md#device-registers)

The internal memory bus uses the AMBA AXI protocol. The CPU and VGA controller are AXI masters. There are two AXI slaves, separated by physical addresses: The SDRAM controller and a boot ROM.

<center>![FPGA Architecture Diagram](fpga-test-environment/fpga-config.png)</center>

The CPU starts execution at the beginning of boot ROM region (source code is in software/bootrom). The boot ROM waits for the host computer to load a program over the serial interface into the beginning of SDRAM, then jumps to address 0.

The timings for the SDRAM and UART are hardcoded as synthesis parameters, so configuration is not necessary at boot. This project utilizes around 70k logic elements for a single core on an Altera Cyclone IV chip. It has a maximum frequency of ~60 Mhz, but everything runs at 50 Mhz.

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