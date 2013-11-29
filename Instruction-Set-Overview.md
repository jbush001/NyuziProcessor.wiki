# Instruction Set Overview

The processor has two sets of registers. 

<ul>
  <li>32 scalar registers, each which can hold either a single precision floating point value or a 32-bit two's complement signed integer. 
  <ul>
    <li>Register 30 is used to store the return address from a function call.
    <li>Register 31 is the program counter. It can be used for PC relative addresing and will cause a branch when used as a destination.
  </ul>
  <li>32 vector registers, each holding 16 32-bit values, which, like the scalar registers can hold a floating point or integer value.  
</ul>

The hardware does not track whether a register contains a floating point or integer value.  Rather, instructions implicitly denote operand types. 

This processor is a load-store (aka RISC) architecture, meaning arithmetic operations can only take place on register values, and a separate set of instructions is used to transfer values between memory and registers.

## Arithmetic

Standard arithmetic operations have a destination and one or two source operations.  For example, to add scalar register 2 to scalar register 3 and store the result in register 1:

    add_i s1, s2, s3

It is possible to perform operations on two vectors.  The operation will be applied independently to each of the 16 lanes of the registers. A vector operation may also use a scalar for the second operand:
  
    add_i v1, v2, v3
    add_i v4, v5, s2

In this case, the scalar value will be duplicated across all 16 elements. This avoids requiring a separate instruction to broadcast scalar registers to vectors and also doesn't require allocating another vector register to hold the intermediate result.

An immediate value may be used as the second operand for integer operations:

    add_i s1, s2, 27
    add_i v1, v2, 13

Like many other vector architectures, it is possible to use a mask register to control which lanes of a vector operation will be updated by the operation. This is done by adding the _mask prefix and specifying the mask register as the second parameter. Unlike most other vector architectures, which have a separate set of mask registers, we simply use normal scalar registers as mask sources, which eliminates the need for a separate set of instructions to deal with the mask registers.

    add_i_mask v1, s2, v2, v3

Each bit in the mask register corresponds to one lane in the vector register (only the lowest 16 bits of the register are used).  A 1 bit in the mask will cause the result to be written to the corresponding lane in the destination register.  A 0 bit will cause it not to be written: the register lane will retain the value it had before the operation was performed.  

For example:

![Instruction Ref](predication.png)

It is also possible to invert the meaning of the mask bits it by using the _invmask prefix character:

    move_invmask v1, s1, v2

In this case, only lanes where the mask has a zero bit will be written.

The processor does not have a condition codes register. Instead, scalar registers are used to store comparison results.  Note that vector comparisons are a bit different than other types of vector arithmetic operations because they have a scalar destination register.  Each bit in the destination corresponds to one lane.  For example:

    setgt_i s1, v1, v2

Conveniently, the results of comparisons can be used as masks, which allows SPMD (single program, multiple data) parallel execution of computation kernels.  For example, say we have the following high level construct:

    if (a > b)
       b = a * 2
    else
       a = b * 2 

If we want to run 16 instances of this in parallel (with each lane of the vector register holding a single instance of the program), we can do the following:

    setgt_i s1, v1, v2
	 mul_i_mask v3, s1, v2, 2
	 mul_i_invmask v2, s1, v3, 2

We run both clauses of the if construct, using masks to selectively apply the results.  It is possible to use multiple mask registers to nest conditionals.

## Memory access

Vectors do not allow loading 8 or 16 bit values into lanes.  There are three vector addressing modes.  The first is a block load, which uses a scalar base pointer and will load 16 contiguous 32-bit values from the memory address specified.  An offset may be specified which will be added to the scalar register before load.  The memory address must be aligned on a multiple of the vector size (64 bytes), but the access will complete in a single cycle. For example:

    load_v v1, 4(s6)

Which is equivalent to the following pseudocode:

    for lane = 15 to 0
         v1[lane] = mem[s6 + (15 - lane) * 4 + immediate offset]

Strided loads allow specifying a distance between each element:

    load_strd v1, 12(s6)

Which is equivalent to:

    for lane = 15 to 0
         v1[lane] = mem[s6 + (15 - lane) * immediate offset]

Finally, a scatter/gather memory access will use each lane of a source vector as a pointer for the equivalent lane in the src/dest register.  An immediate offset may be added to each one:

    load_gath v1, 12(v2)

Which is equivalent to:

    for lane = 15 to 0
         v1[lane] = mem[v2[lane] + immediate offset]

(also support store_scat)

Strided and scatter/gather accesses require multiple machine cycles to complete.

Masks may also be used for vector loads and stores, which work similar to arithmetic instructions above.  

### Atomic operations

The synchronized load/store instructions are used for multi-processor synchronization (these are sometimes referred to as load linked/store conditional in other architectures).  When a synchronized load is performed, the processor will record the address of the load. When a synchronized store is performed, it checks that the cache line has not been written to by any other strands since the load instruction.  If it has been modified, synchronized store will not perform the store and will put 0 in the 'source' register.  Otherwise, it will store to the cache and put a 1 into the source register.  The synchronized load instruction uses the _sync prefix

    load_sync s0, 12(s1) 

And the synchronized store instruction looks like this:

    store_sync s3, (s1)

s3 will be updated as a side effect of this instruction depending on success.

### Control Registers

A control register move behaves similar to a memory reference. Control registers can only be moved directly into or out of a scalar register and cannot be used as parameters for other instruction types.  There are 32 control registers.

    setcr s10, 12
    getcr s8, 30

Control registers have special, system specific functions like getting the currently running strand ID. 

## Control Flow

Moving any value to the program counter will cause a branch to that address. As noted earlier, there is no condition codes register, so we use a source scalar register to determine behavior:

 * goto dest- an unconditional branch using a PC relative address
 * btrue reg, dest - Branch if a register is non-zero
 * bfalse reg, dest - Branch if a register is zero
 * ball reg, dest - If all of the low 16 bits in a register are set, branch.  
 * bnall reg, dest - If all of the low 16 bits in a register are not set, branch.  
 * call - Branch to address unconditionally, but store the return address into r30.

ball/bnall are useful for performing parallel conditional execution.  We can skip clauses that would otherwise execute in parallel with predication.