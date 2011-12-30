Each tool (assembler, emulator, disassembler) has a makefile in its own directory.

I've been doing verilog simulation using Icarus Verilog: http://iverilog.icarus.com/.  There is a makefile in the 'verilog' directory that will compile a .vvp file using Icarus Verilog.  This will probably work under ModelSim, but I haven't tested it.

The test framework is in VectorProc/tests/rtl_verification.  It can be invoked by typing:
    ./testrunner.py

By default, it will run all tests.  If you put the name of a specific test, it will run that one.  

    ./testrunner.py blockLoad

Specifying the name of a class will run all tests in that group.

    ./testrunner.py FloatingPointTests

If the environment variable 'VVPTRACE' is set to 1, the simulation will generate a trace file called 'trace.vcd'.  This will be in VCD (value change dump) format.  This can be viewed with a variety of viewers such as GtkWave (http://gtkwave.sourceforge.net/) or a simple waveform viewer I hacked up: https://github.com/jbush001/WaveView

There is a directory with FPGA sources, but they are currently broken because the design no longer fits on my board, and the cache interface is being redesigned.
