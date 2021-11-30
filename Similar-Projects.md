Here is a list of other [open source](https://opensource.org/osd-annotated) processors or simulators that are focused on parallel processing.

### Vortex GPGPU

[Website](https://vortex.cc.gatech.edu/)<br>
[Source Repository](https://github.com/vortexgpgpu/vortex)

- Status: Active
- Language: System Verilog
- Instruction Set: RISC-V
- License: BSD 3-Clause
- Synthesizable: Yes (FPGA proven)

### Patmos

"Time Predictable" VLIW, part of the T-Crest project, focused on safety critical, reliable systems.

[Website](http://patmos.compute.dtu.dk/)<br>
[Source Repository](https://github.com/t-crest/patmos)

- Status: Active
- Language: [Chisel](https://chisel.eecs.berkeley.edu/index.html)
- Instruction Set: Custom (has an LLVM compiler port)
- License: BSD 2-Clause
- Synthesizable: Yes (FPGA proven)

### OpenCelerity

RISC-V based manycore SoC, collaboration between several universities.

[Source Repository](http://opencelerity.org/)

- Status: Active
- Language: Verilog
- Instruction Set: [RISC-V](https://riscv.org/specifications/)
- License: [Solderpad Hardware License](http://solderpad.org/licenses/) (Apache based)
- Synthesizable: Yes (ASIC proven)

### Basejump Manycore

This appears to be a subproject/based on OpenCelerity. From University of Washington.

[Website](http://bjump.org/manycore/)<br>
[Source Repository](https://bitbucket.org/taylor-bsg/bsg_manycore)

- Status: Active
- Language: Verilog
- Instruction Set: RISC-V
- License: [Solderpad Hardware License](http://solderpad.org/licenses/) (Apache based)
- Synthesizable: Yes (ASIC proven)

### Harmonica 2 SIMT processor

Multithreaded SIMT processor written in CHDL, a C++ library by the same author that outputs Verilog. Designed for use with 3D stacked DRAM.

[Paper](https://dl.acm.org/citation.cfm?id=3132426)<br>
[Source Repository](https://github.com/cdkersey/harmonica2)

- Status: Low activity
- Language: [CHDL](https://github.com/cdkersey/chdl)
- Instruction Set: Custom
- License: BSD
- Synthesizable: probably? (language compiles to Verilog, but no mention of running this on FPGA)

### Miaow GPGPU

GPGPU processor from team at University of Madison-Wisconsin.

[Home Page](http://miaowgpu.org/)<br>
[Source Repository](https://github.com/VerticalResearchGroup/miaow)

- Status: Low activity
- Language: Verilog
- Instruction Set: [AMD Southern Islands](https://developer.amd.com/wordpress/media/2012/12/AMD_Southern_Islands_Instruction_Set_Architecture.pdf)
- License: BSD
- Synthesizable: Yes (FPGA proven)

### Open Piton

Manycore processor from team at Princeton. Core is based on OpenSPARC T1, but this replaces the crossbar switch and shared L2 cache of the former with a scalable 2D mesh network-on-chip.

[Home Page](http://parallel.princeton.edu/openpiton/)<br>
[Source Repository](https://github.com/PrincetonUniversity/openpiton)

- Status: Active
- Language: Verilog
- Instruction Set: SPARC
- License: GPLv2
- Synthesizable: Yes (ASIC proven)

### OpTiMSoC

Tiled multicore SoC component library from Munich Technical University ([Technische Universität München (TUM)](https://www.tum.de/)). The modular design allows combining other IP libraries and processor cores.

[Home Page](https://www.optimsoc.org/index.html)<br>
[Source Repository](https://github.com/optimsoc/optimsoc)

- Status: Active
- Language: Verilog
- Instruction Set: multiple, currently [OpenRISC](https://openrisc.io/).
- License: MIT
- Synthesizable: Yes

### GPGPU Sim

Cycle-accurate compute core simulator based on NVidia architecture by team at University of British Columbia. Executes NVidia PTX intermediate code.

[Home Page](http://www.gpgpu-sim.org/)<br>
[Source Repository](https://github.com/gpgpu-sim/)

- Status: Last change was 2 years ago
- Language: C++
- Instruction Set: NVidia PTX
- License: BSD
- Synthesizable: No

### Simty

Synthesizable General-Purpose SIMT Processor. Supports hardware multithreading. Uses RISC-V (32I) instruction set.

[Paper](https://hal.inria.fr/hal-01351689/document)<br>
[Source Repository](https://gforge.inria.fr/scm/?group_id=8062)

- Status: Inactive (?)
- Language: VHDL
- Instruction Set: RISC-V 32i (integer only)
- License: None
- Synthesizable: Yes (FPGA proven)

### OpenScale

Manycore processor based on SecretBlaze core.

[Home Page](http://www.lirmm.fr/ADAC/?page_id=102)

- Status: ?
- Language: VHDL
- Instruction Set: Microblaze
- License: GPLv3
- Synthesizable: yes (FPGA proven)

### OpenShader

Simulator and Verilog compute core with a custom instruction set.

[Source Repository](https://sourceforge.net/projects/openshader/)

- Status: Inactive, incomplete
- Language: Verilog
- Instruction Set: Custom
- License: ?
- Synthesizable: Yes
