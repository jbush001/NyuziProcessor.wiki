The Nyuzi core is a component for larger system-on-chip designs and can't do much by itself. To run on FPGA, I've created a reference design with some simple peripherals, including:
- SDRAM controller: Single data rate, 128 MB on the DE2-115 board
- VGA controller: 32 bits per pixel, programmable timing generator
- UART: 921600 baud, 8N1
- PS/2 keyboard controller
- LED/HEX display
- SPI/SDMMC controller

Device registers are described [here](https://github.com/jbush001/NyuziProcessor/blob/master/hardware/README.md#device-registers)

There are two busses internally. A high performance [AMBA AXI](http://www.arm.com/products/system-ip/amba-specifications.php)
bus connects memory peripherals. The CPU and VGA controller are masters. There are two slaves--
The SDRAM controller and a boot ROM--selected by physical address. A custom I/O bus is used for controlling and
configuring peripherals via memory mapped registers.

<center>![FPGA Architecture Diagram](fpga-test-environment/fpga-config.png)</center>

The CPU starts execution at the beginning of boot ROM region (source code is in software/bootrom). The boot ROM waits for the host computer to load a program over the serial interface into the beginning of SDRAM, then jumps to address 0.

The timings for the SDRAM and UART are hardcoded as synthesis parameters, so configuration is not necessary at boot. This project utilizes around 70k logic elements for a single core on an Altera Cyclone IV chip. The core has a maximum frequency of ~60 Mhz, but everything runs at 50 Mhz.

Physical Address space:
<table>
 <tr><th>Range<th>Address
 <tr><td rowspan="2">SDRAM (128M)<td>00000000
 <tr><td>07FFFFFF
 <tr><td rowspan="2">Boot ROM (8k)<td>FFFEE000
 <tr><td>FFFEFFFF
 <tr><td rowspan="2">Device Registers<td>FFFF0000
 <tr><td>FFFFFFFF
</table>