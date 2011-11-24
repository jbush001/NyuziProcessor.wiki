# Instruction Set Overview

This project is an embedded vector processor, suitable for general purpose parallel processing or visual computing.  It is primarily inspired by Intel's Larrabee, although the ISA is substantially different, probably being closer to that of the Cray-1.  The micro-architecture is similar to Sun's Niagara architecture, which has many  very simple single issue pipelines, each with multiple hardware threads.

The processor has two sets of registers. The first are 32 32-bit scalar registers, each which can hold either a single precision floating point value or a two's complement signed integer. The format is implicitly determined by the instruction types. Register 31 is a special register that represents the current program counter.  This can be used to do PC relative addressing similar to the ARM, and will cause a branch when used as a destination (which allows complex operations like jumping to an offset stored in a table).

The second set of register are vector registers.  Each vector holds 16 32-bit values, which, like the scalar registers can hold a floating point or integer value.  The objective of using the same register file for both floating point and integer values is to avoid duplicating multiplexing logic in the decode stage.  This processor also uses a unified pipeline. Unlike other processor architectures which often have separate vector and scalar pipelines, scalar operations are simply pushed down the lowest lane of the vector pipeline.  This also allows easily combining scalar and vector operands.

This processor is a load-store architecture, meaning arithmetic operations can only take place on register values, and a separate set of instructions is used to transfer values between memory and registers.

# Assembly syntax

The assembler uses an algebraic syntax, similar to that used by the SHARC DSP family assembler.  These are functionally equivalent to the standard ternary forms and are mostly used just to enhance readability.  

Register names consist of a width specifier, a type specifier, and an index.  The width can be 's' for scalar or 'v' for vector.  The type specifier is 'i' for signed integer, 'u' for unsigned integer and 'f' for floating point.  Note that the type specifier just tells the assembler which instruction to use in certain ambiguous instruction types and do not refer to a separate register.  For example, f12 and i12 are the same register.  's' and 'i' are implicitly assumed if not specified, but you must have at least one specifier in front of the index.

## Arithmetic
Standard arithmetic operations have a destination and one or two source operations.  For example, to add two scalar registers:

    s1 = s2 + s3

It is possible to perform operations on two vectors.  Each of the 16 lanes of the registers will have the operation performed on it.  It is useful to note that the vector and scalar versions of an instruction use the same instruction format and most of the same decoding logic, and so most operations are available for both operand types.  Because of this reuse, A vector operation may also use a scalar for the second operand:
  
    v1 = v2 + v3
    v4 = v5 + s2

In this case, the scalar value will be duplicated across all 16 lanes as if it were a vector register.  This avoids needing a separate instruction to broadcast scalar registers to vectors and also doesn't require allocating another vector register to hold the intermediate result.

Some operations use a functional syntax, for example:
  
    sf1 = floor(sf2)

An immediate value may be used as the second operand for integer operations:

    s1 = s2 + 27
    v1 = v2 + 13

Like the Cray and Larrabee architectures, it is possible to use a mask to control which lanes of a vector operation will receive results.  This is specified using curly bracket syntax:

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

It should be noted that the processor does not have a condition codes register, mainly because vector operations have 16 separate conditional results.  Instead, we use the MIPS approach of using scalar registers as a destination for compare results.  Vector comparisons use a similar form as other arithmetic operations, but are slightly different because they have a scalar destination register.  Each bit in the destination corresponds to one lane.  For example:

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

## Memory accesses

Memory accesses are denoted with array notation:

   mem_l[s1] = s2

This will store a long into the address pointed to by s1.  the letter after the underscore specifies a width:
   l - long
   s - short (16-bits)  
   b - byte (8-bits)

Loads may be performed similarly:
  
    s3 = mem_b[s2]

Which will load a byte value.  It is also possible to specify an immediate offset:
 
    s4 = mem_b[s5 + 12]

Note that memory values that are less than 32 bits will be sign extended unless the destination register is explicitly specified as unsigned:

    u4 = mem_b[s5 + 12]

PC relative addressing can be used by specifying a label address:

            s5 = mem_l[mylabel]

    mylabel .long 0x1234567

The assembler will compute the relative offset from the instruction and the label, then synthesize an instruction:

    s5 = mem_l[pc + <offset>]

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



## Branching

Note that moving any value to the program counter will cause a branch to that address.  However, we also have an explicit branch instruction:

  * It has a larger range than immediate operations
  * It allows conditional branch types (since the processor does not support predication for scalar operations).  Even with that, things like ball are possible.

There are four types of branch instructions.  As noted earlier, there is no condition codes register, so we behave somewhat like MIPs, using a source scalar register to determine behavior:

 * goto dest- an unconditional branch using a PC relative address
 * if all(reg) goto dest - If all of the low 16 bits in a register are set, branch.  
 * if !reg goto dest - Branch if a register is zero
 * if reg goto dest - Branch if a register is non-zero
 * call - Branch to address unconditionally, but store the return address into r30.

all() is useful for performing parallel conditional execution.  We can skip clauses that would otherwise execute in parallel with predication.
