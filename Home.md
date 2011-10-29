# Overview

This project is an embedded, parallel vector processor, suitable for general purpose parallel processing or visual computing.  It is primarily inspired by Larrabee, although the ISA is substantially different, probably being closer to the Cray-1.  Architecturally, this is inspired by Sun's Niagara architecture, which has many  very simple single issue pipelines, each with multiple threads.

This core has two sets of registers. The first are 32 32-bit scalar registers, each which can hold either a single precision floating point value or a 32-bit two's complement signed integer. The format is implicitly determined by the instruction types. Register 31 is a special register that represents the current program counter.  This can be used to do PC relative addressing similar to the ARM, and will cause a branch when used as a destination (which allows more complex operations like jumping to an offset in a table).

The second set of register are vector registers.  Each vector holds 16 32-bit values, which, like the scalar registers can hold a floating point or integer value.  The objective of using the same register file for both floating point and integer values is to avoid duplicating multiplexing logic in the decode stage.  This processor also uses a unified pipeline. Unlike other processor architectures which often have separate vector and scalar pipelines, scalar operations are simply pushed down the lowest lane of the vector pipeline.  This also allows easily combining scalar and vector operands.

This processor is a load-store architecture, meaning arithmetic operations can only take place on register values, and a separate set of instructions is used to transfer values between memory and registers.

# Addressing Modes

In this documentation, we will use an algebraic assembly language form, similar to that used by the SHARC DSP family.  These are functionally equivalent to the standard ternary forms and are mostly used just to enhance readibility.  Register names consist of a width specifier, a type specifier, and an index.  The width can be 's' for scalar or 'v' for vector.  The type specifier is 'i' for integer and 'f' for floating point (note that the f12 and i12 are the same register, the type is just a hint to the assembler which type of operation should be used).  's' and 'i' are implicitly assumed if not specified, but you must have at least one specifier in front of the index.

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

## Memory accesses



