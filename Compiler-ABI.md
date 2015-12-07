An [LLVM](http://llvm.org/) backend generates code for this architecture and supports scalar and vector operations. The LLVM infrastructure can be a backend for any language, but focus is currently on the clang C/C++ compiler. The port is based on LLVM trunk and supports many recent features up to  C++1z (http://clang.llvm.org/cxx_status.html)

This backend does not support:
* Exceptions
* Thread local storage (__thread variable attribute)
* Position independent code

There is not a C++ standard library (STL, etc) port yet.

The compiler defines the preprocessor macro \_\_NYUZI\_\_ .

## Inline assembly

Inline assembler statements are available using GCC's extended assembler syntax (http://www.ibiblio.org/gferg/ldp/GCC-Inline-Assembly-HOWTO.html). The 'v' constraint used for vector operands and 'r' is for scalar operands, for example:
```c++
asm("store_v %0, (%1)" : : "v" (value), "r" (address));
```

## Vector Support

The compiler supports vector types using GCC syntax [http://gcc.gnu.org/onlinedocs/gcc/Vector-Extensions.html](http://gcc.gnu.org/onlinedocs/gcc/Vector-Extensions.html). The 'vector_size' attribute indicates vector types:

```c++
typedef int veci16 __attribute__ ((vector_size(16 * sizeof(int))));
typedef float vecf16 __attribute__ ((vector_size(16 * sizeof(float))));
```

Vectors are first class types that can be local variables, global variables, parameters, or struct/class members. They use registers wherever possible.

**If a vector is a member of the structure, you must align that structure on a 64 byte multiple.**  The compiler automatically aligns vector members within the structure, stack allocated local variables, and global variables. However, if a structure is heap allocated, the heap implementation must align it.

Standard arithmetic operators are available for vector operations. For example, to add two vectors:

```c++
    veci16 foo;
    veci16 bar;
    veci16 baz;
...
    foo = bar + baz;
```

Individual elements of a vector are set/read using the array operator. These compile to the `getlane` instruction and mask register moves. 

```c++
    veci16 foo;
    int total;
    for (int i = 0; i < 16; i++)
    {
        total += foo[i];
        foo[i] += i;
    }
```
Vectors can be initialized using curly bracket syntax. If the members are constant, this is loaded from the constant pool. 

```c++
  const veci16 steps = { 0, 1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 12, 13, 14, 15 };
```

You can also use non-constant members, in which case the compiler will generate a series of masked moves to load the vector.

```
  int a, b, c, d;
...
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

The makevector builtins do not necessarily emit instructions, but are hints to the compiler. The backend recognizes when it can use mixed vector/scalar instructions. For example:

```asm
    add_i v0, v0, s0
```

There is weirdness around floating point conversions. Consider the following code:

```c++
    veci16 i;
    vecf16 f;

    f = i;
```

If these were scalar types, this would cause an integer to floating point conversion (eg. 1 would become 1.0). However, because they are vectors it does a bitcast instead. This seems to be intentional. The discussion I've seen suggests this was a related to AltiVec support in GCC. The __builtin_convertvector intrinsic can perform the conversion:

    vecu16_t a;
    vecf16_t b = __builtin_convertvector(a, vecf16_t);

The GCC syntax supports vector comparisons that result in another vector type. This processor does not natively support this, but instead uses bitmasks stored in scalar registers. The compiler emulates the former behavior using masked move instructions. Builtins support native bitmask comparisons (f is for floats, i is for ints). 

Two flexible compiler builtins support predicated instructions: __builtin_nyuzi_vector_mixf and __builtin_nyuzi_vector_mixi functions. Each one takes a mask and two vectors. Each of the low 16 bits in the mask selects whether the vector lane value comes from the first parameter or the second. A one bit pulls from the first, a zero from the second. These builtins don't necessarily emit instructions; they compiler inserts predicated instructions where possible. For example:

```c++
   vecf16 a = __builtin_nyuzi_vector_mixf(mask, a + b, a);
```

Generates a single instruction:

```asm
   add_f_mask v0, s0, v0, v1
```
__builtin_nyuzi_shuffle instruction allows rearranging vector contents. It takes two vector parameters. The first is a source vector and the second is a set of indices (0-15) into the first.

While the LLVM toolchain supports auto-vectorization, the backend for this processor doesn't. The focus is on explicit vectorization in code.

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

It is often useful to see a disassembled listing of the executable to debug issues. The llvm-objdump command disassembles ELF output files from the compiler. It is common to see a message about invalid instruction encoding when disassembling:

<pre>
/usr/local/llvm-nyuzi/bin/llvm-objdump --disassemble program.elf
...

     3e8:    e0 03 ff c0                                      move pc, ra
llvm-objdump: warning: invalid instruction encoding
     3f0:    f1 f0 f0 f0                                      load_v_mask v7, fp, 481(s17)
     3f4:    44 08 00 00                                      or s2, s4, 2
llvm-objdump: warning: invalid instruction encoding
     3fc:    88 08 00 00                                      or s4, s8, 2

_Z7testKeyPKc:
     400:    bd 03 01 03                                      sub_i sp, sp, 64
</pre>

These are benign. The "instructions" it is trying to decode are part of the constant data pool at the beginning of the next function. It usually occurs between the 'move pc, ra' instruction at the end of the last function and the begin label for the next function.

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

* The compiler passes the first 8 scalar and vector function arguments in registers. It pushes the rest of the arguments on the stack in order, aligned by size.
* If a function is has variable number of arguments, then it pushes all arguments on the stack.
* When a function returns a struct by value, the caller reserves space for the result in its own stack frame and passes the address of that region in s0. The parameters of the function then start at s1.
* Scalar regs 24-27 and vector regs 26-31 are callee save. The others are caller save.
* s28 is as a frame pointer for function calls when needed. Most of the time it isn't; it only is if the function uses the frame or return address with __builtin_frame_address and __builtin_return_address intrinsics or if the function uses variable sized stack allocations.
* s29 is the stack pointer, which is 64 byte (vector width) aligned.
* the 'double' type is 32-bits wide and is actually a IEEE single precision float. This is because there is no hardware support for double precision floating point and the compiler defaults to double for many operations. While unusual, I believe this is technically spec compliant.
* The compiler emits constants (global addresses, floating point values, large integers, and vector values) immediately before the function that uses them. Code loads them using PC relative addressing.
* Integer modulus and division are not supported in hardware and generate calls to library functions __udivsi3, __divsi3, __umodsi3, and __modsi3. There isn't yet a standard compiler runtime library, so these are in libc.
* Floating point division operations emit a reciprocal estimate instruction followed by two Newton-Raphson iterations, (9 instructions for reciprocal, 10 for division)

The Nyuzi ELF format supports the following relocation types:

| Name | Description |
|----|----|
| R_NYUZI_ABS32 | 32 bit absolute relocation |
| R_NYUZI_BRANCH | 20 bit PC-relative offset (branch instruction) |
| R_NYUZI_PCREL_MEM | 10 bit PC-relative offset (memory instruction with mask) |
| R_NYUZI_PCREL_MEM_EXT | 15 bit PC-relative offset (memory instruction without mask) |
| R_NYUZI_PCREL_LEA | 13 bit PC-relative offset (load effective address) |

The ELF machine ID for Nyuzi is currently set to 9999, as it doesn't have an official ID.

## Other tools

The elf2hex tool builds memory images that tools load:
- It unpacks the ELF file into a flat memory representation with the segments at their proper addresses, BSS regions cleared, etc.
- It clobbers the first word of the unused ELF header with a jump instruction to the start address.