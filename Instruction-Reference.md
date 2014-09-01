## Instruction Formats

![Instruction Ref](instruction-format.png)

## Format A: Register Arithmetic

### Description of fields

* __mask__ - When a mask is specified (determined by the fmt field), a value is fetched from the register indexed by this field. The low 16 bits of the register define which lanes the operation is written back for.  If the bit is set, the result will be written.  If not, the previous value of the register will remain. 
* __dest__ - Destination register. The result of the operation is stored in this register. The type (vector or scalar) is determined by the fmt field and is the same as op1 type except for comparison instructions.  Comparisons  always have a scalar destination, regardless of the source operand types.  When a vector comparison is performed, each bit in the result register  corresponds to a lane of the vector registers. Comparison instructions do not support a mask register.  
* __src1__ -  First source register index.  A value is fetched from the register indexed by this field and be used as the first source operand.  The fmt field indicates whether this is a vector or scalar register.
* __src2__ - Second source register index.  A value is fetched from the register indexed by this field and used as the second source operand.  Note that if this is a binary operation (single operand), 'src2' is used to select the value.  This means you can encode a binary op that has a scalar operand and a vector destination.
* __fmt__ - Describes operand types and mask usage:

|value|dest type|op1 type|op2 type|mask|
|-----|-----|-----|-----|-----|-----|
| 000 | Scalar | Scalar | Scalar | N |
| 001 | Vector | Vector | Scalar | N |
| 010 | Vector | Vector | Scalar | Y |
| 100 | Vector | Vector | Vector | N |
| 101 | Vector | Vector | Vector | Y |

* __opcode__ - Describes which operation to perform

| Opcode | Mnemonic | Description |
| ----- | -----| ------------------------------|
| 000000 | or | Bitwise Logical Or |
| 000001 | and | Bitwise logical And |
| 000011 | xor | Bitwise logical exclusive or |
| 000101 | add_i | Integer addition |
| 000110 | sub_i | Integer subtraction |
| 000111 | mul_i | Integer multiplication (signed) |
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
| 011100 | reciprocal | Ra ~= 1.0 / rB.  Reciprocal estimate with 6 bits of precision. |
| 011101 | sext8 | Sign extend an 8 bit value to 32 bits |
| 011110 | sext16 | Sign extend a 16 bit value to 32 bits |
| 100000 | add_f | Floating point add<sup>3</sup> |
| 100001 | sub_f | Floating point subtract<sup>3</sup> |
| 100010 | mul_f | Floating point multiply<sup>3</sup> |
| 101010 | itof | Convert floating point to integer.  Note that the integer is always treated as signed.  |
| 101100 | cmpgt_f  |  | Floating point greater than<sup>4</sup> 
| 101101 | cmpge_f |  | Floating point greater or equal<sup>4</sup>
| 101110 | cmplt_f |  | Floating point less than<sup>4</sup>
| 101111 | cmple_f |  | Floating point less than or equal<sup>4</sup>

<sup>1</sup>Only the low 5 bits of the shift amount are used, so it will wrap if the shift amount exceeds 31.<br>
<sup>2</sup>If the the parameter is zero, this will return 32.<br>
<sup>3</sup>Floating point operations are hard coded to use round towards nearest, ties to even
<sup>4</sup>Floating point comparisons return false if unordered (either operand is NaN).

## Format B: Immediate Arithmetic

### Description of fields

* __mask__, __dest__, __src1__ - Same as format A
* __imm__ -  Immediate operand.  This value is signed extended to a full 32 bits and used as the second operand. If this is a form that does not have a mask, format b' is used, which has a larger immediate field.
* __fmt__ - describes operand types:

| value | dest type | operand1 type | masked |
| ---- | ---- | ---- | ---- |
| 000 | Scalar | Scalar | N |
| 001 | Vector | Vector | N |
| 010 | Vector | Vector | Y |
| 100 | Vector | Scalar | N |
| 101 | Vector | Scalar | Y |

* __opcode__ - Format B instructions share the same opcode as format A instructions, but only the lower 5 bits are used.  This is because integer format instructions can have both a register and immediate form.

## Format C: Memory reference instructions

The following instructions are supported.
* load_32
* load_u16
* load_s16
* load_u8
* load_s8
* load_v
* load_gath
* store_32
* store_16
* store_8
* store_v
* store_scat

The u suffix in load instructions specifies the value is unsigned and should not be sign extended.  s will cause it to sign extend.  The number specifies the width in bits.

The mask description is optional and acts similar to above.  Note that memory order is little endian.  Also, vector forms only support loading full 32-bit words.  Only scalar accesses can perform accesses that are smaller than a word.

### Description of fields

* __L__ - specifies if this is a load.  If it is set, this is a load (transfer from memory to a register), otherwise it is a store (transfer from register to memory).  For control register accesses, a load indicates a transfer from a control register to a normal register.
* __dest/src__ – For loads, this is the register into which the fetched value is stored.  For stores, it is the value that should be stored.  Note that for the synchronized store instruction, this field has two meanings: the value that is in this register will be stored in the location.  After the instruction is complete, it will contain 1 if the store was successful or 0 if not.
* __ptr__ – Base pointer.  For control register accesses, this is the index of the control register.  For normal memory transfers, this is used to compute addresses based on the access type (more about this below).
* __mask__ - Occurs similarly to format A instructions.  Lanes that are disabled via the mask will not generate memory access cycles.
* __offset__ – Offset on bytes to be added to pointer (in a manner dependent on addressing mode).  This is sign extended before addition. If there is no mask field, it will be used as part of the offset (format c').  
* __op__ – This field encodes a number of different aspects of the access type.

There are two types of vector accesses:

- A scalar block load will add the immediate value to the value in the pointer register and load 16 contiguous values from that address.  It is useful for loading immediate values.  The pointer must be 64 byte aligned. The lowest memory address is lane 15 and the highest is lane 0.
- A scatter/gather store/load uses a vector as the pointer register and loads each lane using the corresponding lane of the pointer vector register. 

We number the lanes from 15-0.  Each bit in the mask register corresponds to the like numbered lane.

Memory accesses in the address range 0xffff0000 to 0xffffffff will perform memory mapped device IO. These must be 32-bit scalar load/stores, or an exception will be raised.

| value | Scalar/Vector | Masked| Size | Description |
| ---- | ---- | ---- | ---- | ---- | 
| 0000 | scalar | n/a | 8 bit | |
| 0001 | scalar | n/a | 8 bit ext |  loads sign extended to 32-bit |
| 0010 | scalar | n/a | 16 bit | |
| 0011 | scalar | n/a | 16 bit ext |  loads sign extended to 32-bit |
| 0100 | scalar | n/a | 32 bit | 
| 0101 | scalar | n/a | 32 bit | synchronized load/store |
| 0110 | scalar | n/a | 32 bit | load/store control register |
| 0111 | vector | N | 32 bit | Block vector access |
| 1000 | vector | Y | 32 bit | |
| 1101 | vector | N | 32 bit |  Scatter Gather Access |
| 1110 | vector | Y | 32 bit | |

The following control registers are defined:

| Index | Read/Write | Shared/Per-Thread | Description |
| ---- | ---- | ---- | ---- |
| 0 | r | thread | Processor ID.  Bits 31-2 are the core index, bits 1-0 are the thread ID (four per core). |
| 1 | rw | shared | Exception Handler Address. When an exception or interrupt occurs, the processor jumps to this address |
| 2 | r | thread | Fault PC.  When an exception occurs, this contains the PC of the instruction that generated the fault.  For an interrupt, it contains the next PC after the instruction that just completed |
| 3 | r | thread | Reason last fault occurred<sup>1</sup> |
| 4 | rw | flags | Processor flags<sup>2</sup> |
| 5 | r | thread | Access address of last memory fault |
| 29 | w | thread | When written, halts the current thread |
| 30 | rw | shared | Thread enable.  There is one bit per thread on this core.  A one bit enables issuing instructions from a thread. |
| 31 | w | shared | Halt.  In the simulator, a write of any value to this register causes the current run to end. |

<sup>1</sup>Fault reasons:
- 0 No fault (reset)
- 1 Illegal instruction
- 2 Invalid access
- 3 Interrupt

<sup>2</sup>Flags:

| Bit | Usage  |
|-----|----------|
| 0 | Interrupt enable. If this is 0, interrupts won't be raised on the thread. This is cleared automatically when an exception occurs. |
| 1 | Last Interrupt State.  Interrupt enable is copied to this bit when an exception occurs.  When a eret instruction is executed, this is copied back to the interrupt flag |


## Format D: Cache Control

### Description of Fields

* __ptr__ – Base pointer, scalar register
* __op__ - cache operation

| Opcode | Instruction | Description  |
| ---- | ---- | ---- |
| 000 | dpreload | If a line is currently not in the data cache, it is loaded from memory |
| 001 | dinvalidate | Removes a line from the L1 data cache and the L2 cache. If there is dirty data in the L2 cache, it is discarded without being written back and changes are lost. |
| 010 | dflush | A line in the data cache is written back to memory if resident and dirty, but is not evicted from the cache.  |
| 011 | iinvalidate | Removes lines from the instruction cache. This can be used to allow dynamically loaded code, either from an external host processor or generated by this core.  Instruction cache lines are not automatically updated or invalidated when the processor writes to those addresses. |
| 100 | membar | Memory barrier. Waits for outstanding stores for the current thread to be committed to the L2 cache and pushed to L1 caches of all cores before continuing execution. This also waits until other cache operations like flush/invalidate are complete. |

Note that dinvalidate, dflush, and iinvalidate do not suspend execution of a thread to wait for the operation to complete. If that is required, a membar instruction can be used to do that.

## Format E: Branch Instructions

Transfers execution to the specified address.

### Description of fields

 * __src__ – Register that determines if the branch should occur
 * __offset__ - Offset is a twos-complement offset from the address of this instruction + 4.  
 * __op__ – Describes which type of comparison should be performed:

| Value | Mnemonic | Description |
| ---- | ---- | ---- |
| 000 | ball | Branches if all low 16 bits are set |
| 001 | bfalse | Branches if the source register is zero |
| 010 | btrue | Branches if the source register is not zero |
| 011 | goto | goto.  Jumps to address unconditionally. |
| 100 | call | calls function, uses pc + offset as destination.  Saves next PC into r30 |
| 101 | bnall | Branches if all low 16 bits are not set (not equal to 0xffff) |
| 110 | call | calls function, use value in src register as destination.  Save next PC into r30 |
| 111 | eret | Return from exception.  Jumps to address in cr2 and enables interrupts |
