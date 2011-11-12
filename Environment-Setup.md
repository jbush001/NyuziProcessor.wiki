Each tool (assembler, emulator, disassembler) has a makefile in its own directory.

I've been doing verilog simulation using Icarus Verilog:

http://iverilog.icarus.com/

You can clone the repository here:

git clone git://icarus.com/~steve-icarus/verilog

This will probably work under ModelSim, but I haven't tested it.

There is a makefile in the 'core' directory that will compile a .vvp file.  You can then use vvp to launch the simulator:

    vvp sim.vvp +bin=../tests/pipeline-tests/vector-mem.hex +trace=vector-mem.vcd

The simulator accepts two arguments:

    +bin=<filename>

Will load a file into RAM in the simulator.  The file must be formatted acceptibly for $readmemh (a single 32-bit hex value on each line).  

    +trace=<filename>

Will generate a trace file of the given filename.  This will be in VCD (value change dump) format.  This can be viewed with a variety of viewers such as GtkWave (http://gtkwave.sourceforge.net/) or a simple waveform viewer I hacked up: https://github.com/jbush001/WaveView

The test framework is in VectorProc/tests/rtl_verification.  It can be invoked by typing:
    ./testrunner.py

By default, it will run all tests.  If you put the name of a specific test, it will run that one.  

    ./testrunner.py blockLoad

Specifying the name of a class will run all tests in that group.

    ./testrunner.py FloatingPointTests
