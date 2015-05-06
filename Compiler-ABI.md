A port of the [LLVM](http://llvm.org/) backend targets this architecture and supports both scalar and vector operations. The LLVM infrastructure is flexible and can be used as a backend for any language. However, focus is currently on the clang C/C++ compiler. The port is based on LLVM trunk and supports many recent features up to  C++1z (http://clang.llvm.org/cxx_status.html)

It does not support the following:
* Exceptions
* Thread local storage (__thread variable attribute)

There is not a C++ standard library (STL, etc) port yet.

\_\_NYUZI\_\_ is defined by the preprocessor when compiling using this toolchain.

## Inline assembly

Inline assembler statements are available using GCC's extended assembler syntax (http://www.ibiblio.org/gferg/ldp/GCC-Inline-Assembly-HOWTO.html). The 'v' constraint used for vector operands and 'r' is for scalar operands, for example:
```c++
asm("dflush %0" : : "r" (address));
```

## Vector Support

The compiler exposes low level vector instructions directly using GCC syntax [http://gcc.gnu.org/onlinedocs/gcc/Vector-Extensions.html](http://gcc.gnu.org/onlinedocs/gcc/Vector-Extensions.html).  Vectors are declared using the 'vector_size attribute':

```c++
typedef int veci16 __attribute__ ((vector_size(16 * sizeof(int))));
typedef float vecf16 __attribute__ ((vector_size(16 * sizeof(float))));
```

Vectors are first class types that can be used as local variables, global variables, parameters, or struct/class members. They utilize registers wherever possible.

**If a vector is a member of the structure, that structure must be aligned on a 64 byte multiple.**  
- The compiler will ensure the member is internally aligned on the proper boundary within the structure.
- The compiler will also ensure structures allocated on the stack or as local variables will be aligned 
so the structure members are aligned.
- However, if a structure is heap allocated, alignment is out of control of the compiler and must be handled in the heap implementation.

Standard arithmetic operators are available for vector operations.  For example, two vectors are are added:

```c++
    veci16 foo;
    veci16 bar;
    veci16 baz;
...
    foo = bar + baz;
```

Individual elements of a vector are set/read using the array operator:  

```c++
    veci16 foo;
    int total;
    for (int i = 0; i < 16; i++)
    {
        total += foo[i];
        foo[i] += i;
    }
```
Vectors are initialized using curly bracket syntax. These are either allocated in the constant pool or built using masked transfers by the compiler.

```c++

  const veci16 steps = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 };

...

  int a, b, c, d;
  veci16 values = { a, b, c, d, a, b, c, d, a, b, c, d, a, b, c, d };
```

Although GCC supports mixing scalar and vector values, clang returns an error if you try this:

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

However, 'makevector' builtins promote a scalar to a vector: 

```c++
    veci16 foo;
    int bar;
    veci16 baz;

    foo = baz + __builtin_nyuzi_makevectori(bar);
```

The makevector builtins do not necessarily emit instructions, but are hints to the compiler. The compiler recognizes when mixed vector/scalar instruction forms can be used and generates appropriate code.  For example:

```asm
	add_i v0, v0, s0
```

There is weirdness around conversions.  Consider the following code:

```c++
    veci16 i;
    vecf16 f;

    f = i;
```

If these were scalar types, this would cause an integer to floating point conversion (eg. 1 would become 1.0).  However, because they are vectors are treated as a bitcast. This is apparently intended. All of the conversations I've seen on it suggest this was a related to AltiVec support in GCC. This can be worked around by using the intrinsic: __builtin_convertvector:

    vecu16_t a;
    vecf16_t b = __builtin_convertvector(a, vecf16_t);

The GCC syntax supports vector comparisons which result in another vector type.  This is not natively supported by this processor architecture, which instead uses bitmasks stored in scalar registers (the compiler emulates this behavior with masked move instructions). Builtins have been added to support the native bitmask comparisons (f is for floats, i is for ints).  

Predicated instructions are supported using two flexible compiler builtins: __builtin_nyuzi_vector_mixf and __builtin_nyuzi_vector_mixi functions.  Each one takes a mask and two vectors.  Each of the low 16 bits in the mask selects whether the vector lane value comes from the first variable or the second (a 1 bit pulls from the first, a 0 from the second). These builtins don't necessarily emit instructions; they compiler inserts predicated instructions where possible.  For example:

```c++
   vecf16 a = __builtin_nyuzi_vector_mixf(mask, a + b, a);
```

Generates a single instruction:

```asm
   add_f_mask v0, s0, v0, v1
```
__builtin_nyuzi_shuffle instruction allows rearranging vector contents.  It takes two vectors, one which is a source vector and the second is a set of indices (0-15) into the first.

The LLVM toolchain supports auto-vectorization, but the backend for this processor mostly doesn't. The focus is more on explicit vectorization in code.

## Built-in functions

```c++
int __builtin_nyuzi_read_control_reg(int index);
void __builtin_nyuzi_write_control_reg(int index, int value);
veci16 __builtin_nyuzi_vector_mixi(int mask, veci16 a, veci16 b);
vecf16 __builtin_nyuzi_vector_mixf(int mask, vecf16 a, vecf16 b);
veci16 __builtin_nyuzi_shufflei(veci16 sourceVector, veci16 laneIndices);
vecf16 __builtin_nyuzi_shufflef(vecf16 sourceVector, veci16 laneIndices);
veci16 __builtin_nyuzi_gather_loadi(veci16 sourcePtrs); 
veci16 __builtin_nyuzi_gather_loadi_masked(veci16 sourcePtrs, int mask);
veci16 __builtin_nyuzi_gather_loadf(veci16 pointers);
veci16 __builtin_nyuzi_gather_loadf_masked(veci16 pointers, int mask);
void __builtin_nyuzi_scatter_storei(veci16 destPtrs, veci16 sourceValue);
void __builtin_nyuzi_scatter_storei_masked(veci16 destPtrs, veci16 sourceValue, int mask);
void __builtin_nyuzi_scatter_storef(veci16 destPtrs, vecf16 sourceValue);
void __builtin_nyuzi_scatter_storef_masked(veci16 destPtrs, vecf16 sourceValue, int mask);
veci16 __builtin_nyuzi_block_loadi_masked(veci16 *source, int mask);
vecf16 __builtin_nyuzi_block_loadf_masked(vecf16 *source, int mask);
void __builtin_nyuzi_block_storei_masked(veci16 *dest, veci16 values, int mask);
void __builtin_nyuzi_block_storef_masked(vecf16 *dest, vecf16 values, int mask);
veci16 __builtin_nyuzi_makevectori(int scalarVal);
vecf16 __builtin_nyuzi_makevectorf(float scalarVal);
int __builtin_nyuzi_mask_cmpi_ugt(veci16 a, veci16 b);
int __builtin_nyuzi_mask_cmpi_uge(veci16 a, veci16 b);
int __builtin_nyuzi_mask_cmpi_ult(veci16 a, veci16 b);
int __builtin_nyuzi_mask_cmpi_ule(veci16 a, veci16 b);
int __builtin_nyuzi_mask_cmpi_sgt(veci16 a, veci16 b);
int __builtin_nyuzi_mask_cmpi_sge(veci16 a, veci16 b);
int __builtin_nyuzi_mask_cmpi_slt(veci16 a, veci16 b);
int __builtin_nyuzi_mask_cmpi_sle(veci16 a, veci16 b);
int __builtin_nyuzi_mask_cmpi_eq(veci16 a, veci16 b);
int __builtin_nyuzi_mask_cmpi_ne(veci16 a, veci16 b);
int __builtin_nyuzi_mask_cmpf_gt(vecf16 a, vecf16 b);
int __builtin_nyuzi_mask_cmpf_ge(vecf16 a, vecf16 b);
int __builtin_nyuzi_mask_cmpf_lt(vecf16 a, vecf16 b);
int __builtin_nyuzi_mask_cmpf_le(vecf16 a, vecf16 b);
int __builtin_nyuzi_mask_cmpf_eq(vecf16 a, vecf16 b);
int __builtin_nyuzi_mask_cmpf_ne(vecf16 a, vecf16 b);
```

## Disassembler

It is often useful to see a disassembly of the complete executable to debug certain processor issues.  The llvm-objdump command is capable of doing this with the ELF output files from the compiler.  During disassembly, it is common to see a message about invalid instruction encoding:
<pre>
     3e8:	e0 03 ff c0                                  	move pc, ra
llvm-objdump: warning: invalid instruction encoding
     3f0:	f1 f0 f0 f0                                  	load_v_mask v7, fp, 481(s17)
     3f4:	44 08 00 00                                  	or s2, s4, 2
llvm-objdump: warning: invalid instruction encoding
     3fc:	88 08 00 00                                  	or s4, s8, 2

_Z7testKeyPKc:
     400:	bd 03 01 03                                  	sub_i sp, sp, 64
</pre>

This is not actually an error.  The "instructions" it is trying to decode are actually part of the constant data pool at the beginning of the next function.  It generally occurs after the 'move pc, ra' instruction (which is the end of the last function) and the begin label for the next instruction.

## ABI/Code Generation

| type | size |
|----|----|
| char | 1 byte |
| short | 2 bytes |
| int | 4 bytes |
| long | 4 bytes |
| long long | 8 bytes |
| void* | 4 bytes |
| float | 4 bytes |
| double | 4 bytes (see below) |

* The first 8 scalar and vector function arguments are passed in registers. Subsequent arguments are pushed on the stack in order, aligned by size.
* If a function is has variable number of arguments, then all arguments are pushed on the stack as above.
* When a struct is returned by value, the caller reserves space for the result in its own stack frame and passes the address of that region in s0.  The parameters of the function then start at s1.
* Scalar regs 24-27 are callee saved.  Vector regs 26-31 are callee save.  The others are caller save.
* s28 is used as a frame pointer for function calls when needed. Most of the time it isn't; it only is if the frame or return address is taken with __builtin_frame_address and __builtin_return_address intrinsics or if the function uses variable sized stack allocations.
* s29 is used as the stack pointer, which is 64 byte (vector width) aligned.
* the 'double' type is defined to be 32-bits wide and is actually a IEEE single precision float. This is because there is no hardware support for double precision floating point and the compiler defaults to double for many operations.  While unusual, this is technically spec compliant.
* The backend does not support position independent code (PIC). PIC is useful for shared libraries that are shared among multiple processes, but since the processor does not support multiple address spaces, it is currently not necessary.
* Constants (global addresses, floating point values, large integers, and vector values) are stored immediately before the function they are referenced in, and are loaded using PC relative addressing.
* Integer modulus and division are not supported in hardware and generate calls to library functions __udivsi3, __divsi3, __umodsi3, and __modsi3, which must be defined in the target executable when used. There isn't yet a standard compiler runtime library that is linked by default (these are defined in libc)
* Floating point division operations generate code to do a reciprocal estimate instruction followed by two Newton-Raphson iterations, 7 instructions total. 

## Other tools

The elf2hex tool builds images that can be loaded by the Verilog simulator:
- It unpacks the ELF file into a flat memory representation with the segments at their proper addresses, memory cleared out appropriately, etc.
- It clobbers the first word of the ELF header (which is unused) with a jump instruction to the start address. I've recently switched from the LLD linker to MCLinker, which supports linker scripts. In the future, I'd like to use a linker script to remove the ELF header and remove the need for this.