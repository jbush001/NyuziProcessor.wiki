The Nyuzi core is a component for larger SoC designs. The FPGA project is a test environment that includes a VGA controller, memory interface, and some peripherals. 

<center>![FPGA Architecture Diagram](fpga-test-environment/fpga-config.png)</center>

The internal memory bus uses the AMBA AXI protocol. The CPU and VGA controller are AXI masters. There are two AXI slaves, separated by physical addresses: The SDRAM controller and a boot ROM. The CPU starts execution at the beginning of boot ROM region (source code is in software/bootrom). The boot rROM waits for the host computer to load a program over the serial interface into the beginning of SDRAM, then jumps to address 0.

The timings for the SDRAM are hardcoded as synthesis parameters, so configuration is not necessary at boot. The UART format is also hard coded: 115200 baud, 8 data bits, 1 stop bit, no parity. This project utilizes around 70k logic elements for a single core on an Altera Cyclone IV chip. It has a maximum frequency of ~60 Mhz, but everything runs at 50 Mhz.

Physical Address space:
<table>
 <tr><th>Range<th>Address<th>Function
 <tr><td rowspan="6">SDRAM (128M)<td>00000000<td rowspan="2">Free Memory
 <tr><td>001FFFFF
 <tr><td>00200000<td rowspan="2">VGA Frame Buffer
 <tr><td>0032BFFF
 <tr><td>0032C000<td rowspan="2">Free memory
 <tr><td>08000000
 <tr><td rowspan="2">Boot ROM (8k)<td>FFFEE000<td rowspan="2">
 <tr><td>FFFEFFFF
 <tr><td rowspan="17">Device Registers<td>FFFF0000<td>Sets values of red LEDs on board
 <tr><td>FFFF0004<td>Sets values of green LEDs on board
 <tr><td>FFFF0008<td>Sets values of hex digit 0
 <tr><td>FFFF000C<td>Sets values of hex digit 1
 <tr><td>FFFF0010<td>Sets values of hex digit 2
 <tr><td>FFFF0014<td>Sets values of hex digit 3
 <tr><td>FFFF0018<td>Serial Status register: bit 0 is tx ready and bit 1 is rx ready
 <tr><td>FFFF001C<td>Serial RX register
 <tr><td>FFFF0020<td>Serial TX register
 <tr><td>FFFF0024<td><i>unused</i>
 <tr><td>FFFF0028<td>VGA frame buffer base address 
 <tr><td>FFFF002C<td>VGA frame toggle bit: low bit flips every frame
 <tr><td>FFFF0044<td>SD SPI Write Byte
 <tr><td>FFFF0048<td>SD SPI Read Byte
 <tr><td>FFFF004C<td>SD Status (bit 0: ready)     
 <tr><td>FFFF0050<td>SD Control (bit 0: chip select)
 <tr><td>FFFF0054<td>SD Clock Divider
</table>