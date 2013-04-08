# Cosimulation

The cosimulation test for validates the RTL design in simulation.  It works by executing a program in both the Verilog simulator and the C based emulator in lock-step and checking that each register writeback and L1 cache store matches. Additionally, there are a number of internal assertions in the Verilog model. There is also a script that generates random instruction sequences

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

    ./runtest.py <testname>

_Note that these tests will not work properly with multiple cores enabled (only one is enabled by default)_

## Generating new random test vectors

Use the generate.py script in the cosimulation directory:

    python ./generate.py

Output will be written into the file 'random.hex'.

## Instruction selection

It has been shown that using a completely unbiased random distribution of instructions doesn't give great coverage. It is desirable to manually adjust the distribution of instructions to exercise different architectural areas. There are a number of profiles of instruction probabilities hard coded into the test program.  One of the profiles is chosen randomly at the start of simulation.

### Branches

We want to avoid creating infinite loops. To ensure this, branches can only be forward. Additionally, we only allow a forward branch of up to 8 instructions to avoid skipping too much code.

### Memory accesses

We want to avoid accessing invalid memory addresses, which would occur if we used random register values for pointers. This is handled by reserving two registers to act as memory pointers.  s0 points to the base of a shared region, which all strands may read from (v0 also contains the same value in all lanes for gather loads).  

The test generator will choose random offsets for the memory access instructions, which allows hitting different cache lines in that region and generates a good mix of L1/L2 cache misses and hits. The alignment of these 5 regions is chosen to be the L2 cache size so that aliasing of the lines occurs.  This allows verifying L2 cache writebacks.

It should also be noted that there is code in the Verilog testbench to automatically copy all dirty L2 cache lines back to memory so it can be compared, as the randomly generated test program will not explicitly flush them. The C model does not emulate the caches.

_Currently, the test does not support a processor reading from addresses that another is writing to.  The simulator does not model the behavior of the store buffer, so we can't simulate this is a cycle accurate manner yet._