# Instruction Set Spec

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

|value|op1 type|op2 type|mask|invert mask|
|-----|-----|-----|-----|-----|
| 000 | Scalar | Scalar | N | N |
| 001 | Vector | Scalar | N | N |
| 010 | Vector | Scalar | Y | N |
| 011 | Vector | Scalar | Y | Y |
| 100 | Vector | Vector | N | N |
| 101 | Vector | Vector | Y | N |
| 110 | Vector | Vector | Y | Y |
| 111 | Reserved |

* __opcode__ - Describes which operation to perform

| Opcode | Instruction | Description |
| ----- | -----| ------------------------------|
| 000000 | \| | Bitwise Logical Or |
| 000001 | & | Bitwise logical And |
| 000010 | &~ | Bitwise logical and with complement |
| 000011 | ^ | Bitwise logical exclusive or |
| 000100 | ~ | Complement |
| 000101 | + (int) | Integer addition |
| 000110 | - (int) | Integer subtraction |
| 000111 | * (int) | Integer multiplication |
| 001000 | / (int) | Integer division |
| 001001 | >> | Shift right (signed) |
| 001010 | >> | Shift right (unsigned) |
| 001011 | << | Shift left |
| 001100 | clz() | Count leading zeroes |
| 001101 | shuffle() | Shuffle vector elements  |
| 001110 |  |  |
| 001111 |  |  |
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
|  ...   |  reserved | (unallocated to simplify decoding of conditionals) |
| 011111 | reserved | |
| 100000 | + (float) | Floating point addition |
| 100001 | - (float) | Floating point subtraction |
| 100010 | * (float) | Floating point multiplication |
| 100011 | / (float) | Floating point division |
| 100110 | Floor() | Ra = float(int(rB)) |
| 100111 | Frac() | Ra = Rb – int(Rb) |
| 101000 | Reciprocal() | Ra = 1.0 / rB |
| 101001 | Abs() float |  |
| 101010 | sitof(i, f) | Multiply and convert to int: Ra = float(Rb) * rC  |
| 101100 | > (float) |  |
| 101101 | >= (float) |  |
| 101110 | < (float) |  |
| 101111 | <= (float) |  |
| 110000 | sftoi | Ra = int(Rb * Rc)  |

## Format B: Immediate Arithmetic

### Assembly Forms

    Sa = Sb op immediate
    Va{~Sm} = Vb op immediate
    Va{Sm} = Vc op immediate    

### Description of fields

* __mask__, __dest__, __src1__ - Same as format A
* __imm__ -  Immediate second operand.  This value is signed extended to a  full 32 bits and used directly as the operand. If this is a form that does not have a mask (00 or 01).
* __fmt__ - describes operand types:

| value | operand1 type | masked | invert mask |
| ---- | ----  | ---- | ---- |
| 00 | Scalar | N | N |
| 01 | Vector | N | N |
| 10 | Vector | Y | N |
| 11 | Vector | Y | Y |

* __opcode__ - Format B instructions share the same opcode as format A instructions, but only the lower 5 bits are used.  This is because integer format instructions can have both a register and immediate form.  For example:
    s0 = s1 + s2
    s0 = s1 + 34

In this case, the opcode would be the same for both types.  Format B only supports integer immediate values.

Note that there is no register-to-register move instruction, but the assembler will emulate this operation by performing an add with a zero immediate value.  The operation looks like:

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
	mem_l[Vn + imm]{Sm} = Vn	Scatter VectorStore

Where s in this case is a size specifier

*  b – 8 bits
*  s – 16 bits
*  l – 32 bits

The mask description is optional and acts similar to above.  Note that memory order is little endian.  Also, vector forms only support loading full 32-bit words.  Only scalar accesses can perform accesses that are smaller than a word.

The type of the destination register will be used to decide whether to sign extend loads.  If it is unsigned, sign extension will not take place.

### Description of fields

* __L__ - determines if this is a load.  If it is set, this is a load, otherwise it is a store. 
* __dest/src__ – For loads, this is the register into which the fetched value will be stored.  For stores, it is the value that should be stored.  Note that for the store conditional instruction, this field has two meanings: the value that is in this register will be stored in the location.  After the instruction is complete, it will contain 1 if the store was successful or 0 if not.
* __ptr__ – Base pointer, as described below.
* __mask__ - Occurs similarly to format A instructions.  Lanes that are disabled via the mask will not generate memory access cycles.
* __offset__ – Offset to be added to pointer (depending on addressing mode).  This is sign extended before addition. This is in bytes.  As an optimization, we could make this be words for vector accesses (to extend the range), but we don't do that now for simplicity.
* __op__ – This field encodes a number of different aspects of the access type.

There are three types of vector accesses:

- A scalar block load will add the immediate value to the value in the pointer register and load 16 contiguous values from that address.  It is useful for loading immediate values.  The pointer must be 64 byte aligned. Given a cache hit, this can perform a load in a single cycle, and thus is the most efficient way to access memory.
- A strided load will load starting from a scalar base register and add the immediate value as an offset between each lane.  This is useful for an array of structures. Note that, if the offset is zero, the same memory location will be loaded into all elements of the vector.  This will require 16 cycles, regardless of which mask bits are set or whether elements are cache-line adjacent.
- A scatter gather load uses a vector as the pointer register and loads each lane using the corresponding lane of the pointer vector register.  This is useful for indirected pointers in structures. This will require 16 cycles, regardless of which mask bits are set or whether elements are cache-line adjacent.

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

### Other notes
The synchronized load/store instructions are used for multi-processor synchronization (these are sometimes referred to as load linked/store conditional in other architectures).  When a synchronized load is performed, the address is stashed in a register.  If an interrupt occurs or another processor writes to that address (which we will know because a write invalidate command will be broadcast), that register will be invalidated.  When a synchronized store is performed, it checks that the address in the register matches the store address.  If it does not, store conditional will store 0 in the source register.  Otherwise, it will store 1.  The synchronized load instruction looks like this:

    R0 = mem_sync[R1 + imm] 

And the store conditional instruction looks like this:

    mem_sync[R1] = R3

R3 will be updated as a side effect of this instruction depending on success.

For example, here is an atomic add operation:

    ; r0 is the pointer to the value, r1 and r2 are used as a scratch pads
    ; r2 will return the value of the variable before the add
    atomic_add	        r1 = mem_sync[r0]
                        r2 = r1
                        r1 = r1 + 1
                        mem_sync[r0] = r1
                        bzero r1, atomic_add

A control register move behaves somewhat similarly to memory references, except it ignores the offset and uses the src/dest field as a control register index.  There are 32 control registers.

    cr12 = r10
    r11 = cr13

PC relative addressing:
The PC register can be used as the base register for a scalar or block vector load.  The assembler will automatically compute the offset from the current instruction counter using the following form:

    mem_s[label] = Sn			Scalar Store
    Sa = mem_s[label]			Scalar Load
    mem_l[label]{Sm} = Vn		Block Vector Store
    Vn{Sm} = mem_l[label]		Block Vector Load

Load Effective Address:

The address of a label can be loaded into a register as follows:
  
    Sn = &label

This generates an add with an immediate and PC operators.

## Format D: Cache Control
### Assembly Forms
    preload(Sa + imm)
    invalidate(Sa + imm)
    flush(Sa + imm)

### Description of Fields

* __ptr__ – Base pointer, scalar register
* __op__ - cache operation

| value | meaning |
| ---- | ---- |
| 00 | Preload |
| 01 | Invalidate |
| 10 | Flush |
| 11 | reserved |

## Format E: Branch Instructions

### Assembly Forms
    ball Ra, target
    bzero Ra, target
    bnzero Ra, target
    goto target

Transfer execution to the specified label.

### Description of fields

 * __src__ – Register that determines if the branch should occur
 * __offset__ - Offset is a twos-complement offset from the address of this instruction + 4.  
 * __op__ – Describes which type of comparison should be performed:

| value | mnemonic | description |
| ---- | ---- | ---- |
| 000 | ball | Branch if all low 16 bits are set |
| 001 | bzero | Branch if the source register is zero |
| 010 | bnzero | Branch if the source register is not zero |
| 011 | goto | Branch always (ignore source register) |
| 100 | call | Call, saving next PC into r30 |

## Instructions still needed
- getfield, which will copy a single lane of a vector register into a scalar register
- combined bit mask/shift operation to pack color values.