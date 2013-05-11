# Instruction Reference

## Instruction Formats

![Instruction Ref](instruction-format.png)

## Format A: Register Arithmetic

### Assembly Forms:

    Sa = Sb op Sc
    Va{~Sm} = Vb op Vc
    Va{Sm} = Vc op Sc
    Sa = op Sb
    Va{~Sm} = op Vb
    Va{Sm} = op Sb

### Description of fields

* __mask__ - When a mask is specified (determined by the fmt field), a value is fetched from the register indexed by this field. The low 16 bits of the register define which lanes the operation will take effect for.  If the bit is set, the result will be written.  If not, the previous value of the register will remain. If this is inverted (also denoted in the fmt field), a zero bit will cause the value to be written back and a one will cause it not to be changed.
* __dest__ - Destination register.  The result of the operation will be stored here. The type (vector or scalar) is determined by the fmt field and will be the same as op1 type except for comparison instructions.  Comparisons are a bit special in that they always have a scalar destination, regardless of the source operand types.  When a vector comparison is performed, each bit in the result register will correspond to a lane of the vector registers. Comparison instructions also do not support a mask register.  
* __src1__ -  First source register index.  A value will be fetched from the register indexed by this field and this will be used as the first source operand.  The fmt field denotes whether this is a vector or scalar register.
* __src2__ - Second source register index.  A value will be fetched from the register indexed by this field and this will be used as the second source operand.  Note that if this is a binary operation (single operand), 'src2' is used to select the value.  This means you can encode a binary op that has a scalar operand and a vector destination.
* __fmt__ - Describes operand types and mask usage:

|value|dest type|op1 type|op2 type|mask|invert mask|
|-----|-----|-----|-----|-----|-----|
| 000 | Scalar | Scalar | Scalar | N | N |
| 001 | Vector | Vector | Scalar | N | N |
| 010 | Vector | Vector | Scalar | Y | N |
| 011 | Vector | Vector | Scalar | Y | Y |
| 100 | Vector | Vector | Vector | N | N |
| 101 | Vector | Vector | Vector | Y | N |
| 110 | Vector | Vector | Vector | Y | Y |
| 111 |  Reserved |

* __opcode__ - Describes which operation to perform

| Opcode | Instruction | Description |
| ----- | -----| ------------------------------|
| 000000 | &#124; | Bitwise Logical Or |
| 000001 | & | Bitwise logical And |
| 000010 | - | Integer unary minus |
| 000011 | ^ | Bitwise logical exclusive or |
| 000100 | ~ | Complement |
| 000101 | + (int) | Integer addition |
| 000110 | - (int) | Integer subtraction |
| 000111 | * (int) | Integer multiplication (unsigned) |
| 001000 | / (int) | Integer division (unsigned) |
| 001001 | >> | Shift right (signed) |
| 001010 | >> | Shift right (unsigned) |
| 001011 | << | Shift left |
| 001100 | clz(reg) | Count leading zeroes |
| 001101 | shuffle(vector, indices) | Shuffle vector elements.  The second argument is a vector where each lane is an index into the first vector. |
| 001110 | ctz(reg) | Count trailing zeroes  |
| 001111 | _n/a_ | Copy.  Uses op2 as the result.  Can be used for immediate or register transfers. |
| 010000 | == | Is equal |
| 010001 | <> | Not equal |
| 010010 | > (signed int) | Integer greater (signed) |
| 010011 | >= (signed int) | Integer greater or equal (signed) |
| 010100 | < (signed int) | Integer less than (signed) |
| 010101 | <= (signed int) | Integer less than or equal (signed) |
| 010110 | > (unsigned int) | Integer greater |
| 010111 | >= (unsigned int) | Integer greater or equal |
| 011000 | < (unsigned int) | Integer less than |
| 011001 | <= (unsigned int) | Integer less than or equal |
| 011001 | <= (unsigned int) | Integer less than or equal |
| 011010 | getlane | Copy vector lane into scalar register |
| 011011 | ftoi | Convert floating point value to integer |
| 011100 | reciprocal(float) | Ra ~= 1.0 / rB.  Reciprocal estimate with 6 bits of precision. |
| 011101 | sext8(int) | Sign extend an 8 bit value into 32 bits |
| 011110 | sext16(float) | Sign extend a 16 bit value into 32 bits |
| 100000 | + (float) | Floating point addition |
| 100001 | - (float) | Floating point subtraction |
| 100010 | * (float) | Floating point multiplication |
| 100110 | floor(float) | Ra = float(int(rB)) |
| 100111 | frac(float) | Ra = Rb – int(Rb) |
| 101001 | abs(float) |  | Floating point absolute value
| 101010 | itof(i) | Convert floating point to integer.  Note that the integer is always treated as signed.  |
| 101100 | > (float) |  |
| 101101 | >= (float) |  |
| 101110 | < (float) |  |
| 101111 | <= (float) |  |

Note that only round-toward-zero mode (truncation) is supported

## Format B: Immediate Arithmetic

### Assembly Forms

    Sa = Sb op immediate
    Va{~Sm} = Vb op immediate
    Va{Sm} = Vc op immediate    

### Description of fields

* __mask__, __dest__, __src1__ - Same as format A
* __imm__ -  Immediate second operand.  This value is signed extended to a  full 32 bits and used directly as the operand. If this is a form that does not have a mask, format b' is used, which has a larger immediate field.
* __fmt__ - describes operand types:

| value | dest type | operand1 type | masked | invert mask |
| ---- | ---- | ---- | ---- | ---- |
| 000 | Scalar | Scalar | N | N |
| 001 | Vector | Vector | N | N |
| 010 | Vector | Vector | Y | N |
| 011 | Vector | Vector | Y | Y |
| 100 | Vector | Scalar | N | N |
| 101 | Vector | Scalar | Y | N |
| 110 | Vector | Scalar | Y | Y |

* __opcode__ - Format B instructions share the same opcode as format A instructions, but only the lower 5 bits are used.  This is because integer format instructions can have both a register and immediate form.  For example:

<pre>
s0 = s1 + s2
s0 = s1 + 34
</pre>

In this case, the opcode would be the same for both types.  Format B only supports integer immediate values.

The 'copy' instruction can be used for register copies or loading immediate values into registers.  The operation looks like:

    Sa = Sb 
    Va{~Sm} = Vb 
    Va{Sm} = Vc

## Format C: Memory reference instructions

### Assembly Forms:

	mem_s[Sa + imm] = Sn		Scalar Store
	Sa = mem_s[Sn + imm]		Scalar Load
	mem_l[Sn + imm]{Sm} = Vn	Block Vector Store
	Vn{Sm} = mem_l[Sn + imm]	Block Vector Load
	mem_l[Sn + i * imm]{Sm} = vN	Strided Vector Store
	Vn{Sm} = mem_l[Sn + i * imm]	Strided Vector Load
	mem_l[Vn + imm]{Sm} = Vn	Scatter Vector Store
	CRn = Sn			Control Register Store
	Sn = CRn			Control Register Load

Where s in this case is a size specifier

*  b – 8 bits
*  s – 16 bits
*  l – 32 bits

The mask description is optional and acts similar to above.  Note that memory order is little endian.  Also, vector forms only support loading full 32-bit words.  Only scalar accesses can perform accesses that are smaller than a word.

The type of the destination register will be used to decide whether to sign extend loads.  If it is unsigned, sign extension will not take place.

### Description of fields

* __L__ - determines if this is a load.  If it is set, this is a load (transfer from memory to a register), otherwise it is a store (transfer from register to memory).  For control register accesses, a load indicates a transfer from a control register to a normal register.
* __dest/src__ – For loads, this is the register into which the fetched value will be stored.  For stores, it is the value that should be stored.  Note that for the synchronized store instruction, this field has two meanings: the value that is in this register will be stored in the location.  After the instruction is complete, it will contain 1 if the store was successful or 0 if not.
* __ptr__ – Base pointer.  For control register accesses, this is the index of the control register.  For normal memory transfers, this is used to compute addresses based on the access type (more about this below).
* __mask__ - Occurs similarly to format A instructions.  Lanes that are disabled via the mask will not generate memory access cycles.
* __offset__ – Offset to be added to pointer (depending on addressing mode).  This is sign extended before addition. If there is no mask field, it will be used as part of the offset (format c').  This will be multiplied by four bytes except for 8-bit accesses (multiply by 1 byte) or 16-bit (multiply by 2 bytes)
* __op__ – This field encodes a number of different aspects of the access type.

There are three types of vector accesses:

- A scalar block load will add the immediate value to the value in the pointer register and load 16 contiguous values from that address.  It is useful for loading immediate values.  The pointer must be 64 byte aligned. Given a cache hit, this can perform a load in a single cycle, and thus is the most efficient way to access memory.
- A strided load will load starting from a scalar base register and add the immediate value as an offset between each lane.  This is useful for an array of structures. Note that, if the offset is zero, the same memory location will be loaded into all elements of the vector.  This will require 16 cycles, regardless of which mask bits are set or whether elements are cache-line adjacent. The offset is multiplied by 4 bytes and is treated as unsigned.
- A scatter gather load uses a vector as the pointer register and loads each lane using the corresponding lane of the pointer vector register.  This is useful for indirected pointers in structures. This will require 16 cycles, regardless of which mask bits are set or whether elements are cache-line adjacent.

We number the lanes from 15-0.  Each bit in the mask register corresponds to the like numbered lane (with the LSB of the mask being lane 0).  Strided and block memory references access the register starting at lane 15 to lane 0.

Memory accesses in the address range 0xffff0000 to 0xffffffff will perform memory mapped device IO. These must be 32-bit scalar load/stores, or an exception will be raised.

| value | Scalar/Vector | Masked | Invert Mask | Size | Description |
| ---- | ---- | ---- | ---- | ---- | ---- |
| 0000 | scalar | n/a | n/a | 8 bit | |
| 0001 | scalar | n/a | n/a | 8 bit ext |  loads sign extended to 32-bit |
| 0010 | scalar | n/a | n/a | 16 bit | |
| 0011 | scalar | n/a | n/a | 16 bit ext |  loads sign extended to 32-bit |
| 0100 | scalar | n/a | n/a | 32 bit | 
| 0101 | scalar | n/a | n/a | 32 bit | synchronized load/store |
| 0110 | scalar | n/a | n/a | 32 bit | load/store control register |
| 0111 | vector | N | N | 32 bit | Block vector access |
| 1000 | vector | Y | N | 32 bit | |
| 1001 | vector | Y | Y | 32 bit | |
| 1010 | vector | N | N | 32 bit | Strided Access |
| 1011 | vector | Y | N | 32 bit | |
| 1100 | vector | Y | Y | 32 bit | |
| 1101 | vector | N | N | 32 bit |  Scatter Gather Access |
| 1110 | vector | Y | N | 32 bit | |
| 1111 | vector | Y | Y | 32 bit | |

The following control registers are defined:

| Index | Read/Write | Shared/Per-strand | Description |
| ---- | ---- | ---- | ---- |
| cr0 | r | strand | Processor ID.  Bits 31-2 are the core index, bits 1-0 are the strand ID (four per core). |
| cr1 | rw | shared | Exception Handler Address. When an exception occurs, the processor will jump to this address |
| cr2 | r | strand | Fault PC.  When an exception occurs, this stores the PC of the instruction after that which generated the fault.  Note that this is stored on a per strand basis |
| cr29 | w | strand | When written, halts the current strand |
| cr30 | rw | shared | Strand enable.  There is one bit per strand on this core.  A one bit enables issuing instructions from a strand. |
| cr31 | w | shared | Halt.  In the simulator, a write of any value to this register will cause the current run to end. |

## Format D: Cache Control
### Assembly Forms
    dpreload(Sa + imm)
    dinvalidate(Sa + imm)
    dflush(Sa + imm)
    iinvalidate(Sa + imm)
    stbar

### Description of Fields

* __ptr__ – Base pointer, scalar register
* __op__ - cache operation

| Opcode | Instruction | Description  |
| ---- | ---- | ---- |
| 000 | dpreload | If a line is currently not in the data cache, it will be loaded from memory |
| 001 | dinvalidate | Remove a line from the L1 data cache and the L2 cache. If there is dirty data in the L2 cache, it will be discarded without being written back and changes will be lost. |
| 010 | dflush | A line in the data cache will be written back to memory if resident and dirty, but will not evicted from the cache.  |
| 011 | iinvalidate | Remove lines from the instruction cache. This will remove all lines in a set. It will not affect data in the L2 cache or in the L1 data cache.  The main purpose of this instruction is to allow dynamically loaded code, either from an external host processor or generated by this core. |
| 100 | stbar | Store barrier.  Waits for outstanding stores for the current strand to be committed to the L2 cache and pushed to L1 caches of all cores before continuing execution. This will also wait until other cache operations like flush/invalidate are complete. |

Note that dinvalidate, dflush, and iinvalidate do not suspend execution of a strand to wait for the operation to complete. If that is required, a stbar instruction can be used to do that.

## Format E: Branch Instructions

### Assembly Forms
    if Sa goto target
    if !Sa goto target
    if all(Sa) goto target
    if !all(Sa) goto target
    goto target
    call target
    call Sa

Transfer execution to the specified address.

### Description of fields

 * __src__ – Register that determines if the branch should occur
 * __offset__ - Offset is a twos-complement offset from the address of this instruction + 4.  
 * __op__ – Describes which type of comparison should be performed:

| value | description |
| ---- |  ---- |
| 000 | Branch if all low 16 bits are set |
| 001 | Branch if the source register is zero |
| 010 | Branch if the source register is not zero |
| 011 | goto.  Jump to address unconditionally. |
| 100 | call, use pc + offset as destination.  Save next PC into r30 |
| 101 | Branch if all low 16 bits are not set (not equal to 0xffff) |
| 110 | call, use value in src register as destination.  Save next PC into r30 |
