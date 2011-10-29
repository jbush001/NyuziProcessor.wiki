# Instruction Set

This project is an embedded, parallel vector processor, suitable for general purpose parallel processing or visual computing.  It is primarily inspired by Larrabee, although the ISA is substantially different, probably being closer to the Cray-1.  Architecturally, this is inspired by Sun's Niagara architecture, which has many  very simple single issue pipelines, each with multiple threads.

This core has two sets of registers. The first are 32 32-bit scalar registers, each which can hold either a single precision floating point value or a 32-bit two's complement signed integer. The format is implicitly determined by the instruction types. Register 31 is a special register that represents the current program counter.  This can be used to do PC relative addressing similar to the ARM, and will cause a branch when used as a destination (which allows more complex operations like jumping to an offset in a table).

The second set of register are vector registers.  Each vector holds 16 32-bit values, which, like the scalar registers can hold a floating point or integer value.  The objective of using the same register file for both floating point and integer values is to avoid duplicating multiplexing logic in the decode stage.  This processor also uses a unified pipeline. Unlike other processor architectures which often have separate vector and scalar pipelines, scalar operations are simply pushed down the lowest lane of the vector pipeline.  This also allows easily combining scalar and vector operands.

This processor is a load-store architecture, meaning arithmetic operations can only take place on register values, and a separate set of instructions is used to transfer values between memory and registers.

# Addressing Modes

In this documentation, we will use an algebraic assembly language form, similar to that used by the SHARC DSP family assembler.  These are functionally equivalent to the standard ternary forms and are mostly used just to enhance readibility.  Register names consist of a width specifier, a type specifier, and an index.  The width can be 's' for scalar or 'v' for vector.  The type specifier is 'i' for integer and 'f' for floating point (note that the f12 and i12 are the same register, the type is just a hint to the assembler which type of operation should be used).  's' and 'i' are implicitly assumed if not specified, but you must have at least one specifier in front of the index.

## Arithmetic
Standard arithmetic operations have a destination and one or two source operations.  For example, to add two scalar registers:

    s1 = s2 + s3

It is possible to add two vectors.  A vector operation may also use a scalar for the second operand:
  
    v1 = v2 + v3
    v4 = v5 + s2

Some operations use a functional syntax, for example:
  
    sf1 = floor(sf2)

Like the Cray-1 and Larrabee architectures, it is possible to use a mask to control which lanes of a vector operation will receive results.  This is specified using curly bracket syntax:

    v1{s2} = v2 + v3

However, unlike most other vector architectures, which have a separate set of mask registers, we simply use normal scalar registers as mask sources.  Because of this, we don't need a separate set of operations to perform logical operations on mask registers or move them back and forth between normal scalar registers or memory.

Each bit in the mask register corresponds to one lane in the vector register.  A 1 bit in the mask will cause the value to be written to that lane.  A 0 bit will cause it not to be written.  For example, if the v1 contains:

  <table>
    <tr><td>0<td>1<td>2<td>3<td>4<td>5<td>6<td>7<td>8<td>9<td>10<td>11<td>12<td>13<td>14<td>15
  </table>

And v2 contains:

  <table>
    <tr><td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99
  </table>

And s1 contains the value 0x0001, we can perform the following operation:
 
    v1{s1} = v2

The result will be:

  <table>
    <tr><td>0<td>1<td>2<td>3<td>4<td>5<td>6<td>7<td>8<td>9<td>10<td>11<td>12<td>13<td>14<td>99
  </table>

Only the lowest lane will be overwritten because the bit is set.  It is also possible to invert the mask before evaluating it by using the '~' character:

    v1{~s1} = v2

The result in this case (with the original two operands) would be:

  <table>
    <tr><td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>99<td>15
  </table>

Vector comparisons use a similar form, but are slightly different because they have a scalar destination register.  Each bit in the destination corresponds to one lane.  For example:

    s1 = v1 > v2

Scalar compares only set the lowest bit.

These forms can be used to implement parallel execution of kernels.  For example, say we have the following high level construct:

    if (a > b)
       b = a * 2
    else
       a = b * 2 

If we want to run 16 instances of this in parallel (with each lane of the vector register holding a single instance), we can do the following:

    s1 = v1 > v2
    v3{s1} = v2 * 2
    v2{~s1} = v3 * 2

## Memory accesses

Memory accesses are done using array notation:

   mem_l[s1] = s2

This will store a long into the address pointed to by s1.  the letter after the underscore specifies a width:
   l - long
   s - short (16-bits)  
   sx - short sign extended (will sign extend loads)
   b - byte (8-bits)
   bx - byte sign extended

Loads may be performed similarly:
  
    s3 = mem_b[s2]

Which will load a byte value.  It is also possible to specify an immediate offset:
 
    s4 = mem_b[s5 + 12]

PC relative addressing can be used by specifying a label address:

            s5 = mem_l[mylabel]

    mylabel .long 0x1234567

The assembler will compute the relative offset from the instruction and the label, then synthesize an instruction:

    s5 = mem_l[s31 + <offset>]

As a side note, it is also possible to load the effective address into a label into a register as follows:

    s5 = &mylabel

In this case, this will generate the following code

    s5 = pc + <offset to mylabel>

Vectors may be loaded similarly, but only allow 32-bit loads.  There are three vector addressing modes.  The first is a block load, which uses a scalar base pointer and will load 16 contiguous 32-bit values from the memory address specified.  An offset may be specified which will be added to the scalar register before load:

    v1 = mem_l[s6 + 4]

Which is equivalent to the following pseudocode:

    for each lane in v1:
         v1[lane] = mem[s6 + lane * 4 + immediate offset]

Strided loads allow specifying a distance between each element:

    v1 = mem_l[s6, 12]

Which is equivalent to:

    for each lane in v1:
         v1[lane] = mem[s6 + lane * immediate offset]

Finally, a scatter/gather memory access will use each lane of a source vector as a pointer for the equivalent lane in the src/dest register.  An immediate offset may be added to each one:

    v1 = mem_l[v2 + 12]

Which is equivalent to:

    for each lane in v1:
         v1[lane] = mem[v2[lane] + immediate offset]

Note that masks may be used for vector loads and stores:

    v1{s1} = mem_l[s2]
    mem_b[s3]{s4} = v1

## Branching

There are four types of branch instructions:

 * goto - an unconditional branch using a PC relative address
 * ball - If all of the low 16 bits in a register are set, branch.  
 * bzero - Branch if a register is zero
 * bnzero - Branch if a register is non-zero

ball/bzero are useful for performing parallel conditional execution.  We can skip clauses that would otherwise execute in parallel with predication.

# Instruction Reference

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

* mask - A scalar register enclosed by brackets, is optional.  When this is specified, a value is fetched from the register indexed by this field. The low 16 bits of the register define which lanes the operation will take effect for.  If the bit is set, the result will be written.  If not, the previous value of the register will remain.  The mask register may also be inverted by preceding it with a ~ character.  In that situation, a zero bit will cause the value to be written back and a one will cause it not to be changed.
* dest - Destination register.  The result of the operation will be stored here. If op1 is a vector register (that is, if the format field is not zero), this will be assumed to be a vector type.  Otherwise, it will be scalar.  Comparison instructions are a bit special in that they always have a scalar destination, regardless of the source operand types.  Comparison instructions do not support a mask register.  When a vector comparison is performed, each bit in the result register will correspond to a lane of the vector registers. 
* src1 -  First source operand.  A value will be fetched from the register indexed by this field and this will be used as the first source operand.  If the operand only has one source operand, this one will be used.  The fmt field controls whether this is a vector or scalar register.
* src2 - First source operand.  A value will be fetched from the register indexed by this field and this will be used as the second source operand.  Note that if this is a binary operation (single operand), 'op2' is used to select the parameter register.  This means you can encode a binary op that has a scalar operand and a vector destination.
* fmt - Describes operand types and mask usage:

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

* opcode - Describes which operation to perform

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
| 001001 | >>> | Arithmetic shift right |
| 001010 | >> | Logical shift right |
| 001011 | << | Shift left |
| 001100 | Clz() | Count leading zeroes |
| 001101 | == | Is equal |
| 001110 | <> | Not equal |
| 001111 | > (int) | Integer greater |
| 010000 | >= (int) | Integer greater or equal |
| 010001 | < (int) | Integer less than |
| 010010 | <= (int) | Integer less than or equal |
| 010011 | sftoi | Ra = int(Rb * Rc)  |
| 010100 | sitof() | Ra = float(Rb) / (2 ** rC) |
| 100000 | + (float) | Floating point addition |
| 100001 | - (float) | Floating point subtraction |
| 100010 | * (float) | Floating point multiplication |
| 100011 | / (float) | Floating point division |
| 100100 | |  |
| 100101 | |  |
| 100110 | Floor() | Ra = float(int(rB)) |
| 100111 | Frac() | Ra = Rb – int(Rb) |
| 101000 | Reciprocal() | Ra = 1.0 / rB |
| 101001 | Abs() float |  |
| 101010 | > (float) |  |
| 101011 | >= (float) |  |
| 101100 | < (float) |  |
| 101101 | <= (float) |  |
| 101110 | sqrt() |  |

## Format B: Immediate Arithmetic

### Assembly Forms

    Sa = Sb op immediate
    Va{~Sm} = Vb op immediate
    Va{Sm} = Vc op immediate    

### Description of fields

* mask, dest, src1 - Same as format A
* imm -  Immediate second operand.  This value is signed extended to a  full 32 bits and used directly as the operand. If this is a form that does not have a mask (00 or 01), then the mask register field will serve as the high 5 bits of the immediate field.
* fmt - describes operand types:

| value | operand1 type | masked | invert mask |
| ---- | ----  | ---- | ---- |
| 00 | Scalar | N | N |
| 01 | Vector | N | N |
| 10 | Vector | Y | N |
| 11 | Vector | Y | Y |

* opcode - Format B instructions share the same opcode as format A instructions, but only the lower 5 bits are used.  This is because integer format instructions can have both a register and immediate form.  For example:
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

 *   b – 8 bits
 *  bx – 8 bit, sign extend (load only)
 *  s – 16 bits
 *  sx – 16 bit, sign extended (load only)
 *  l – 32 bits

The mask description is optional and acts similar to above.
Note that memory order is little endian.
Note also that vector forms only support loading full words.  Scalar accesses can perform accesses that are smaller than a word.

### Description of fields

* L - determines if this is a load.  If it is set, this is a load, otherwise it is a store. 
* Dest/src – For loads, this is the register into which the fetched value will be stored.  For stores, it is the value that should be stored.  Note that for the store conditional instruction, this field has two meanings: the value that is in this register will be stored in the location.  After the instruction is complete, it will contain 1 if the store was successful or 0 if not.
* Ptr – Base pointer, as described below.
* Mask - Occurs similarly to format A instructions.  Lanes that are disabled via the mask will not generate memory access cycles.
* Offset – Offset to be added to pointer (depending on addressing mode).  This is sign extended before addition. This is in bytes.  As an optimization, we could make this be words for vector accesses (to extend the range), but we don't do that now for simplicity.
* Op – This field encodeds a number of different aspects of the access type.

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

* Mask - Occurs similarly to format A instructions.  Lanes that are disabled via the mask will not generate memory access cycles.
* Ptr – Base pointer, as described above
* V – 1 if this is a vector destination, 0 if it is scalar
* M – 1 if this is a masked operation, 0 if not (ignored if scalar)
* I – 1 if the mask should be inverted, 0 if not (ignored if not masked)
* Type - Access pattern
| value | meaning |
| ---- | ---- |
| 00 | Block |
| 01 | Strided |
| 10 | Scatter/Gather |
| 11 | reserved |

* Op - cache operation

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

* src – Register that determines if the branch should occur
* offset - Offset is a twos-complement offset from the address of this instruction + 4.  
* op – Describes which type of comparison should be performed:

| value | mnemonic | description |
| 00 | ball | Branch if all low 16 bits are set |
| 01 | bzero | Branch if the source register is zero |
| 10 | bnzero | Branch if the source register is not zero |
| 11 | goto | Branch always (ignore source register) |

## Instructions still needed
- Move to and from control registers
