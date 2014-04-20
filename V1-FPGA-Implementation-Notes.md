The GPGPU module is designed as an IP core that can be integrated into a larger SoC design. The FPGA project creates a simple test environment that includes a VGA controller and memory interface. The AMBA AXI bus protocol is used to connect functional units.

_It should be noted that this is not exemplary code for an AXI interconnect, and is really just hacked together to be able to display rendered content on the screen. Specifically, there are hacks throughout to guarantee prioritization for the VGA controller, since memory bandwidth is somewhat tight overall._

Here is a block diagram:

![FPGA Config](v1-fpga-config.png)

There are two clock domains.  The core clock domain runs at 25 Mhz, because the core has an Fmax of ~30 Mhz.  The memory clock domain runs at 50 Mhz to ensure there is enough memory bandwidth to service the display contoller.
Both the CPU and VGA controller are AXI masters.  The VGA controller has priority to ensure it doesn't underrun. There are two AXI slaves: The SDRAM controller and an internal SRAM that can be loaded over JTAG (using Altera's virtual JTAG via their USBBlaster interface).  The processor boots out of this SRAM.

Physical Address space:
<table>
 <tr><th>Range<th>Address<th>Function
 <tr><td rowspan="2">Internal SRAM (8k)<td>00000000<td rowspan="2">Code loaded here by JTAG loader.
 <tr><td>00001FFF
 <tr><td rowspan="4">SDRAM (128M)<td>10000000<td rowspan="2">VGA Frame Buffer
 <tr><td>1012BFFF
 <tr><td>1012C000<td rowspan="2">Free memory
 <tr><td>18000000
 <tr><td rowspan="10">Device Registers<td>FFFF0000<td>Sets values of red LEDs on board
 <tr><td>FFFF0004<td>Sets values of green LEDs on board
 <tr><td>FFFF0008<td>Sets values of hex digit 0
 <tr><td>FFFF000C<td>Sets values of hex digit 1
 <tr><td>FFFF0010<td>Sets values of hex digit 2
 <tr><td>FFFF0014<td>Sets values of hex digit 3
 <tr><td>FFFF0018<td>Serial Status register: bit 0 is tx ready and bit 1 is rx ready
 <tr><td>FFFF001C<td>Serial RX register
 <tr><td>FFFF0020<td>Serial TX register
 <tr><td>FFFF0024<td>Timer: number of clock cycles since reset
</table>