JTAG support is currently experimental and a work in progress.

This supports a few instructions:

| Code | Name | Description |
| ---- | ---- | ---- |
| 0000 | IDCODE | Returns 32-bit ID for this device (standard JTAG command) |
| 0011 | CONTROL | Control word for JTAG operation (see below) |
| 0100 | INJECT_INST | the 32-bit data register value will be sent into the pipeline as an instruction, running on the thread and core indicated in the control register. |
| 0101 | READ_DATA | Any value that software writes to the "JTAG data" control register will be scanned out here. |
| 0110 | WRITE_DATA | Any value scanned into this data register can be read by software in the JTAG data control register. |
| 1111 | BYPASS | Standard JTAG instruction. One bit data register |

The control register consists of the following fields:

<table>
<tr><td>6<td>5<td>5<td>3<td>2<td>1<td>0</tr>
<tr><td colspan="4"><center>core</center></td><td colspan="2"><center>thread</center></td><td><center>halt</center></td>
</table>

The **core** and **thread** fields control which thread the INJECT_INST will execute
in the context of.
When the **halt** field is 1, the processor will stop fetching instructions. This must
be true to execute the INJECT_INST instruction.
  
These instructions are sufficient to inspect processor state. Here are a few examples of how they can be used:

### Read Register

To read a register (assuming processor is already halted), first transfer
it to the control register, then read out:

```
INST_INJECT_INST  0xac0000d2  (getcr s6, 18)
INST_READ_DATA <data value>
```

### Write Register:

```
INST_WRITE_DATA <data value>
INST_INJECT_INST 0x8c0000f2  (setcr s7, 18)
```

The next instructions require scratchpad registers, which can be stored on the host
using the read register operation, then restored before resuming the program with
the write register operation.

### Read Memory

```
INST_WRITE_DATA <address>
INST_INJECT_INST   getcr s0, 18
INST_INJECT_INST   load_32 s0, (s0)
INST_INJECT_INST   setcr s0, 18
INST_READ_DATA
```

### Write Memory

```
INST_WRITE_DATA <address>
INST_INJECT_INST  getcr s0, 18
INST_WRITE_DATA  <data>
INST_INJECT_INST  getcr s1, 18
INST_INJECT_INST  store_32 s1, (s0)
```

### Read program counter
The program counter is not directly accessible as a register, but can be read
by using a call instruction. This will clobber the ra register, so that must 
have already been saved on the host:

```
INST_INJECT_INST call 0        (will stay on same instruction)
INST_INJECT_INST getcr ra, 18
INST_READ_DATA
```

### Write program counter

```
INST_WRITE_DATA <dest addr>
INST_INJECT_INST getcr s0, 18
INST_INJECT_INST b s0
```

# Limitations
 - If an instruction has to be rolled back (for example, cache miss), this
   has no way of automatically restarting it.
 - If the instruction queue is full when this attempts to send it, the 
   instruction will be lost.
 - When the halt signal is asserted, the processor will stop fetching new
   instructions, but any instructions already in the pipeline or in instruction
   queues will complete over subsequent cycles.
 - There's no way to immediately halt and trap when an exception occurs.
 - There's no provision for single stepping.
 - This can't execute in "monitor mode," as the processor must be halted for it
   to work.

# Alternative approaches
 - Instrumenting register file and caches with bypasses that allow direct
   manipulation.
 - Creating a small RAM that can be selectively enabled and loaded by JTAG,
   and adding special interrupts to jump to it.