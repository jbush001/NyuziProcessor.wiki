A port of the [LLVM](http://llvm.org/) backend targets this architecture and supports both scalar and vector operations. The LLVM infrastructure is flexible and can be used as a backend for any language. However, focus is currently on the clang C/C++ compiler. The port is based on LLVM trunk and supports many recent features like C++11. 

The following features are not yet supported:
* Exceptions
* Thread local storage (__thread variable attribute)

There is not a standard library (STL or otherwise) port yet, so any needed functions needed to be specifically included.

The compiler exposes low level vector instructions directly using GCC syntax [http://gcc.gnu.org/onlinedocs/gcc/Vector-Extensions.html](http://gcc.gnu.org/onlinedocs/gcc/Vector-Extensions.html).  Vectors may be declared using the 'vector_size attribute':

```c++
typedef int veci16 __attribute__ ((vector_size(16 * sizeof(int))));
typedef float vecf16 __attribute__ ((vector_size(16 * sizeof(float))));
```

Like other primitive types, vectors can be used as local variables, global variables, parameters, or struct/class members, and will utilize registers wherever possible.

Basic operations may be performed directly on these values.  For example, two vectors may be added:

```c++
    veci16 foo;
    veci16 bar;
    veci16 baz;
...
    foo = bar + baz;
```

Individual elements of a vector can be set/read using the array operator.  

```c++
    veci16 foo;
    int total;
    for (int i = 0; i < 16; i++)
    {
        total += foo[i];
        foo[i] += i;
    }
```
Vectors may initialized using curly bracket syntax. These will either be allocated in the constant pool or built automatically using masked transfers by the compiler.

```c++

  const veci16 steps = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 };

...

  int a, b, c, d;
  veci16 values = { a, b, c, d, a, b, c, d, a, b, c, d, a, b, c, d };
```

The GCC syntax supports mixing scalar and vector values, but clang will return an error if you try this:

```c++
    veci16 foo;
    int bar;
    veci16 baz;

    foo = baz + bar;
```

<pre>
error: can't convert between vector values of different size
      ('int' and 'veci16')
</pre>

However, there are 'makevector' builtins that will promote a scalar to a vector: 

```c++
    veci16 foo;
    int bar;
    veci16 baz;

    foo = baz + __builtin_vp_makevectori(bar);
```

Note that the makevector builtins are hints to the compiler. The compiler will automatically recognize when mixed vector/scalar instruction forms can be used and generate the appropriate code.  For example:

```asm
	add.i v0, v0, s0
```

It should be noted that there is a little weirdness around conversions.  Consider the following code:

```c++
    veci16 i;
    vecf16 f;

    f = i;
```

If these were scalar types, this would be an integer to floating point conversion (eg. 1 would become 1.0).  However, because they are vectors are treated as a bitcast. This is apparently intended behavior. All of the conversations I've seen on it suggest this was a related to AltiVec support in GCC. This can be worked around by using the intrinsics: __builtin_vp_vftoi and __builtin_vp_vitof.

The GCC syntax supports vector comparisons which result in another vector type.  This is not natively supported on this processor architecture, which instead uses bitmasks stored in scalar registers (the native operator behavior is emulated by emitting masked move instructions). Builtins have been added to support the native bitmask comparisons (f is for floats, i is for ints).  

Built-in functions
```c++
int __builtin_vp_read_control_reg(int index);
void __builtin_vp_write_control_reg(int index, int value);
veci16 __builtin_vp_vector_mixi(int mask, veci16 a, veci16 b);
vecf16 __builtin_vp_vector_mixf(int mask, vecf16 a, vecf16 b);
veci16 __builtin_vp_shufflei(veci16 sourceVector, veci16 laneIndices);
vecf16 __builtin_vp_shufflef(vecf16 sourceVector, veci16 laneIndices);
veci16 __builtin_vp_gather_loadi(veci16 sourcePtrs); 
veci16 __builtin_vp_gather_loadi_masked(veci16 sourcePtrs, int mask);
veci16 __builtin_vp_gather_loadf(veci16 pointers);
veci16 __builtin_vp_gather_loadf_masked(veci16 pointers, int mask);
void __builtin_vp_scatter_storei(veci16 destPtrs, veci16 sourceValue);
void __builtin_vp_scatter_storei_masked(veci16 destPtrs, veci16 sourceValue, int mask);
void __builtin_vp_scatter_storef(veci16 destPtrs, vecf16 sourceValue);
void __builtin_vp_scatter_storef_masked(veci16 destPtrs, vecf16 sourceValue, int mask);
veci16 __builtin_vp_block_loadi_masked(veci16 *source, int mask);
vecf16 __builtin_vp_block_loadf_masked(vecf16 *source, int mask);
void __builtin_vp_block_storei_masked(veci16 *dest, veci16 values, int mask);
void __builtin_vp_block_storef_masked(vecf16 *dest, vecf16 values, int mask);
veci16 __builtin_vp_makevectori(int scalarVal);
vecf16 __builtin_vp_makevectorf(float scalarVal);
int __builtin_vp_mask_cmpi_ugt(veci16 a, veci16 b);
int __builtin_vp_mask_cmpi_uge(veci16 a, veci16 b);
int __builtin_vp_mask_cmpi_ult(veci16 a, veci16 b);
int __builtin_vp_mask_cmpi_ule(veci16 a, veci16 b);
int __builtin_vp_mask_cmpi_sgt(veci16 a, veci16 b);
int __builtin_vp_mask_cmpi_sge(veci16 a, veci16 b);
int __builtin_vp_mask_cmpi_slt(veci16 a, veci16 b);
int __builtin_vp_mask_cmpi_sle(veci16 a, veci16 b);
int __builtin_vp_mask_cmpi_eq(veci16 a, veci16 b);
int __builtin_vp_mask_cmpi_ne(veci16 a, veci16 b);
int __builtin_vp_mask_cmpf_gt(vecf16 a, vecf16 b);
int __builtin_vp_mask_cmpf_ge(vecf16 a, vecf16 b);
int __builtin_vp_mask_cmpf_lt(vecf16 a, vecf16 b);
int __builtin_vp_mask_cmpf_le(vecf16 a, vecf16 b);
int __builtin_vp_mask_cmpf_eq(vecf16 a, vecf16 b);
int __builtin_vp_mask_cmpf_ne(vecf16 a, vecf16 b);
vecf16 __builtin_vp_vitof(veci16 src);
veci16 __builtin_vp_vftoi(vecf16 src);
```

Inline assembler statements are available, with the 'v' constraint used for vector operands, for example:
```c++
asm("dflush %0" : : "r" (address));
```

Predicated instruction are supported using two very powerful compiler builtins: __builtin_vp_vector_mixf and __builtin_vp_vector_mixi functions.  Each one takes a mask and two vectors.  Each of the low 16 bits in the mask selects whether the vector lane value comes from the first variable or the second (a 1 bit pulls from the first, a 0 from the second). These are pseudo-instructions; they compiler will automatically insert predicated instructions wherever it can (especially if the second source is also the destination of the instruction).  For example:

```c++
   vecf16 a = __builtin_vp_vector_mixf(mask, a + b, a);
```

Will generate a single instruction:

```asm
   add.f.mask v0, s0, v0, v1
```
__builtin_vp_shuffle instruction allows rearranging vector contents.  It takes two vectors, one which is a source vector and the second is a set of indices (0-15) into the first.

The LLVM toolchain does have support for auto-vectorization.  However, the backend for this processor doesn't enable it for the most part. The focus is more on explicit vectorization in code.

## Disassembler

It is often useful to see a disassembly of the complete executable to debug certain processor issues.  The llvm-objdump command is capable of doing this with the ELF output files from the compiler.  During disassembly, it is common to see a message about invalid instruction encoding:
<pre>
     3e8:	e0 03 ff c0                                  	move pc, link
llvm-objdump: warning: invalid instruction encoding
     3f0:	f1 f0 f0 f0                                  	load.v.mask v7, fp, 481(s17)
     3f4:	44 08 00 00                                  	or s2, s4, 2
llvm-objdump: warning: invalid instruction encoding
     3fc:	88 08 00 00                                  	or s4, s8, 2

_Z7testKeyPKc:
     400:	bd 03 01 03                                  	sub.i sp, sp, 64
</pre>

This is not actually an error.  The "instructions" it is trying to decode are actually part of the constant data pool for the next function.  It generally occurs after the 'move pc, link' instruction (which is the end of the last function) and the begin label for the next instruction.

## ABI/Code Generation Notes

* The first 8 function arguments are passed in registers. Any subsequent ones are pushed on the stack (this is true for both vector and scalar arguments)
* If a function is has variable number of arguments, then **all** arguments will be pushed on the stack. Many ABIs define variadic functions so that they will work even if the caller doesn't know they are variadic (when a function is implicitly declared). For example, the MIPS ABI will still pass the first _n_ values in registers, but the called function will copy them into stack slots.  Unfortunately, we can't do something like that with this architecture because we don't know whether the parameters are scalar or vector when generating the prologue of the callee. Variadic functions are a messy hack anyway, in my opinion, so this is available for printf, but not encouraged for general use.
* Scalar regs 24-27 are callee saved.  Vector reg 26-31 are callee saved.  The others are caller save.
* s28 is used as a frame pointer for function calls when needed (most of the time it isn't; it only is if the frame or return address is taken with __builtin_frame_address and __builtin_return_address intrinsics or if the function uses variable sized stack allocations)
* s29 is used as the stack pointer, which is 64 byte (vector width) aligned.
* the 'double' type is defined to be 32-bits wide and is actually a IEEE single precision float. This is because there is no hardware support for double precision floating point.  While not usual, this is technically spec compliant.
* The backend does not support position independent code. PIC code is useful for shared libraries that are shared among multiple processes, but since the processor does not support multiple address spaces, it is not really necessary.
* Constants (global addresses, floating point values, large integers, and vector values) are stored immediately before the function they are referenced in, and are loaded using PC relative addressing.
* Switch statements emit jump tables in-line, after the branch instruction. 
```asm
  shl s0, s0, 2        ; Multiply switch expression by table entry size (4)
  lea s2, LJTI0_0      ; Load the address of the jump table.  This turns into add.i s2, pc, offset to label
  add.i s0, s2, s0     ; Add base of address with offset
  load.32 pc, ( s0 )   ; load table entry directly into program counter, branching
LJTI0_0:               ; This is the jump table.
  .word LBB0_1         ; case label 1, etc...
  .word LBB0_2
  .word LBB0_3
  .word LBB0_4
```
* Integer modulus and division are not supported in hardware and generate calls to library functions __udivsi3, __divsi3, __umodsi3, and __modsi3, which must be defined in the target executable when used (there isn't yet a compiler runtime library that is automatically linked in).
* Floating point division operations generate code to do a reciprocal estimate instruction followed by two Newton-Raphson iterations, 7 instructions total. 

## Other toolchain notes

The elf2hex tool builds images that can be loaded by the Verilog simulator:
- It creates a flag memory representation with the segments at their proper addresses, memory cleared out appropriately, etc.
- The linker in the toolchain (LLD) does not support linker scripts, and consequently doesn't have the ability to directly build a boot image with a reset vector at address zero.  The elf2hex tool hacks around this by inserting a jump instruction at address 0 to the address of the program. This clobbers part of the ELF header, which is unused in this configuration.