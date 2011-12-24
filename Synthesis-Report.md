Synthesized core.v for the Cyclone III EP3C120 FPGA, which comes on a relatively inexpensive eval board:[http://www.altera.com/products/devkits/altera/kit-cyc3.html].  This included 8k L1 instruction and data caches, as well as core pipeline with all 16 vector lanes.  I did disable the partially complete reciprocal ROM, which was fairly large (larger than it would be in the final design).  It did fail because of the number of pins for the L2 interface, but fit in all other dimensions pretty comfortably. 

    Fitter Status : Failed - Sat Dec 24 13:33:29 2011
    Quartus II Version : 11.0 Build 208 07/03/2011 SP 1 SJ Web Edition
    Revision Name : fpga_target
    Top-level Entity Name : core
    Family : Cyclone III
    Device : EP3C120F484C7
    Timing Models : Final
    Total logic elements : 63,501 / 119,088 ( 53 % )
    Total combinational functions : 57,457 / 119,088 ( 48 % )
    Dedicated logic registers : 12,520 / 119,088 ( 11 % )
    Total registers : 12520
    Total pins : 1,686 / 284 ( 594 % )
    Total virtual pins : 0
    Total memory bits : 172,119 / 3,981,312 ( 4 % )
    Embedded Multiplier 9-bit elements : 128 / 576 ( 22 % )
    Total PLLs : 0 / 4 ( 0 % )


