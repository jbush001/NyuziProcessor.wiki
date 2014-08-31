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

The hardware does not track whether a register contains a floating point or integer value. Rather, instructions implicitly denote operand types.

This processor is a load-store (RISC) architecture. Arithmetic operations can only take place on register values, and a separate set of instructions transfer values between memory and registers.

## Arithmetic

Standard arithmetic operations have a destination and one or two source operations.  For example, to add scalar register 2 to scalar register 3 and store the result in register 1:

```asm
    add_i s1, s2, s3
```

Vector operations will be applied independently to each of the 16 lanes of the registers. A vector operation may use a scalar for the second operand. In that case, the scalar value will be duplicated across all 16 elements. This avoids separate instruction to broadcast scalar registers to vectors and also doesn't require allocating another vector register to hold the intermediate result:

```asm  
    add_i v1, v2, v3
    add_i v4, v5, s2
```

An immediate value may be used as the second operand for integer operations:

```asm
    add_i s1, s2, 27
    add_i v1, v2, 13
```

It is possible to specify a mask register to control which lanes a vector operation will update. This is done by adding the _mask suffix to the instruction and specifying the mask register as the second parameter. Scalar registers are used as mask sources.

```asm
    add_i_mask v1, s2, v2, v3
```

Each bit in the mask valid corresponds to one lane in the vector register (only the lowest 16 bits of the register are used).  A 1 bit in the mask will cause the result to be written to the corresponding lane in the destination register.  A 0 bit will cause it not to be written: the register lane will retain the value it had before the operation was performed.  

For example:

![Instruction Ref](predication.png)

Comparison results are stored in scalar registers. This is true also for vector comparisons, where each bit in the destination corresponds to one lane.  For example:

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
    cmpgt_i    s1, v1, v2
    mul_i_mask v3, s1, v2, 2
    xor        s1, s1, -1
    mul_i_mask v2, s1, v3, 2
```

This runs both clauses of the if construct, using masks to selectively apply the results.  Conditionals can be nested by using multiple mask registers.

## Memory access

There are two vector addressing modes. A block load uses a scalar base pointer and loads 16 contiguous 32-bit values from the memory address specified.  An optinal offset may will be added to the scalar register before load.  The memory address must be aligned on a multiple of the vector size (64 bytes). For example:

```asm   
    load_v v1, 4(s6)
```

Which is equivalent to the following pseudocode:

```c
    for lane = 15 to 0
         v1[lane] = mem[s6 + (15 - lane) * 4 + immediate offset]
```

A scatter/gather memory access will use each lane of a source vector as a pointer for the equivalent lane in the src/dest register.  An immediate offset may be added to each one:

```asm
    load_gath v1, 12(v2)
```

Which is equivalent to:

```c   
    for lane = 15 to 0
        v1[lane] = mem[v2[lane] + immediate offset]
```

Vectors do not allow loading 8 or 16 bit values into lanes. Masks may be used for vector loads and stores, similar to arithmetic instructions above.  

### Atomic operations

Synchronized load/store instructions support multi-processor synchronization (these are sometimes referred to as load linked/store conditional in other architectures).  When a synchronized load is performed, the L2 cache will record the address of the load. A subsequent synchronized store checks that the cache line has not been written to by any other threads since the load instruction.  If it has, the store will not occur and 0 will be put into in the 'source' register.  Otherwise, it will store to the cache and put a 1 into the source register.  The synchronized load instruction uses the _sync suffix

```asm
    load_sync s0, 12(s1) 
```

And the synchronized store instruction looks like this:

```asm
    store_sync s3, (s1)
```

s3 will be updated as a side effect of this instruction depending on success.

### Control Registers

A control register move behaves like a memory reference. Control registers can only be moved directly into or out of a scalar register and cannot be used as parameters for other instruction types.  There are 32 control registers.

```asm
    setcr s10, 12
    getcr s8, 30
```

Control registers have special, system specific functions like getting the currently running thread ID. These are described on the [[Instruction Reference]] page.

## Control Flow

 The processor uses a source scalar register to determine behavior for conditional branches:

 * goto dest- an unconditional branch using a PC relative address
 * btrue reg, dest - Branch if a register is non-zero
 * bfalse reg, dest - Branch if a register is zero
 * ball reg, dest - If all of the low 16 bits in a register are set, branch.  
 * bnall reg, dest - If all of the low 16 bits in a register are not set, branch.  
 * call - Branch to address unconditionally, but store the return address into r30.

ball/bnall are useful for performing parallel conditional execution.  We can skip clauses that would otherwise execute in parallel with predication. 

Moving any value to the program counter will cause a branch to that address.