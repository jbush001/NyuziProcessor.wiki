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

* __mask__ - A scalar register enclosed by brackets, is optional.  When this is specified, a value is fetched from the register indexed by this field. The low 16 bits of the register define which lanes the operation will take effect for.  If the bit is set, the result will be written.  If not, the previous value of the register will remain.  The mask register may also be inverted by preceding it with a ~ character.  In that situation, a zero bit will cause the value to be written back and a one will cause it not to be changed.
* __dest__ - Destination register.  The result of the operation will be stored here. If op1 is a vector register (that is, if the format field is not zero), this will be assumed to be a vector type.  Otherwise, it will be scalar.  Comparison instructions are a bit special in that they always have a scalar destination, regardless of the source operand types.  Comparison instructions do not support a mask register.  When a vector comparison is performed, each bit in the result register will correspond to a lane of the vector registers. 
* __src1__ -  First source operand.  A value will be fetched from the register indexed by this field and this will be used as the first source operand.  If the operand only has one source operand, this one will be used.  The fmt field controls whether this is a vector or scalar register.
* __src2__ - First source operand.  A value will be fetched from the register indexed by this field and this will be used as the second source operand.  Note that if this is a binary operation (single operand), 'op2' is used to select the parameter register.  This means you can encode a binary op that has a scalar operand and a vector destination.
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
| 001100 | Clz() | Count leading zeroes |
| 001101 |  |  |
| 001110 | |  |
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
| 100100 | sftoi | Ra = int(Rb * Rc)  |
| 100101 | sitof() | Ra = float(Rb) / (2 ** rC) |
| 100110 | Floor() | Ra = float(int(rB)) |
| 100111 | Frac() | Ra = Rb – int(Rb) |
| 101000 | Reciprocal() | Ra = 1.0 / rB |
| 101001 | Abs() float |  |
| 101010 | sqrt() |  |
| 101100 | > (float) |  |
| 101101 | >= (float) |  |
| 101110 | < (float) |  |
| 101111 | <= (float) |  |

## Format B: Immediate Arithmetic

### Assembly Forms

    Sa = Sb op immediate
    Va{~Sm} = Vb op immediate
    Va{Sm} = Vc op immediate    

### Description of fields

* __mask__, __dest__, __src1__ - Same as format A
* __imm__ -  Immediate second operand.  This value is signed extended to a  full 32 bits and used directly as the operand. If this is a form that does not have a mask (00 or 01), then the mask register field will serve as the high 5 bits of the immediate field.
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

Format B only supports integer immediate values, so all integer operations are in the 5 bit range.  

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

The mask description is optional and acts similar to above.
Note that memory order is little endian.
Note also that vector forms only support loading full words.  Scalar accesses can perform accesses that are smaller than a word.

The type of the destination register will be used to decide whether to sign extend loads.  If it is unsigned, sign extension will not take place.

### Description of fields

* __L__ - determines if this is a load.  If it is set, this is a load, otherwise it is a store. 
* __dest/src__ – For loads, this is the register into which the fetched value will be stored.  For stores, it is the value that should be stored.  Note that for the store conditional instruction, this field has two meanings: the value that is in this register will be stored in the location.  After the instruction is complete, it will contain 1 if the store was successful or 0 if not.
* __ptr__ – Base pointer, as described below.
* __mask__ - Occurs similarly to format A instructions.  Lanes that are disabled via the mask will not generate memory access cycles.
* __offset__ – Offset to be added to pointer (depending on addressing mode).  This is sign extended before addition. This is in bytes.  As an optimization, we could make this be words for vector accesses (to extend the range), but we don't do that now for simplicity.
* __op__ – This field encodeds a number of different aspects of the access type.

There are three types of vector accesses:

- A scalar block load will add the immediate value to the value in the pointer register and load 16 contiguous values from that address.  It is useful for loading immediate values.  
- A strided load will load starting from a scalar base register and add the immediate value as an offset between each lane.  This is useful for an array of structures. Note that, if the offset is zero, the same memory location will be loaded into all elements of the vector.
- A scatter gather load uses a vector as the pointer register and loads each lane using the corresponding lane of the pointer vector register.  This is useful for indirected pointers in structures.

| value | Scalar/Vector | Masked | Invert Mask | Size | Description |
| ---- | ---- | ---- | ---- | ---- | ---- |
| 0000 | scalar | n/a | n/a | 8 bit | |
| 0001 | scalar | n/a | n/a | 8 bit ext |  loads sign extended to 32-bit |
| 0010 | scalar | n/a | n/a | 16 bit | |
| 0011 | scalar | n/a | n/a | 16 bit ext |  loads sign extended to 32-bit |
| 0100 | scalar | n/a | n/a | 32 bit | 
| 0101 | scalar | n/a | n/a | 32 bit | Load linked/store conditional |
| 0110 | vector | N | N | 32 bit | Block vector access |
| 0111 | vector | Y | N | 32 bit | |
| 1000 | vector | Y | Y | 32 bit | |
| 1001 | vector | N | N | 32 bit | Strided Access |
| 1010 | vector | Y | N | 32 bit | |
| 1011 | vector | Y | Y | 32 bit | |
| 1100 | vector | N | N | 32 bit |  Scatter Gather Access |
| 1101 | vector | Y | N | 32 bit | |
| 1110 | vector | Y | Y | 32 bit | |
| 1111 | n/a | n/a | n/a | n/a| reserved |

### Other notes
The load linked/store conditional instructions are used for multi-processor synchronization.  When load linked is called, the address is stashed in a register.  If an interrupt occurs or another processor writes to that address (which we will know because a write invalidate command will be broadcast), the link register will be invalidated.  When store conditional is called, it checks that the address in the link register matches the store address.  If it does not, store conditional will store 0 in the source register.  Otherwise, it will store 1.  The load linked instruction looks like this:

    R0 = mem_linked[R1 + imm] 

And the store conditional instruction looks like this:

    mem_linked[R1] = R3

R3 will be updated as a side effect of this instruction depending on success.

For example, here is an atomic add operation:

    ; r0 is the pointer to the value, r1 and r2 are used as a scratch pads
    ; r2 will return the value of the variable before the add
    atomic_add	        r1 = mem_linked[r0]
                        r2 = r1
                        r1 = r1 + 1
                        mem_linked[r0] = r1
                        bzero r2, atomic_add


PC relative addressing:
It is relatively easy to use the PC as the base register for a scalar or block vector load.  The assembler will automatically compute the offset from the current instruction counter using the following form:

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
    preload(Sn, imm)
    preload(Vn + imm)
    invalidate(Sa + imm)
    invalidate(Sn, imm)
    invalidate(Vn + imm)
    flush(Sa + imm)
    flush(Sn, imm)
    flush(Vn + imm)

### Description of Fields

* __mask__ - Occurs similarly to format A instructions.  Lanes that are disabled via the mask will not generate memory access cycles.
* __ptr__ – Base pointer, as described above
* __V__ – 1 if this is a vector destination, 0 if it is scalar
* __M__ – 1 if this is a masked operation, 0 if not (ignored if scalar)
* __I__ – 1 if the mask should be inverted, 0 if not (ignored if not masked)
* __type__ - Access pattern
| value | meaning |
| ---- | ---- |
| 00 | Block |
| 01 | Strided |
| 10 | Scatter/Gather |
| 11 | reserved |

* __op__ - cache operation

| value | meaning |
| ---- | ---- |
| 00 | Preload |
| 01 | Invalidate |
| 10 | Flush |
| 11 | reserved |

## Format E: Conditional Branch Instructions
### Assembly Forms
    ball Ra, target
    bzero Ra, target
    bnzero Ra, target
    goto target

### Description of fields

* __src__ – Register that determines if the branch should occur
* __offset__ - Offset is a twos-complement offset from the address of this instruction + 4.  
* __op__ – Describes which type of comparison should be performed:

| value | mnemonic | description |
| ---- | ---- | ---- |
| 00 | ball | Branch if all low 16 bits are set |
| 01 | bzero | Branch if the source register is zero |
| 10 | bnzero | Branch if the source register is not zero |
| 11 | goto | Branch always (ignore source register) |

## Instructions still needed
- Move to and from control registers (for special functions, like finding out the current processor ID)
- getfield, which will copy a single lane of a vector register into a scalar register