The assembler is invoked as follows:

    assembler -o <output file name> <src name> [<src name ... ]

The assembler uses an algebraic syntax for instructions to enhance readability.  The supported instruction forms are documented in [Instruction Reference](Instruction Reference).

Assembler directives begin with a dot character and have special meanings as follows:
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
</table>

* Symbols are created in the current scope unless they are prefixed with @ operator, which forces them to be
global.
* Comments begin with ; character
* Registers can have one or more type specifiers

<table>
  <tr><td>v<td>Vector
  <tr><td>s<td>Scalar
  <tr><td>i<td>Signed Integer
  <tr><td>u<td>Unsigned Integer
  <tr><td>f<td>Floating Point
</table>

Note that there aren't separate integer and floating point registers.  The types are just flags that instruct the assembler which instructions to choose.  Using unsigned register types will inhibit sign extension.  For example:

    u3 = u3 >> 3
    s3 = s3 >> 3

u3 and s3 are the same register.  Assuming it contains 0x80000000, the first instruction will produce the result 0x10000000 and the second will produce 0xf0000000.

Constants can be defined by assigning directly to an unused symbol:

    MY_SYMBOL = 12 