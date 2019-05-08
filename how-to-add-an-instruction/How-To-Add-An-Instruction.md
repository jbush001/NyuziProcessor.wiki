This tutorial will walk through the process of adding a new instruction to the instruction set, implementing it in hardware and the emulator, and exposing it through the compiler/assembler. Although adding an instruction isn't a common task, walking through the process is a good way to get an overview of the various components of this project. Much of this work involves changes to the LLVM target backend.  Having a good understanding of LLVM is useful, but it has a pretty steep learning curve. However, you can do a lot by copying how other instructions are implemented.

*Because the instruction set and implementation is still in flux, this is probably stale and not completely correct. It should be interpreted as a general guide.*

For this tutorial, we will add an instruction to branch if the number of set bits in a word is odd
(odd parity).

Example:

```gas
    boddp s0, loop
```

The steps are as follows:

<ol>
  <li><a href="#pick-instruction-encoding">Pick Instruction Encoding</a></li>
  <li><a href="#add-instruction-encoding-test">Add Instruction Encoding Test</a></li>
  <li><a href="#add-instruction-to-compiler-backend">Add Instruction to Compiler Backend</a></li>
  <li><a href="#add-functional-tests">Add Functional Tests</a></li>
  <li><a href="#implement-instruction-in-emulator">Implement Instruction in Emulator</a></li>
  <li><a href="#implement-rtl">Implement RTL</a></li>
</ol>

## Pick Instruction Encoding

There are three bits that define type for branch instructions.

https://github.com/jbush001/NyuziProcessor/wiki/Instruction-Set#branch

We'll use an unused code '101':

## Add Instruction Encoding Test

This test will ensure the proper binary code is generated for this instruction. The test is contained in the toolchain repository (tools/NyuziToolchain, which is a git subproject), test/MC/Nyuzi.  We'll update 'branch.s'.  We can look at the instruction encoding wiki to see where the bits should be.  This is a little endian machine, so the bytes in brackets are reversed.  The A values represent the offset bits (or bytes) in the instruction that are patched when the program is linked.

```gas
    boddp s5, target5 # CHECK: encoding: [0bAAA00101,A,A,0b1111000A]
    # CHECK: fixup A - offset: 0, value: target4, kind: fixup_Nyuzi_PCRel_Branch
```

Run the test (in a separate shell, because we need to modify the environment) and ensure it fails, since the instruction has not been implemented yet.

```bash
$ export PATH=<source dir>;/build/bin/:$PATH
$ llvm-lit . -- Testing: 1 tests, 1 threads --
FAIL: LLVM :: MC/Nyuzi/branch.s (1 of 1)
Testing Time: 0.27s
********************
Failing Tests (1):
    LLVM :: MC/Nyuzi/branch.s

  Unexpected Failures: 1
```

## Add Instruction to Compiler Backend

The file llvm/lib/Target/Nyuzi/NyuziInstrInfo.td contains definitions of instructions, which are read by LLVM's [TableGen](http://llvm.org/docs/TableGen/index.html) tool. These definitions are used in several places: they automatically generate the assembler and disassembler patterns, as well as enabling instruction matching for the compiler. This instruction will only be exposed to the assembler, so we'll ignore compiler code generation in this document.

_What's not discussed here is how to expose the instruction to C/C++ code. This is a little tricky for branch instructions.  For other instruction types like arithmetic, this can be done by adding an [Intrinsic](http://llvm.org/docs/ExtendingLLVM.html#adding-a-new-intrinsic-function) or by adding a DAG pattern to match_

We will add the new instruction to the section that specifies branches:

```c
let isTerminator = 1 in {
...
    def BODDP: ConditionalBranchInst<
        (outs),
        (ins GPR32:$test, brtarget:$dest),
        "boddp $test, $dest",
        [],    // Assembler only
        BT_All>;
```

If you run the test now, it should pass:

```bash
$ llvm-lit .
-- Testing: 7 tests, 4 threads --
...
PASS: LLVM :: MC/Nyuzi/branch.s
...
```

## Add Functional Tests

In the NyuziProcessor tree, tests/core/isa/branch.S:

```gas
                        move s3, 3
                        move s4, 2
...

 # bodd, taken
             boddp s3, 1f
                        should_not_get_here
1:

 # bodd, not taken
             boddp s2, 1f
                        b 2f
1:            should_not_get_here
2:
```

If we run this now, it should fail because the instruction is not implemented in hardware yet:

```bash
$ ./runtest.py branch.S
FAIL
```

We can also add a randomized test. In generate_random.py:

```python
BRANCH_TYPES = [
    ('boddp', True)
...
```

## Implement Instruction in Emulator

We need the emulator to support this instruction for testing and verification.  In the NyuziProcessor tree, tools/emulator/core.c:

```c
void executeBranchInstruction(Thread *thread, unsigned int instr)
{
    int branchTaken;
    int srcReg = bitField(instr, 0, 5);

    switch (bitField(instr, 25, 3))
    {
...
        case 5: // boddp
            branchTaken = __builtin_popcount(getThreadScalarReg(thread, srcReg)) & 1;
            break;
```

## Implement RTL

In rtl/core/defines.v, add a new enumeration for this branch encoding:

```verilog
// Instruction format E operation types
typedef enum logic[2:0] {
    BRANCH_ODDP           = 3'b101,
...
```

Here's the meat of the implementation.  In rtl/core/int_cycle_execute_stage.v:

```verilog
    if (of_instruction.is_branch)
    begin
        case (of_instruction.branch_type)
            BRANCH_ODDP:
            begin
                branch_taken = ^of_operand1;
                is_conditional_branch = 1;
            end
```

Rebuild the verilog model by typing 'make' in the hardware/ directory. Then run the test from the core directory

```bash
$./runtest branch.S
PASS
```
