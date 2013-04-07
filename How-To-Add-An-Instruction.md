Although adding an instruction isn't a common task, this is a good way to introduce the tools in lieu of comprehensive documentation.

We will add an instruction setbit(x, y), which returns the value of X with the bit at offset Y set.

Example:

<pre>
    s0 = setbit(s1, s2)
    s3 = setbit(s4, 12)
</pre>

Here are the steps:

1. Find an opcode. Since this is register arithmetic, this will be a format A or format B instruction.  We must find an unused opcode:

https://github.com/jbush001/VectorProc/wiki/Instruction-Reference

Since this is an integer instruction and will take a single cycle to execute, we must chose an instruction below index 32. This is required in order for immediate instructions to work (which only have 5 bits in the opcode field), and the also signals to the execute unit that this should go into the short arithmetic pipeline.  We'll chose 0x1d.

2. Add instruction to assembler. First, we update the enumeration of opcode types
in the header file for the assembler back-end:

<pre>
+++ b/tools/assembler/code_output.h
@@ -53,7 +53,8 @@ enum OpType
        OP_SHUFFLE,
        OP_COPY,
        OP_CTZ,
-       OP_GETLANE
+       OP_GETLANE,
+       OP_SETBIT
 };
</pre>
 

Since this instruction uses functional syntax, we can add the keyword to the symbol table and associate with the enumeration value:

<pre>
+++ b/tools/assembler/main.c
@@ -86,6 +86,7 @@ int main(int argc, char *argv[])
        createSymbol("sqrt", SYM_KEYWORD, OP_SQRT, 1);
        createSymbol("shuffle", SYM_KEYWORD, OP_SHUFFLE, 1);
        createSymbol("getlane", SYM_KEYWORD, OP_GETLANE, 1);
+       createSymbol("setbit", SYM_KEYWORD, OP_SETBIT, 1);
        createGlobalRegisterAlias("pc", 31, 0, TYPE_UNSIGNED_INT);
</pre>

Finally, we update the table in the back end to reflect the instruction type.  This
table must be kept in the same order as the enumeration.  We set the opcode we chose
in step 1 (0x1d).  Each entry in this table has four fields, which are the opcodes
for the unary int, binary int, unary fp, and binary fp forms respectively.  Since this only
works for binary integer instructions, we set the other fields to -1, indicating
that those are invalid instruction forms:

<pre>
--- a/tools/assembler/code_output.c
+++ b/tools/assembler/code_output.c
@@ -210,6 +210,7 @@ int abOpcodeTable[][4] = {
        { 15, 15, 15, 15 },     // OP_COPY  (note, this is internal.  Allowing a
        { 14, -1, -1, -1 },     // OP_CTZ
        { -1, 26, -1, -1 }, // OP_GETLANE
+       { -1, 0x1d, -1, -1 } // OP_SETBIT
 };
</pre>


3. Add instruction to disassembler.  The table has an entry for each opcode index.
 We fill in the number of parameters and information about the form.

<pre>
--- a/tools/disassembler/disassemble.c
+++ b/tools/disassembler/disassemble.c
@@ -60,7 +60,7 @@ struct ABOpInfo
        { 0, 2, 0, "getlane" }, // 26
        { 0, 1, 1, "ftoi" }, // 27
        { 0, 1, 1, "reciprocal" }, // 28
-       { 0, 0, 0, "" }, // 29
+       { 0, 0, 0, "setbit" }, // 29
        { 0, 0, 0, "" }, // 30
        { 0, 0, 0, "" }, // 31
        { 1, 2, 1, "+" },       // 32
</pre>

4. Add test case to assembler test

<pre>
--- a/tests/assembler_test/assembler-test.asm
+++ b/tests/assembler_test/assembler-test.asm
@@ -172,6 +172,8 @@ v4{si3} = mem_l[vi2 + 17]                   ;       load wit
 mem_l[vi2 + 17]{si3} = v4                      ;       store with mask
 v4{~si3} = mem_l[vi2 + 17]                     ;       load with inverted mask
 mem_l[vi2 + 17]{~si3} = v4                     ;       store with inverted mask
+si0 = setbit(si1, 12)
+si2 = setbit(si3, si4)
 
 dpreload(s1)
 dpreload(s2 + 12)
</pre>

The assembler test will assemble the code, disassemble it, then compare the output. Run it to ensure
the instruction has been added successfully:

<pre>
$ ./run-assembler-test.sh 
PASS
</pre>

6. Now, let's add a test case to the directed harness.  We'll add a new test 'setbit' to the operator tests.

<pre>
--- a/tests/directed_verification/operator_test.py
+++ b/tests/directed_verification/operator_test.py
@@ -420,4 +420,14 @@ class OperatorTests(TestGroup):
        def test_shl0():
                return ({'u1' : 1, 'u2' : 0xffffffff },
                        's3 = s1 << s2',
+                       { 's0u3' : 0 }, None, None, None)
+                       
+       def test_setbit():
+               return({'u1' : 0xa000, 'u2' : 0x5000, 'u3' : 7},
+                       '''u4 = setbit(u1, u3)
+                       u5 = setbit(u2, 9)''',
+                       {
+                               't0u4' : 0xa000 | (1 << 7),
+                               't0u5' : 0x5000 | (1 << 9)
+                       }, None, None, None)
+
</pre>

7. Let's try to run our new test.  This should fail since we haven't actually implemented the instruction yet:

<pre>
 ./runtest.py setbit
running setbit FAIL: Strand 0 register u4 should be 0xa080 actual 0x0
initial state:
  u1 0xa000
  u3 0x7
  u2 0x5000
source:
_start: u4 = setbit(u1, u3)
			u5 = setbit(u2, 9)
		 ___done: nop nop nop nop nop nop nop nop
		 		nop nop nop nop nop nop nop nop
		 		cr31 = s0
		

expected registers:
  u5 0x5200
  u4 0xa080
</pre>

8. Add verilog code.  We'll add a new constant for the opcode and then add a case to the single cycle ALU:

<pre>
--- a/rtl/core/instruction_format.h
+++ b/rtl/core/instruction_format.h
@@ -69,6 +69,7 @@
 `define OP_UILTE               6'b011001       // Integer less than or equal (unsigned)
 `define OP_GETLANE             6'b011010       // getlane
 `define OP_FTOI                        6'b011011
+`define OP_SETBIT              6'b011101
 `define OP_RECIP               6'b011100       // reciprocal estimate
 `define OP_FADD                        6'b100000
 `define OP_FSUB                        6'b100001
diff --git a/rtl/core/single_cycle_scalar_alu.v b/rtl/core/single_cycle_scalar_alu.v
index 23b6262..633f88b 100644
--- a/rtl/core/single_cycle_scalar_alu.v
+++ b/rtl/core/single_cycle_scalar_alu.v
@@ -122,6 +122,7 @@ module single_cycle_scalar_alu(
                                else
                                        single_cycle_result = rshift;
                        end
+                       `OP_SETBIT: single_cycle_result = operand1 | (1 << operand2);
                        default: single_cycle_result = 0; // Will happen. We technically don't care, but make consistent
                endcase
        end
</pre>

9. Rebuild the verilog model by typing 'make' in the rtl/ directory.  Let's re-run the test:

<pre>
$ ./runtest.py setbit
running setbit PASS
Ran 1 tests total. All tests passed.
</pre>

10. Now, let's implement the instruction in the emulator

<pre>
--- a/tools/simulator/core.c
+++ b/tools/simulator/core.c
@@ -715,6 +715,7 @@ unsigned int doOp(int operation, unsigned int value1, unsigned int value2)
                case 24: return value1 < value2;
                case 25: return value1 <= value2;
                case 27: return (int) valueAsFloat(value2); // ftoi
+               case 29: return value | (1 << value2);  // setbit
                case 28: return valueAsInt(1.0 / valueAsFloat(value2)); // XXX should be estimate
                case 32: return valueAsInt(valueAsFloat(value1) + valueAsFloat(value2));
                case 33: return valueAsInt(valueAsFloat(value1) - valueAsFloat(value2));
</pre>

11. Update cosimulation test to generate this instruction

<pre>
--- a/tests/cosimulation/generate.py
+++ b/tests/cosimulation/generate.py
@@ -130,7 +130,7 @@ class Generator:
                        mask = self.randomRegister()
                        fmt = randint(0, 6)
                        while True:
-                               opcode = randint(0, 0x1a)       
+                               opcode = randint(0, 0x1d)       
                                if opcode == 8:
                                        continue        # Don't allow division (could generate div by zero)
                                        
@@ -140,6 +140,9 @@ class Generator:
                                if opcode == 0x1a and fmt != 1:
                                        continue        # getlane must be v, s
                                        
+                               if opcode == 0x1b or opcode == 0x1c:
+                                       continue
+                                       
                                break
 
                        return 0xc0000000 | (opcode << 23) | (fmt << 20) | (src2 << 15) | (mask << 10) | (dest << 5) | s
</pre>

12. Test in cosimulation.

First, generate a new test
<pre>
$ python ./generate.py 
using profile 2
wrote random test proram into "random.hex"
</pre>

Then run it:

<pre>
$ ./runtest.sh random.hex 
Executing random.hex
warning: this program uses gets(), which is unsafe.
Processed 713 events
PASS
</pre>

