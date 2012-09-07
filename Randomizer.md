# Randomizer

The randomizer is a test for validating the RTL design in simulation.  It works by generating a randomized instruction sequence, then executing it in both the verilog simulator and the C based emulator.  The execution of the two models are compared in a few ways to see that they are consistent: a comparison is done of all register transfers and the final configuration of system memory is checked at the end of simulation.  Additionally, there are a number of internal consistency checks performed during simulation via the 'assertion' module. 

Randomized testing is fairly common in processor verification.  Here are a few papers that discuss methodologies used for some popular processors:

* [Functional Verification of a Multiple-issue,
Out-of-Order, Superscalar Alpha Processor—
The DEC Alpha 21264 Microprocessor](http://www.cs.clemson.edu/~mark/464/21264.verification.pdf)
* [Functional Verification of the HP 
PA 8000 Processor] (http://www.cs.clemson.edu/~mark/464/hp8000.verification.pdf)
* [Verification of the Cell Broadband Engine Processor ](http://www.cs.york.ac.uk/rts/docs/DAC-1964-2006/PAPERS/2006/DAC06/PDFFILES/P0338.PDF)

## Executing Tests

The test can be invoked directly like this:

    ./runtest.py

This will randomly generate a code sequence (which is put in WORK/test.hex) and validate it.  The test harness can also be run on an existing test by specifying the hex filename:

    ./runtest.py regression/test0001.hex

A small, hard-coded set of instructions initializes the test, loading arbitrary values into the working registers, starting the strands, and branching to the entry points for each strand.  Each strand executes a separate sequence of instructions.

A few environment variables can be set to help debug test failures:

* VVPTRACE=1 Writes a waveform file 'trace.vcd'
* SHOWREGS=1 Displays all register transfers to standard out

## Sequencing

The C emulator does not faithfully simulate the pipeline or caches and is not cycle accurate.  It only guarantees that it will represent all register transfers and the final configuration of memory accurately.  The test programs exercise all hardware strands.  As such, the order in which strands are issued will generally not match between the models.

The test harness works around this by collecting the sequence of register transfers per thread and validating the threads independently.  This means there must be no interdependencies between threads.

## Instruction selection

It has been shown that using a completely unbiased random distribution of instructions doesn't give great coverage. It is desirable to manually adjust the distribution of instructions to exercise different architectural areas. There are a number of profiles of instruction probabilities hard coded into the test program.  One of the profiles is chosen randomly at the start of simulation.

## Branches

We want to avoid creating an infinite loop.  Because the model is not cycle accurate, we can't guarantee the same number of instructions would execute in the simulation and model in this scenario.  To simplify things, branches can only be forward. Additionally, we only allow a forward branch of up to 8 instructions to avoid skipping too much code.

## Memory accesses

The sequencing issue also affects memory accesses, as having one strand read from memory after another one writes to it will most likely result in a mismatch, even when the threads are run independently.  Also, simply  selecting a random pointer register (with its random contents) will most likely access an invalid address.

This situation is handled by reserving two registers to act as memory pointers.  s0 points to the base of a shared region, which all strands may read from (v0 also contains the same value in all lanes for gather loads).  It is important to have strands read from a strand region to exercise causing a cache miss when a miss is already pending for the same line and similar situations.  s1/v1 points to the base of a region that is exclusive for each thread and can be both read and written.  This allows exercising reads and writes while avoiding dependencies.  The test generator will choose random offsets for the memory access instructions, which allows hitting different cache lines in that region and generates a good mix of L1/L2 cache misses and hits.

The alignment of these 5 regions is chosen to be the L2 cache size so that aliasing of the lines occurs.  This allows verifying L2 cache writebacks.

It should also be noted that there is code in the Verilog testbench to automatically copy all dirty L2 cache lines back to memory so it can be compared, as the randomly generated test program will not explicitly flush them.
