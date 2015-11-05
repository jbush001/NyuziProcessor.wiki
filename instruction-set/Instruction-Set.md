# Introduction
This processor uses a custom instruction set. It is a load/store architecture: arithmetic operations only use register operands and separate instructions transfer values between memory and registers. It has 30 general purpose scalar registers, and 32 vector registers, each with 16 lanes. Each vector lane or scalar register can store either single precision floating point value or a 32-bit integer. Two scalar registers are reserved:

* Register 30 (ra) stores the return address when a function call is made. 
* Register 31 (pc) represents the current program counter and is used for PC relative addressing.  It will also causes a branch when used as a destination of an instruction.

Instructions are 32-bit fixed length and must be 32-bit aligned. 

# Register Arithmetic

Arithmetic operations specify a destination register and one or two source registers.  For example, to add scalar register 2 to scalar register 3 and store the result in register 1:

```asm
add_i s1, s2, s3
```

Vector operations are applied separately to each of the 16 lanes. When the 'v' prefix is used for registers, the assembler will produce a vector instruction. This adds vector register 2 to 3 and puts the result in register 1:

```asm  
add_i v1, v2, v3
```

A vector operation may also use a scalar register for the second operand. The scalar value is duplicated to all 16 lanes. 

```asm  
add_i v4, v5, s2
```

A small constant can be directly encoded in the instruction as the second operand for integer operations:

```asm
add_i s1, s2, 27
add_i v1, v2, 13
```

A mask register may be specified to control which lanes a vector operation updates. The mask register is specified as the second parameter. Scalar registers are used as mask sources.

```asm
add_i_mask v1, s2, v2, v3
```

Each bit in the low 16 bits of the mask valid corresponds to one lane in the vector register. A one bit in the mask causes the result to be written to the corresponding lane in the destination register.  A zero bit causes it not to be written: the register lane retains the value it had before the operation was performed.  

For example:

![Predication](instruction-set/predication.png)

Comparison results are stored in scalar registers. This is also true for vector comparisons, where each bit in the destination corresponds to one lane.  For example:

```asm
cmpgt_i s1, v1, v2
```

The results of comparisons can be used as masks, which allows SPMD (single program, multiple data) parallel execution of computation kernels.  For example, say we have the following high level construct:

```c
if (a > b)
   b = a * 2
else
   a = b * 2 
```

If we want to run 16 instances of this in parallel (with each lane of the vector register representing a single instance of the program), we can do the following:

```asm
cmpgt_i    s1, v1, v2     # s1 stores the result of the comparision v1 > v2
mul_i_mask v3, s1, v2, 2  # The first part of if clause: only cases where compare is true
xor        s1, s1, -1     # Invert comparison
mul_i_mask v2, s1, v3, 2  # Else clause
```

This runs both clauses of the if construct, using masks to selectively apply the results.  Conditionals can be nested by using multiple mask registers.

## Register/Register Encoding

![Instruction Ref](instruction-set/fmta.png)
* __fmt__ - Describes operand types and mask usage:

   |Value|dest|src1|src2|Masked|
   |-----|-----|-----|-----|-----|-----|
   | 000 | Scalar | Scalar | Scalar | N |
   | 001 | Vector | Vector | Scalar | N |
   | 010 | Vector | Vector | Scalar | Y |
   | 100 | Vector | Vector | Vector | N |
   | 101 | Vector | Vector | Vector | Y |

* __mask__ - When the `fmt` field indicates a mask is present, a value is fetched from the register indexed by this field. The low 16 bits of the register define which lanes the operation is written back for.  If the bit is set, the result is written.  If not, the previous value of the register remains.  Comparison instructions do not support a mask register.
* __dest__ - The result of the operation is stored in this register. The type (vector or scalar) is determined by the `fmt` field and is the same as `op1` type except for comparison instructions.  Comparisons  have a scalar destination, regardless of the source operand types. When a vector comparison is performed, each bit in the result register corresponds to a lane of the vector registers.   
* __src1__ -  A value is fetched from the register indexed by this field and be used as the first source operand.  The `fmt` field indicates whether this is a vector or scalar register.
* __src2__ - A value is fetched from the register indexed by this field and used as the second source operand.  If this is a binary operation (single operand), `src2` is used to select the value.  This can encode a binary op with a scalar operand and a vector destination.

* __opcode__ - Describes which operation to perform

   | Opcode | Mnemonic | Description |
   | ----- | -----| ------------------------------|
   | 000000 | or | Bitwise Logical Or |
   | 000001 | and | Bitwise logical And |
   | 000011 | xor | Bitwise logical exclusive or |
   | 000101 | add_i | Integer addition |
   | 000110 | sub_i | Integer subtraction |
   | 000111 | mull_i | Low 32 bits of integer multiplication |
   | 001000 | mulh_u | Upper 32 bits of unsigned integer multiplication |
   | 001001 | ashr| Shift right (signed)<sup>1</sup> |
   | 001010 | shr | Shift right (unsigned)<sup>1</sup> |
   | 001011 | shl | Shift left<sup>1</sup> |
   | 001100 | clz | Count leading zeroes<sup>2</sup> |
   | 001101 | shuffle | Shuffle vector elements.  The second argument is a vector where each lane is an index into the first vector. |
   | 001110 | ctz | Count trailing zeroes<sup>2</sup>  |
   | 001111 | move | Copy.  Uses op2 as the result.  Can be used for immediate or register transfers. |
   | 010000 | cmpeq_i | Is equal |
   | 010001 | cmpne_i | Not equal |
   | 010010 | cmpgt_i | Integer greater (signed) |
   | 010011 | cmpge_i | Integer greater or equal (signed) |
   | 010100 | cmplt_i | Integer less than (signed) |
   | 010101 | cmple_i | Integer less than or equal (signed) |
   | 010110 | cmpgt_u | Integer greater |
   | 010111 | cmpge_u | Integer greater or equal |
   | 011000 | cmplt_u | Integer less than |
   | 011001 | cmple_u | Integer less than or equal |
   | 011010 | getlane | Copy vector lane into scalar register |
   | 011011 | ftoi | Convert floating point value to integer |
   | 011100 | reciprocal | Ra ~= 1.0 / rB.  Floating point reciprocal estimate with 6 bits of precision. |
   | 011101 | sext8 | Sign extend an 8 bit value to 32 bits |
   | 011110 | sext16 | Sign extend a 16 bit value to 32 bits |
   | 011111 | mulh_i | Upper 32 bits of integer multiplication, sign extended values  |
   | 100000 | add_f | Floating point add<sup>3</sup> |
   | 100001 | sub_f | Floating point subtract<sup>3</sup> |
   | 100010 | mul_f | Floating point multiply<sup>3</sup> |
   | 101010 | itof | Convert integer to floating point.  The integer is treated as signed.  |
   | 101100 | cmpgt_f  |  Floating point greater than<sup>4</sup> 
   | 101101 | cmpge_f |  Floating point greater or equal<sup>4</sup>
   | 101110 | cmplt_f |  Floating point less than<sup>4</sup>
   | 101111 | cmple_f |  Floating point less than or equal<sup>4</sup>
   | 110000 | cmpeq_f |  Floating point equal<sup>4</sup>
   | 110001 | cmpne_f |  Floating point not equal<sup>4</sup>

<sup>1</sup>Only the low 5 bits of the shift amount are used. If the shift amount exceeds 31, it will wrap.<br>
<sup>2</sup>If the the parameter is zero, this returns 32.<br>
<sup>3</sup>Floating point operations are hard coded to use round towards nearest, tie to even<br>
<sup>4</sup>Floating point comparisons return false if either operand is NaN.

## Immediate Encoding

![Instruction Ref](instruction-set/fmtb.png)

* __fmt__ - describes operand types:

   | Value | dest | src1 | Masked |
   | ---- | ---- | ---- | ---- |
   | 000 | Scalar | Scalar | N |
   | 001 | Vector | Vector | N |
   | 010 | Vector | Vector | Y |
   | 100 | Vector | Scalar | N |
   | 101 | Vector | Scalar | Y |

* __mask__, __dest__, __src1__ - Same as register arithmetic, described above
* __imm__ -  Immediate operand.  This value is signed extended to a full 32 bits and used as the second operand. If this instruction does not have a mask, the second format is used which has a larger immediate field.
* __opcode__ - Immediate instructions share the same opcode as register arithmetic instructions, but only the low 5 bits are used.

# Memory access

Memory accesses use little-endian byte order. Scalar memory operations can access 8, 16, or 32 bit values, which must be aligned on their size. Values smaller than 32 bits can be optionally sign extended on load. The u suffix in a load instruction smaller than 32 bits specifies the value is unsigned and should not be sign extended. 's' sign extends the value.

The basic form of memory access instructions take a base register and an optional offset.  The syntax looks like this:

```
load_32 s1, (s2)  # load the value from address s2 into s1
load_32 s1, 12(s2) # load the value from address s2 + 12 into s1
```

If a label symbol is specified as the second parameter, the assembler will automatically convert it into a PC relative load. This is convenient for loading constants:

```
load_32 s1, my_constant_value
...
my_constant_value: .long 0x12345678
```

The load is converted to:

```
load_32 s1, <my_constant_value - current_location + 4>(pc)
```

There is also a pseudo instruction to find the address of a label:

```
lea s0, my_label
```

This is converted to an add with the PC as the first operand and a constant of the difference between the label address and the current location as the second.

Memory accesses in the address range 0xffff0000 to 0xffffffff perform memory mapped device IO. These must be 32-bit scalar load/stores, aligned on a 32-bit boundary as normal loads.

There are two vector addressing modes. A block load uses a scalar base pointer and loads 16 contiguous 32-bit values. An optional offset is added to the base pointer. The address must be aligned on a multiple of the vector size (64 bytes). For example:

```asm   
load_v v1, 4(s6)
```

Which is equivalent to the following pseudocode:

```c
for lane = 15 to 0
    if mask[lane] or instruction not masked
        dest[lane] = memory[pointerReg + (15 - lane) * 4 + immediate offset]
```

A scatter/gather memory access uses each lane of a source vector as a pointer for the same lane in the src/dest register. An immediate offset may be added to each one. Values smaller than 32 bits cannot be loaded into vector lanes. A mask may be specified. 

```asm
load_gath v1, 12(v2)
```

Which is equivalent to:

```c   
for lane = 15 to 0
    if mask[lane] or instruction not masked
         dest[lane] = memory[pointerReg[lane] + immediate offset]
```

Synchronized load/store instructions support multi-processor synchronization (these are sometimes referred to as load linked/store conditional in other architectures). They can be used to implement atomic arithmetic operations and spinlocks. When a synchronized load is performed, the L2 cache records the address of the load. A subsequent synchronized store checks if cache line has been written to by any other threads since the load instruction.  If it has, the store doesn't occur and 0 is put into in the 'source' register.  Otherwise, it updates the cache and puts a 1 into the source register.  The synchronized load instruction uses the _sync suffix

```asm
load_sync s0, 12(s1) 
```

And the synchronized store instruction looks like this:

```asm
store_sync s3, (s1)
```

In this example, s3 is updated as a side effect of this instruction depending on success.

Control registers have special functions which are described in more detail below. Control registers values only be transferred to or from a scalar register and cannot be used as operands for other instruction types.  There are 32 control registers.

```asm
setcr s10, 12
getcr s8, 30
```

## Encoding

![Instruction Ref](instruction-set/fmtc.png)

* __L__ - If it is set, this is a load (transfer from memory to a register), otherwise it is a store (transfer from register to memory).  For control register accesses, a load indicates a transfer from a control register to a general purpose register.
* __dest/src__ – For loads, this is the register into which the fetched value is stored.  For stores, it is the value to be stored. For the synchronized store instruction, this field has two meanings: the value in this register is stored in the location.  After the instruction is complete, it contains 1 if the store was successful or 0 if not.
* __ptr__ – For control register accesses, this is the index of the control register.  For other memory transfers, this is used to compute addresses based on the access type (more about this below).
* __mask__ - Similar to usage in register arithmetic. Lanes disabled via the mask do not generate memory access cycles.
* __offset__ – Offset on bytes to be added to pointer (in a manner dependent on addressing mode).  This is sign extended before addition. If there is no mask field, it is used as part of the offset (the second form).  
* __op__ – This field encodes a number of different aspects of the access type.

   | Value | Size | Mnemonic | Description |
   | ---- | ---- | ---- | ---- |
   | 0000 | 8 bit | load_u8/store_8 |
   | 0001 | 8 bit ext | load_s8 |  loads sign extended to 32-bit |
   | 0010 | 16 bit | load_u16/store_16 |
   | 0011 | 16 bit ext | load_s16 | loads sign extended to 32-bit |
   | 0100 | 32 bit | load_32/store_32 |
   | 0101 | 32 bit | load_sync/store_sync |synchronized load/store |
   | 0110 | 32 bit | getcr/setcr | load/store control register |
   | 0111 | 32 bit | load_v/store_v | Block vector access |
   | 1000 | 32 bit | load_v_mask/store_v_mask | Masked Block vector access |
   | 1101 | 32 bit | load_gath/store_scat | Scatter/Gather Access |
   | 1110 | 32 bit | load_gath_mask/store_scat_mask | Masked Scatter/Gather Access

### Control Registers

Control registers may be transferred to or from general purpose registers using the getcr/setcr instructions. Control registers marked shared are shared by all threads on a core, but not between cores.

| Index | Read/Write | Shared/Per-Thread | Description |
| ---- | ---- | ---- | ---- |
| 0  | r | thread | Processor ID.<sup>1</sup> |
| 1  | rw | shared | Exception Handler Address.<sup>2</sup> |
| 2  | rw | thread | Fault PC<sup>3</sup> |
| 3  | r | thread | Reason last fault occurred<sup>4</sup> |
| 4  | rw | thread | Processor flags<sup>5</sup> |
| 5  | r | thread | Access address of last memory fault |
| 6  | r | shared | Count of processor cycles since reset  |
| 7  | rw | shared | TLB miss handler address (physical address)<sup>6</sup> |
| 11 | rw | thread | Scratchpad register 0<sup>7</sup> |
| 12 | rw | thread | Scratchpad register 1 |
| 13 | rw | thread | Subcycle of instruction that was interrupted by fault (for scatter/gather memory access) |

1. Bits 31-2 are the core index, bits 1-0 are the thread ID (assuming four threads per core).
2. When an exception or interrupt occurs, the processor jumps to this virtual address
3. When an exception occurs, this contains the PC of the faulting instruction.  For an interrupt, it contains the next PC after the instruction that just completed. The eret instruction will jump to this address.
4. Fault reasons:
    - 0 No fault (reset)
    - 1 Illegal instruction
    - 2 Unaligned data access
    - 3 Interrupt
    - 4 Unaligned instruction access
    - 5 ITLB miss
    - 6 DTLB miss
    - 7 Write to non-writable page
5. Flags

    | Bit | Usage  |
    |-----|----------|
    | 0 | Interrupt enable. If this is 0, interrupts won't be raised on the thread. This is cleared automatically when an exception occurs. |
    | 1 | Last Interrupt State.  Interrupt enable is copied to this bit when an exception occurs.  When an eret instruction is executed, this is copied back to the interrupt flag |
    | 2 | MMU enable. This works on a per-thread basis. When this is set, the TLB is used to perform address translations. If not, physical memory is identity mapped. |
    | 3 | Last MMU enable. The MMU enable bit is copied to this register when any exception occurs. When an eret instruction is executed, this is copied back to the MMU enable flag |
6. A TLB miss will only occur if the MMU is enabled. If a virtual address is not in the TLB, the MMU is disabled automatically (flag register) and execution branches to the fault handler (register 7). 
7. Scratchpad registers are used to save register contents when entering an interrupt service routine.

# Branch

Branch instructions cause the program counter to point to another part of the program. Conditional branches use the value in source scalar register to determine whether the branch should be taken. 

ball/bnall are useful for performing parallel conditional execution.  They can skip clauses that would otherwise execute in parallel with predication. 

## Encoding

![Instruction Ref](instruction-set/fmte.png)

 * __src__ – Source register, described below
 * __offset__ - Twos-complement offset to destination from the address of this instruction + 4.  
 * __op__ – Operation:

   | Value | Mnemonic | Description |
   | ---- | ---- | ---- |
   | 000 | ball | Branches if all low 16 bits are set |
   | 001 | bfalse | Branches if the source register is zero |
   | 010 | btrue | Branches if the source register is not zero |
   | 011 | goto | goto.  Jumps to address unconditionally. |
   | 100 | call | calls function, uses pc + offset as destination.  Saves next PC into r30 |
   | 101 | bnall | Branches if all low 16 bits are not set (not equal to 0xffff) |
   | 110 | call | calls function, use value in src register as destination.  Save next PC into r30 |
   | 111 | eret | Return from exception.  Jumps to address in control register 2 and copies last interrupt state in control register 4 into interrupt state. |

# Cache Control

## Encoding

![Instruction Ref](instruction-set/fmtd.png)

* __ptr__ – Base pointer, scalar register. For TLB insertion, this is the virtual address
* __physaddr__ - Physical address for dltbinsert/itlbinsert. This also includes flag bits. This instruction is designed so page table entries can be inserted directly into the TLB without bit fiddling, so some bits are reserved but ignored by hardware.
    ![TLB Format](instruction-set/tlb-format.png)
    - P: Present. This is ignored by hardware, but can be used by the software TLB miss handler to indicate if a page is present.
    - W: Writeable. If this is not set on a data TLB entry and the program attempts a write, it will raise a fault.
    - X: Executable. This is ignored by hardware, but can be used by the sofware TLB miss handler.
* __op__ - cache operation

   | Opcode | Instruction | Description  |
   | ---- | ---- | ---- |
   | 000 | dltbinsert | Insert a new entry into the data TLB |
   | 001 | dinvalidate | Removes a line from L1 data caches of all cores and the L2 cache. If there is dirty data in the L2 cache, it is discarded without being written back and changes are lost. |
   | 010 | dflush | A line in the L2 data cache is written back to memory if resident and dirty, but is not evicted from the cache.  |
   | 011 | iinvalidate | Removes the specific address from the instruction caches of all cores. This does not invalidate the line in the data cache or the L2 cache. |
   | 100 | membar | Memory barrier. Waits for outstanding stores for the current thread to be committed to the L2 cache and pushed to L1 caches of all cores before continuing execution. |
   | 101 | tlbinval | Invalidate instruction and data TLB entries for address. |
   | 110 | tlvinvalall | Invalidate all instruction and data TLB entries. Useful for address space switch. |
   | 111 | itlbinsert | Insert a new entry into the instruction TLB |

dinvalidate, and iinvalidate do not suspend execution of a thread to wait for the operation to complete. A membar instruction can be used to do that if required. *While membar will wait for the L2 cache to respond to the dflush command, it does not guarantee that it has actually been written to main memory, because the request may still be in the writeback queue.*.

If code is dynamically generated by Nyuzi, the iinvalidate instruction must be executed to reload instruction cache lines, which are not automatically updated when the processor stores to them.  If code is loaded into system memory by a host processor, Nyuzi must execute a dinvalidate followed by iinvalidate to first to ensure L2 has an up-to-date copy of the data, then to remove stale copies from the instruction cache. dinvalidate can be used for data that was DMAed by an external device or processor.