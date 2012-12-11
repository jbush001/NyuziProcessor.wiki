# Randomizer

The randomizer is a test for validating the RTL design in simulation.  It works by generating a random instruction sequence, then executing it in both the Verilog simulator and the C based emulator.  The execution of the two models are compared to see that they are consistent.  This is done in a few ways: register transfers are checked and memory is compared at the end of simulation.  Additionally, there are a number of internal assertions in the Verilog model. 

Randomized testing is fairly common in processor verification.  Here are a few papers that discuss methodologies used for some commercial processors:

* [Functional Verification of a Multiple-issue,
Out-of-Order, Superscalar Alpha Processor—
The DEC Alpha 21264 Microprocessor](http://www.cs.clemson.edu/~mark/464/21264.verification.pdf)
* [Functional Verification of the HP 
PA 8000 Processor] (http://www.cs.clemson.edu/~mark/464/hp8000.verification.pdf)
* [Verification of the Cell Broadband Engine Processor ](http://www.cs.york.ac.uk/rts/docs/DAC-1964-2006/PAPERS/2006/DAC06/PDFFILES/P0338.PDF)
* [PicoJava II Verification Guide](http://www1.pldworld.com/@xilinx/html/pds/HDL/picoJava-II/docs/pj2-verif-guide.pdf)

## Executing Tests

The test can be invoked directly like this:

    ./runtest.py

This will generate a random code sequence (which is written into WORK/test.hex) and validate it.  The test harness can also be run on an existing test by specifying the hex filename:

    ./runtest.py regression/test0001.hex

A small, hard-coded prolog is emitted at the beginning of the instruction stream, loading initial values into the working registers, starting the strands, and branching to the entry points for each strand.  Each strand executes a separate chunk of code.

A few environment variables can be set to help debug test failures:

* VVPTRACE=1 Writes a waveform file 'trace.vcd'
* SHOWREGS=1 Displays all register transfers to standard out

## Sequencing

The C model is instruction accurate but not cycle accurate. The test programs exercise all hardware strands.  Although the order of register transfers for a specific strand will be the same in both models, the relative sequence in which instructions are retired between strands will generally not be. The test harness takes this into account around this by collecting the sequence of register transfers per thread and validating the threads independently.  This means there must be no interdependencies between threads.

## Instruction selection

It has been shown that using a completely unbiased random distribution of instructions doesn't give great coverage. It is desirable to manually adjust the distribution of instructions to exercise different architectural areas. There are a number of profiles of instruction probabilities hard coded into the test program.  One of the profiles is chosen randomly at the start of simulation.

## Branches

We want to avoid creating infinite loops because we expect each strand to execute to the end of its routine--this is necessary for execution between the models to match since the C model is not cycle accurate and we run for a finite number of cycles. To ensure this, branches can only be forward. Additionally, we only allow a forward branch of up to 8 instructions to avoid skipping too much code.

## Memory accesses

The sequencing issue also affects memory accesses, as having one strand read from memory after another one writes to it will most likely result in a mismatch, even when the threads are run independently.  Also, simply  selecting a random pointer register (with its random contents) will most likely access an invalid address.

This situation is handled by reserving two registers to act as memory pointers.  s0 points to the base of a shared region, which all strands may read from (v0 also contains the same value in all lanes for gather loads).  It is important to have strands read from a common region to exercise causing a cache miss when a miss is already pending for the same line and similar situations.  s1/v1 points to the base of a region that is exclusive for each thread and can be both read and written. As mentioned above, multiple strands cannot read and write to the same cache lines because this would create an ordering dependency. 

The test generator will choose random offsets for the memory access instructions, which allows hitting different cache lines in that region and generates a good mix of L1/L2 cache misses and hits. The alignment of these 5 regions is chosen to be the L2 cache size so that aliasing of the lines occurs.  This allows verifying L2 cache writebacks.

It should also be noted that there is code in the Verilog testbench to automatically copy all dirty L2 cache lines back to memory so it can be compared, as the randomly generated test program will not explicitly flush them. The C model does not emulate the caches.

## Future Improvements

The randomizer test harness could be modified to utilize co-simulation. The Verilog model would call native functions (using PLI) each time a memory transaction (to the L1 cache) or register write occurs.  These would in-turn cause the C simulator to step to the next instruction in the appropriate hardware strand. This would solve many of the problems with ordering between strands that are mentioned above. For example, all strands could randomly read and write to the same memory region with a guarantee that they would be ordered properly.