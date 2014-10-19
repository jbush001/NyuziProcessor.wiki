
Although adding an instruction isn't a common task, walking through the process is a good way to get 
an overview of the various components of this project. Implementation of instructions, of course, 
vary by their functionality.

Much of this work involves changes to the LLVM compiler backend.  Having a good understanding of 
LLVM is useful, but it has a pretty steep learning curve. However, you can do a lot just by copying 
how other instructions are implemented. http://www.llvm.org/docs/TableGen/index.html

To start, you'll need to have the toolchain repository (In the toolchain repository 
(https://github.com/jbush001/NyuziToolchain) checked out and built according to the instructions in 
the README in its top level directory.

For this tutorial, we will add an instruction to branch if the number of set bits in a word is odd 
(odd parity).

Example:

```asm
    boddp s0, loop
```

The steps are as follows:

<ul>
  <li><a href="#pick-instruction-encoding">Pick Instruction Encoding</a></li>
  <li><a href="#add-instruction-encoding-test">Add Instruction Encoding Test</a></li>
  <li><a href="#add-instruction-to-compiler-backend">Add Instruction to Compiler Backend</a></li>
  <li><a href="#implement-instruction-in-functional-simulator">Implement Instruction in Functional Simulator</a></li>
  <li><a href="#add-directed-test-to-cosimulation-framework">Add Directed Test to Cosimulation Framework</a></li>
  <li><a href="#implement-rtl">Implement RTL</a></li>
  <li><a href="#update-random-test-generator-to-emit-instruction">Update Random Test Generator to Emit Instruction</a></li>
</ul>

## Pick Instruction Encoding 

Branches are a 'format e' instruction.  There are three bits that define the branch type.  

https://github.com/jbush001/NyuziProcessor/wiki/Instruction-Reference

We'll use an unused code '111':

_Actually it is used now, I added an instruction eret.  However, let's pretend it isn't for now._ :)

## Add Instruction Encoding Test

The toolchain repository (https://github.com/jbush001/NyuziToolchain), test/MC/VectorProc contains tests for the assembler.  We'll update 'branch.s'.
Note the 111 in the first encoding byte. We can look at the instruction encoding wiki to see where the bits
should be.  This is a little endian machine, so the bytes in brackets are reversed.  The A values represent
the offset bits (or bytes) in the instruction that are patched when the program is linked.

```asm
    boddp s5, target5 ; CHECK: encoding: [0bAAA00111,A,A,0b1111101A]
    ; CHECK: fixup A - offset: 0, value: target4, kind: fixup_VectorProc_PCRel_Branch
```

Run the test (in a separate shell, because we need to modify the environment) and ensure it fails, since the instruction has not been implemented yet.

<pre>
$ export PATH=&lt;source dir&gt;/build/bin/:$PATH
$ llvm-lit . -- Testing: 1 tests, 1 threads --
FAIL: LLVM :: MC/VectorProc/branch.s (1 of 1)
Testing Time: 0.27s
********************
Failing Tests (1):
    LLVM :: MC/VectorProc/branch.s

  Unexpected Failures: 1
</pre>

## Add Instruction to Compiler Backend

In llvm/lib/Target/VectorProc/VectorProcInstrInfo.td, add a new instruction form in the section with the other branches:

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

<pre>
$ llvm-lit . 
-- Testing: 7 tests, 4 threads --
...
PASS: LLVM :: MC/VectorProc/branch.s
...
</pre>

## Implement Instruction in Functional Simulator

We need the functional simulator to support this instruction for testing and verification.  In the NyuziProcessor tree,
tools/simulator/core.c:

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

```asm
# bodd, taken
2:			ball s1, 1f
			move s10, 1
			goto 2f
1:			move s10, 2

# bodd, not taken
2:			ball s0, 1f
			move s10, 1
			goto 2f
1:			move s10, 2
```

If we run this now, it should fail because the instruction is not implemented in hardware yet:
<pre>
$ ./runtest.py setbit
FAIL
</pre>

## Implement RTL 
In rtl/core/defines.v:

```verilog
// Instruction format E operation types
typedef enum logic[2:0] {
    BRANCH_ALL           = 3'b000,
...
    BRANCH_ODDP          = 3'b111
```

In rtl/core/single_cycle_execute_stage.v:

```verilog
    if (of_instruction.is_branch)
    begin
        unique case (of_instruction.branch_type)
            BRANCH_ALL:  ix_rollback_en <= of_operand1[0][15:0] == 16'hffff;
...
            BRANCH_ODDP: ix_rollback_en <= ^of_operand1;
```

Rebuild the verilog model by typing 'make' in the rtl/ directory.  Re-run the test from tests/cosimulation:

<pre>
$./runtest branch.s
running setbit PASS
Ran 1 tests total. All tests passed.
</pre>

##  Update Random Test Generator to Emit Instruction

In generate_random.py:

```python
BRANCH_TYPES = [
    ('bfalse', True),
...
    ('boddp', True)
```


