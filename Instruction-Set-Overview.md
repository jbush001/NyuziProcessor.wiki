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

# Assembly syntax

The assembler (and the examples below) use an algebraic syntax, similar to that used by the SHARC DSP family assembler.  These are functionally equivalent to the traditional mnemonic/operand forms and are mostly used just to enhance readability.  For example, the following code adds the values in scalar registers 1 & 2 and stores the result in scalar register 0:

<pre>
s0 = s1 + s2
</pre>  

Register names consist of one or more type characters and an index.  Type characters can include:
- Data type: 'i' for signed integer, 'u' for unsigned integer, 'f' for floating point
- Register type: 'v' for vector, 's' for scalar.

's' and 'i' are implicitly assumed if not specified, but you must have at least one specifier in front of the index.

Note that the data type specifier just tells the assembler which instruction to use in certain cases and does not refer to a separate register.  For example, f12 and i12 are the same register, but an operation that uses f12 as an operand will treat it as floating point, where an one that use i12 will treat it as an integer.  Likewise, using the 'u' flag will inhibit sign extension for instructions that would normally do that.

Labels can be defined by using an identifier with a colon on the end. A label is basically an alias to the program counter at that location in the source and can be used as branch target or data address.  For example:

<pre>
looptop:    foo = mem_l[data]
            goto looptop
data:       .word 1
</pre>

The assembler directives .enterscope and .exitscope allow creating a private symbol namespace.  Symbols inside a scope are not visible outside it and may also shadow symbols from the external scope.  Scopes may be nested multiple-levels deep.  Scopes are useful for creating labels that are only visible inside functions or macros (and thus unlikely to conflict with labels defined elsewhere).  Symbols references are searched from the innermost scope outward, unless they are prefixed with @ operator, which searches the global scope.

Comments begin with ; character

Constants can be defined by assigning a constant expression to them:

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
<tr><td>.saveregs r<i>a</i> [, r<i>b</i>... ]<td>Save registers on the stack and adjust stack pointer 
<tr><td>.restoreregs r<i>a</i> [, r<i>b</i>... ]<td>Restores registers from the stack and adjust stack pointer 
<tr><td>.emitliteralpool<td>Emits literal pool values (described below)
</table>

## Literal Pool

The assembler provides a mechanism to load large values (either constants or addresses of global variables) called a literal pool.  The following two forms will emit literal pool references:

<pre>
    s0 = &label1
    s1 = 0xdeadbeef
</pre>

_Note that if the constant will fit into the immediate field of a type B instruction, it will avoid emitting a literal pool reference_

Constant values will be emitted when the .emitliteralpool pseudo op is invoked.  This should be emitted in a place that code doesn't flow through (for example, after the epilogue of a function).  At the place where the reference occurs, a PC relative load will be emitted:

    s0 = mem_l[pc + <offset to literal pool entry>]

## Arithmetic

Standard arithmetic operations have a destination and one or two source operations.  For example, to add scalar register 2 to scalar register 3 and store the result in register 1:

    s1 = s2 + s3

It is possible to perform operations on two vectors.  The operation will be applied independently to each of the 16 lanes of the registers. A vector operation may also use a scalar for the second operand:
  
    v1 = v2 + v3
    v4 = v5 + s2

In this case, the scalar value will be duplicated across all 16 elements. This avoids requiring a separate instruction to broadcast scalar registers to vectors and also doesn't require allocating another vector register to hold the intermediate result.

Some operations use a functional syntax, for example:
  
    sf1 = floor(sf2)

An immediate value may be used as the second operand for integer operations:

    s1 = s2 + 27
    v1 = v2 + 13

Like many other vector architectures, it is possible to use a mask register to control which lanes of a vector operation will be updated by the operation. This is done by specifying a mask register in curly brackets. Unlike most other vector architectures, which have a separate set of mask registers, we simply use normal scalar registers as mask sources, which eliminates the need for a separate set of instructions to deal with the mask registers.

    v1{s2} = v2 + v3

Each bit in the mask register corresponds to one lane in the vector register (only the lowest 16 bits of the register are used).  A 1 bit in the mask will cause the result to be written to the corresponding lane in the destination register.  A 0 bit will cause it not to be written: the register lane will retain the value it had before the operation was performed.  

For example:

![Instruction Ref](predication.png)

It is also possible to invert the meaning of the mask bits it by using the '~' character:

    v1{~s1} = v2

In this case, only lanes where the mask has a zero bit will be written.

The processor does not have a condition codes register. Instead, scalar registers are used to store comparison results.  Note that vector comparisons are a bit different than other types of vector arithmetic operations because they have a scalar destination register.  Each bit in the destination corresponds to one lane.  For example:

    s1 = v1 > v2

Conveniently, the results of comparisons can be used as masks, which allows SPMD (single program, multiple data) parallel execution of computation kernels.  For example, say we have the following high level construct:

    if (a > b)
       b = a * 2
    else
       a = b * 2 

If we want to run 16 instances of this in parallel (with each lane of the vector register holding a single instance of the program), we can do the following:

    s1 = v1 > v2
    v3{s1} = v2 * 2
    v2{~s1} = v3 * 2

We run both clauses of the if construct, using masks to selectively apply the results.  It is possible to use multiple mask registers to nest conditionals.

## Memory access

Memory accesses are denoted with array notation, using the keyword 'mem' with a type suffix. This example will store a 32-bit value from register s2 into the address pointed to by s1:

   mem_l[s1] = s2

The suffix after the underscore specifies a width:

   * l - long (32 bits)
   * s - short (16 bits)  
   * b - byte (8 bits)

Loads may be performed similarly, by putting the memory address on the right side of the expression:
  
    s3 = mem_b[s2]

Which will load a byte value.  It is also possible to specify an immediate offset:
 
    s4 = mem_b[s5 + 12]

Memory values that are less than 32 bits will be sign extended unless the destination register is explicitly specified as unsigned:

    u4 = mem_b[s5 + 12]

PC relative addressing can be used by specifying a label address:

            s5 = mem_l[mylabel]

    mylabel: .long 0x1234567

The assembler will compute the relative offset from the instruction and the label, then synthesize an instruction:

    s5 = mem_l[pc + <offset>]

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

The synchronized load/store instructions are used for multi-processor synchronization (these are sometimes referred to as load linked/store conditional in other architectures).  When a synchronized load is performed, the processor will record the address of the load. When a synchronized store is performed, it checks that the cache line has not been written to by any other strands since the load instruction.  If it has been modified, synchronized store will not perform the store and will put 0 in the 'source' register.  Otherwise, it will store to the cache and put a 1 into the source register.  The synchronized load instruction looks like this:

    s0 = mem_sync[s1 + imm] 

And the synchronized store instruction looks like this:

    mem_sync[s1] = s3

s3 will be updated as a side effect of this instruction depending on success.

For example, here is an atomic increment operation:

    ; r0 is the pointer to the value, r1 and r2 are used as a scratch pads
    ; r2 will return the value of the variable before the add
    atomic_inc:	        r1 = mem_sync[r0]
                        r2 = r1
                        r1 = r1 + 1
                        mem_sync[r0] = r1
                        if !r1 goto atomic_inc  ; if someone else updated it after we read it, try again...

### Control Registers

A control register move behaves similar to a memory reference. Control registers can only be moved directly into or out of a scalar register and cannot be used as parameters for other instruction types.  There are 32 control registers.

    cr12 = s10
    s11 = cr13

Control registers have special, system specific functions like getting the currently running strand ID. 

## Control Flow

Moving any value to the program counter will cause a branch to that address. As noted earlier, there is no condition codes register, so we use a source scalar register to determine behavior:

 * goto dest- an unconditional branch using a PC relative address
 * if reg goto dest - Branch if a register is non-zero
 * if !reg goto dest - Branch if a register is zero
 * if all(reg) goto dest - If all of the low 16 bits in a register are set, branch.  
 * if !all(reg) goto dest - If all of the low 16 bits in a register are not set, branch.  
 * call - Branch to address unconditionally, but store the return address into r30.

all() is useful for performing parallel conditional execution.  We can skip clauses that would otherwise execute in parallel with predication.