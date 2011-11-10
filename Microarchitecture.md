# 
![Pipeline Diagram](pipeline-diagram.png)

The processor uses a six-stage, in-order, single issue pipeline. The pipeline does not stall.  Instead, if an instruction is unable to execute in a cycle, it is rolled back.  Any subsequent instructions from that thread will invalidated in the pipeline and the program counter will be reset to that of the offending instruction.  When the instruction can run without stalling, it will be re-issued.

The stages are described as follows:

### _Instruction Fetch_ - Maintains program counters for four hardware threads (strands) and issues addresses to the instruction cache.  Each strand has a small FIFO of instructions and the instruction fetch stage works to keep them full.

### _Strand Select_ - Each cycle, the strand select stage selects a strand to issue an instruction from.  In most cases, it will select a different strand each cycle.  The strand ID is propagated down the pipeline with the instruction.  

The main point of having multiple strands is to keep the pipeline stages utilized for long latency operations.  These may include:

 - RAW hazards for floating point instructions.  Floating point instructions take four cycles to complete.  If the result is referenced immediately after, it will not be available.  The strand scheduler will mark these instruction unable to run for that number of cycles and will fetch other strands.

    f0 = f1 + f2
    f3 = f0 + f1

 - RAW hazards for load instructions.  Load instructions have 2 cycles of latency because the result will not be available until after the memory access stage.
 - Data cache stalls.

### _Instruction Decode_

Decodes the destination register type and index, which is propagated down the pipeline and used for bypassing.  It also decodes the register addresses for two scalar and two vector register ports and issues those to the register file.  The register file has one cycle of latency.

### _Execute_

Performs bypassing of results and selects the appropriate store value, mask, and operand values from the register file results.  It also houses the arithmetic pipelines.  There are 16 pipelines, one for each vector lane.  If a scalar operand is selected, it is duplicated to all of the lanes.

The execute instruction will also issue the address to the data cache, which will perform a tag memory check in parallel.  Tag memory has one cycle of latency.

### _Memory Access_

Memory access issues the actual cache read or write instruction.  It will issue the write value, aligning byte and short reads as necessary.  The data cache memory has one cycle of latency, which will run in parallel with this stage.

### _Writeback_

Generates control signals to write values back to the register file.  It also handles aligning results from the data cache, which will arrive in this cycle.