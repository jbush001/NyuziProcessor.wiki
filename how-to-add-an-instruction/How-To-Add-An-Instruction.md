This tutorial will walk through the process of adding a new instruction to the instruction set, implementing it in hardware and the emulator, and exposing it through the compiler/assembler. Although adding an instruction isn't a common task, walking through the process is a good way to get an overview of the various components of this project. Much of this work involves changes to the LLVM target backend.  Having a good understanding of LLVM is useful, but it has a pretty steep learning curve. However, you can do a lot by copying how other instructions are implemented. 

To start, you'll need to have the toolchain repository (In the toolchain repository 
(https://github.com/jbush001/NyuziToolchain) checked out and built according to the instructions in 
the README in its top level directory.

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
  <li><a href="#implement-instruction-in-emulator">Implement Instruction in Emulator</a></li>
  <li><a href="#add-directed-test-to-cosimulation-framework">Add Directed Test to Cosimulation Framework</a></li>
  <li><a href="#implement-rtl">Implement RTL</a></li>
  <li><a href="#update-random-test-generator-to-emit-instruction">Update Random Test Generator to Emit Instruction</a></li>
</ol>

## Pick Instruction Encoding 

There are three bits that define type for branch instructions.

https://github.com/jbush001/NyuziProcessor/wiki/Instruction-Reference

We'll use an unused code '111':

_Actually it is used now, I added an instruction eret.  However, let's pretend it isn't for now._ :)

## Add Instruction Encoding Test

This test will ensure the proper binary code is generated for this instruction. The test is contained in the toolchain repository (https://github.com/jbush001/NyuziToolchain), test/MC/Nyuzi.  We'll update 'branch.s'. Note the 111 in the first encoding byte. We can look at the instruction encoding wiki to see where the bits should be.  This is a little endian machine, so the bytes in brackets are reversed.  The A values represent the offset bits (or bytes) in the instruction that are patched when the program is linked.

```gas
    boddp s5, target5 # CHECK: encoding: [0bAAA00111,A,A,0b1111101A]
    # CHECK: fixup A - offset: 0, value: target4, kind: fixup_Nyuzi_PCRel_Branch
```

Run the test (in a separate shell, because we need to modify the environment) and ensure it fails, since the instruction has not been implemented yet.

```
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
		[],	// Assembler only
		BT_All>;
```

If you run the test now, it should pass:

```
$ llvm-lit . 
-- Testing: 7 tests, 4 threads --
...
PASS: LLVM :: MC/Nyuzi/branch.s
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

        case 7: // boddp
            branchTaken = __builtin_popcount(getThreadScalarReg(thread, srcReg)) & 1;
            break;
```

## Add Directed Test to Cosimulation Framework

In the NyuziProcessor tree, tests/cosimulation/branch.s:

```gas
 # bodd, taken
 2:			boddp s1, 1f
 			move s10, 1
 			goto 2f
 1:			move s10, 2

 # bodd, not taken
 2:			boddp s0, 1f
 			move s10, 1
 			goto 2f
 1:			move s10, 2
```

_s0 and s1 are initialized earlier in the file_.
If we run this now, it should fail because the instruction is not implemented in hardware yet:

```
$ ./runtest.py setbit
FAIL
```

## Implement RTL 
In rtl/core/defines.v, add a new enumeration for this branch encoding:

```verilog
// Instruction format E operation types
typedef enum logic[2:0] {
    BRANCH_ALL           = 3'b000,
...
    BRANCH_ODDP          = 3'b111
```

Here's the meat of the implementation.  In rtl/core/int_cycle_execute_stage.v:

```verilog
    if (of_instruction.is_branch)
    begin
        unique case (of_instruction.branch_type)
            BRANCH_ALL:  ix_rollback_en <= of_operand1[0][15:0] == 16'hffff;
...
            BRANCH_ODDP: ix_rollback_en <= ^of_operand1;
```

Rebuild the verilog model by typing 'make' in the rtl/ directory.  Re-run the test from tests/cosimulation:

```
$./runtest branch.s
running setbit PASS
Ran 1 tests total. All tests passed.
```

##  Update Random Test Generator to Emit Instruction

In generate_random.py:

```python
BRANCH_TYPES = [
    ('bfalse', True),
...
    ('boddp', True)
```


