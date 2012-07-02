# Instruction Set Overview

The processor has two sets of registers. The first contains 32 32-bit scalar registers, each which can hold either a single precision floating point value or a two's complement signed integer. The system does not track what type of value is in the register.  Rather, various instructions assume specific operand types.

Register 31 is a special register that represents the current program counter.  This can be used to do PC relative addressing similar to ARM, and will cause a branch when used as a destination (which allows complex operations like jumping to an offset stored in a table). Register 30 is used to store the return address from a function call.

The second set of registers contains 32 vector registers.  Each vector register holds 16 32-bit values, which, like the scalar registers can hold a floating point or integer value.  

This processor has a unified pipeline. Vector and scalar operations use the same datapath, with 16 independent scalar lanes.  When a vector operand is processed, its values are split to each lane.  Scalar operands are duplicated across all pipelines.  When there is a scalar result, the value from the lowest pipeline is used. This architecture allows combining scalar and vector operands.

This processor is a load-store (aka RISC) architecture, meaning arithmetic operations can only take place on register values, and a separate set of instructions is used to transfer values between memory and registers.

# Bit/Byte ordering

The following nomenclature is used in this document to describe data:

<pre>
MSB                              LSB
31                                 0
+--------+--------+--------+--------+
| byte 3 | byte 2 | byte 1 | byte 0 |
+--------+--------+--------+--------+
</pre>

Bits are numbered 0-31, with 0 being the least significant bit and 31 being the most significant.  The machine is little endian, so byte 0 is the most significant byte and byte 3 is the least significant byte.

Vector registers don't have the concept of a most significant or least significant lane, as the lanes are independent.  However, lanes are numbered because some instructions refer specifically to lanes by number and memory access instructions reference lanes in a specific order.

Lanes are numbered 0-15.  These are usually drawn with lane 15 on the left side.  

<pre>
+----+----+----+----+----+----+----+----+----+----+----+----+----+----+----+----+
| 15 | 14 | 13 | 12 | 11 | 10 |  9 |  8 |  7 |  6 |  5 |  4 |  3 |  2 |  1 |  0 |
+----+----+----+----+----+----+----+----+----+----+----+----+----+----+----+----+
</pre>

# Assembly syntax

The assembler (and the examples below) use an algebraic syntax, similar to that used by the SHARC DSP family assembler.  These are functionally equivalent to the traditional mnemonic/operand forms and are mostly used just to enhance readability.  

Register names consist of a width specifier, a type specifier, and an index.  The width can be 's' for scalar or 'v' for vector.  

The type specifier can be 'i' for signed integer, 'u' for unsigned integer and 'f' for floating point.  The type specifier just tells the assembler which instruction to use in certain cases and do not refer to a separate register.  For example, f12 and i12 are the same register, but an operation that uses f12
as an operand will treat it as floating point, where an one that use i12 will
treat it as an integer.  Likewise, using the 'u' flag will inhibit sign extension for instructions that would normally do that.

's' and 'i' are implicitly assumed if not specified, but you must have at least one specifier in front of the index.

The assembler directives .enterscope and .exitscope allow creating a private symbol namespace.  Symbols inside a scope are not visible outside it and may also shadow symbols from the external scope.  Scopes may be nested multiple-levels deep.  Scopes are useful for creating labels inside functions or macros.  Symbols are created in the current scope unless they are prefixed with @ operator, which forces them to be global.

Comments begin with ; character

Constants can be defined by assigning directly to an unused symbol:

    NUM_ITERATIONS = 12 
    DATA_SIZE = NUM_ITERATIONS * 15 + 1

Assembler directives begin with a dot character.  The following directives are supported:
<table>
<tr><td>.word <i>xxx</i> [, <i>xxx</i> ... ]<td>Reserves 4 byte value(s) with given value(s)
<tr><td>.short <i>xxx</i> [, <i>xxx</i> ... ]<td>Reserves 2 byte value(s) with given value(s)
<tr><td>.byte <i>xxx</i> [, <i>xxx</i> ... ]<td>Reserves 1 byte value(s) with given values(s)
<tr><td>.float <i>xxx</i> [, <i>xxx</i> ... ]<td>Reserves floating point values
<tr><td>.string "<i>xxx</i>"<td>Reserves an ASCII string
<tr><td>.align <i>xxx</i><td>Aligns to a value
<tr><td>.reserve <i>xxx</i><td>Reserves _xxx_ bytes of storage
<tr><td>.regalias <i>name</i> <i>register</i><td>Creates a symbol <i>name</i> that represents <i>register</i>
<tr><td>.enterscope<td>Enters a new scope. 
<tr><td>.exitscope<td>Exits Scope
</table>

## Arithmetic

Standard arithmetic operations have a destination and one or two source operations.  For example, to add two scalar registers:

    s1 = s2 + s3

It is possible to perform operations on two vectors.  The operation will be applied independently to each of the 16 lanes of the registers. The vector and scalar versions of an instruction use the same instruction format and most of the same decoding logic, and so most operations are available for both operand types.  Because of this reuse, a vector operation may also use a scalar for the second operand:
  
    v1 = v2 + v3
    v4 = v5 + s2

In this case, the scalar value will be duplicated across all 16 lanes as if it were a vector register.  This avoids requiring a separate instruction to broadcast scalar registers to vectors and also doesn't require allocating another vector register to hold the intermediate result.

Some operations use a functional syntax, for example:
  
    sf1 = floor(sf2)

An immediate value may be used as the second operand for integer operations:

    s1 = s2 + 27
    v1 = v2 + 13

Like many other vector architectures, it is possible to use a mask register to control which lanes of a vector operation will receive results.  This is specified using curly bracket syntax:

    v1{s2} = v2 + v3

Each bit in the mask register corresponds to one lane in the vector register.  A 1 bit in the mask will cause the value to be written to that lane.  A 0 bit will cause it not to be written.  Unlike most other vector architectures, which have a separate set of mask registers, we simply use normal scalar registers as mask sources.  Because of this, we don't need a separate set of operations to perform logical operations on mask registers or move them back and forth between normal scalar registers or memory.

For example, if the v1 contains:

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

The processor does not have a condition codes register, mainly because vector operations have 16 separate conditional results.  Instead, it uses the MIPS approach of using scalar registers as a destination for compare results.  Vector comparisons use a similar form as other arithmetic operations, but are slightly different because they have a scalar destination register.  Each bit in the destination corresponds to one lane.  For example:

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

We run both clauses of the if construct, using masks to selectively apply the results.  It is possible to use multiple mask registers to nest conditionals.

## Memory access

Memory accesses are denoted with array notation:

   mem_l[s1] = s2

This will store the value in register s2 to the address pointed to by s1.  the letter after the underscore specifies a width:

   * l - long (32 bits)
   * s - short (16 bits)  
   * b - byte (8 bits)

Loads may be performed similarly:
  
    s3 = mem_b[s2]

Which will load a byte value.  It is also possible to specify an immediate offset:
 
    s4 = mem_b[s5 + 12]

Memory values that are less than 32 bits will be sign extended unless the destination register is explicitly specified as unsigned:

    u4 = mem_b[s5 + 12]

PC relative addressing can be used by specifying a label address:

            s5 = mem_l[mylabel]

    mylabel .long 0x1234567

The assembler will compute the relative offset from the instruction and the label, then synthesize an instruction:

    s5 = mem_l[pc + <offset>]

It is also possible to load the effective address into a label into a register as follows:

    s5 = &mylabel

In this case, this will generate the following code

    s5 = pc + <offset to mylabel>

Vectors may be loaded with a similar syntax, but do not allow loading 8 or 16 bit values into lanes.  There are three vector addressing modes.  The first is a block load, which uses a scalar base pointer and will load 16 contiguous 32-bit values from the memory address specified.  An offset may be specified which will be added to the scalar register before load.  The memory address must be aligned on a multiple of the vector size (64 bytes), but the access will complete in a single cycle. For example:

    v1 = mem_l[s6 + 4]

Which is equivalent to the following pseudocode:

    for lane = 15 to 0
         v1[lane] = mem[s6 + (15 - lane) * 4 + immediate offset]

Strided loads allow specifying a distance between each element:

    v1 = mem_l[s6, 12]

Which is equivalent to:

    for lane = 15 to 0
         v1[lane] = mem[s6 + (15 - lane) * immediate offset]

Finally, a scatter/gather memory access will use each lane of a source vector as a pointer for the equivalent lane in the src/dest register.  An immediate offset may be added to each one:

    v1 = mem_l[v2 + 12]

Which is equivalent to:

    for lane = 15 to 0
         v1[lane] = mem[v2[lane] + immediate offset]

Strided and scatter/gather accesses require multiple machine cycles to complete.

Masks may also be used for vector loads and stores:

    v1{s1} = mem_l[s2]
    mem_b[s3]{s4} = v1

These work similar to arithmetic instructions above.  

### Atomic operations

The synchronized load/store instructions are used for multi-processor synchronization (these are sometimes referred to as load linked/store conditional in other architectures).  When a synchronized load is performed, the address is tracked in a special internal register.  If another core or strand writes to that address, that register will be invalidated.  When a synchronized store is performed, it checks that the cache line has not been modified since the load occurred.  If it has been modified, synchronized store will not perform the store and will write 0 into the 'source' register field.  Otherwise, it will store to the cache and store a 1 into the source register.  The synchronized load instruction looks like this:

    s0 = mem_sync[s1 + imm] 

And the synchronized store instruction looks like this:

    mem_sync[s1] = s3

s3 will be updated as a side effect of this instruction depending on success.

For example, here is an atomic add operation:

    ; r0 is the pointer to the value, r1 and r2 are used as a scratch pads
    ; r2 will return the value of the variable before the add
    atomic_add	        r1 = mem_sync[r0]
                        r2 = r1
                        r1 = r1 + 1
                        mem_sync[r0] = r1
                        if !r1 goto atomic_add  ; if someone else updated it after we read it, try again...

### Control Registers

A control register move behaves similar to a memory reference. Control registers can only be moved directly into or out of a scalar register and cannot be used as parameters for other instruction types.  There are 32 control registers.

    cr12 = s10
    s11 = cr13

Control registers have special, system specific functions like getting the currently running strand ID. 

## Control Flow

Moving any value to the program counter will cause a branch to that address.  However, there is also an explicit branch instruction for the following reasons:

  * It has a larger range than immediate operations
  * It allows conditional branch types (since the processor does not support predication for scalar operations).  
  * It allows operations like branching if the low 16 bits are set.

As noted earlier, there is no condition codes register, so we use a source scalar register to determine behavior:

 * goto dest- an unconditional branch using a PC relative address
 * if reg goto dest - Branch if a register is non-zero
 * if !reg goto dest - Branch if a register is zero
 * if all(reg) goto dest - If all of the low 16 bits in a register are set, branch.  
 * if !all(reg) goto dest - If all of the low 16 bits in a register are not set, branch.  
 * call - Branch to address unconditionally, but store the return address into r30.

all() is useful for performing parallel conditional execution.  We can skip clauses that would otherwise execute in parallel with predication.