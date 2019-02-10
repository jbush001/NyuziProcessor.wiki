# Overview

Driven by increasingly complex use cases, modern GPUs are evolving from a constrained programming model to a more sophisticated and general purpose one. This project approaches the problem from the opposite direction, starting with a very general purpose architecture and adding parallel processing capabilities. It is focused on computation heavy use cases. While it can run graphical programs, it is not optimized for that use case, as it doesn't have the fixed function hardware like a traditional GPU. It is capable of operating as a coprocessor or a standalone processor. High level features include:
- Multiple cores with cache coherence
- Hardware multithreading
- Wide vector floating point SIMD with predicated execution
- Virtual memory

When synthesized for a Cyclone IV FPGA, this takes ~74k logic elements and has a maximum frequency of ~54 MHz.
When synthesized for ASIC using the [NanGate 45 nm cell library](http://www.nangate.com/?page_id=22) and [Syopsys Design Compiler](https://www.synopsys.com/support/training/rtl-synthesis/design-compiler-rtl-synthesis.html), estimates show a maximum frequency of 671 MHz, and, for each core, 1.84 mm2 of area and 329 mW power usage.

# Documentation
* [[Instruction Set]]
* [[Microarchitecture]]
* [[Compiler/ABI]]
* [[Test SOC Register Map]]
* [[How To Add An Instruction]]
* [[Memory Mapped Peripherals]]
* [[V2 Microarchitecture Changes]]
* [[HDL Conventions]]
* [[JTAG On Chip Debugging Support]]
* [[DE2 115 Setup]]

# Related Projects and Research

Papers and projects based on this design.

* Bush, Jeff, et al. ["Nyami: a synthesizable GPU architectural model for general-purpose and graphics-specific workloads."](http://www.cs.binghamton.edu/~millerti/nyami-ispass2015.pdf) Performance Analysis of Systems and Software (ISPASS), 2015 IEEE International Symposium on. IEEE, 2015. (Microarchitectural details are for older v1 architecture)
* Blane, AJ. ["Do it Yourself Heterogeneous Multicore Platform"](https://www.slideshare.net/aj0612/sitcon2015) SITCON, 2015 [source](https://github.com/ajblane/GPGPU) (Port to SocKit)
* [Integration of Nyuzi with Cyclone V Hard Processor System](https://github.com/ChenZewei/NyuziHPS)
* Jian, Liu. [Research and Implementation of Embedded Multi-core GPU Rendering Pipeline](http://cdmd.cnki.com.cn/Article/CDMD-10614-1015714309.htm) (Master's Thesis) University of Electronic Science and Technology, China.
* Bush, Jeff, et al. ["NyuziRaster: Optimizing rasterizer performance and energy in the Nyuzi open source GPU."](http://www.cs.binghamton.edu/~millerti/nyuziraster.pdf)Performance Analysis of Systems and Software (ISPASS), 2016 IEEE International Symposium on. IEEE, 2016.
* Pang, Yalong, et al. ["Instruction set extension and hardware acceleration for SVM application toward a vector processor."](https://ieeexplore.ieee.org/document/8368818) SoC Design Conference (ISOCC), 2017 International. IEEE, 2017.
* Bauer, Wolfgang, et al. ["Programmable HSA Accelerators for Zynq UltraScale+ MPSoC Systems."](https://link.springer.com/chapter/10.1007/978-3-030-10549-5_57) European Conference on Parallel Processing. Springer, Cham, 2018. (Integration of Nyuzi on Zync UltraScale MPSoC, using HSA Foundation Standards LibHSA and HSAIL/BRIG intermediate language)
* [Compiling Parallel Kernels in Rust](https://github.com/rkruppe/spmd-vectorize)
* [Nyuzi on Xilinx Ultrascale+ ZCU102](https://github.com/mkessler001/NyuziProcessor) Institute of Computer Technology (ICT) at TU Wien, Vienna, Austria
* Jinchuan, Zhang (2017) [Research and Implementation of Heterogeneous Multiprocessor Embedded Platform](http://cdmd.cnki.com.cn/Article/CDMD-10614-1017077693.htm) (Master's Thesis) University of Electronic Science and Technology, China
* [Integration of Nyuzi with ZC706 board](https://github.com/chuan573906361/arm_nyuzi)
 
# Misc

* [[Gallery]]
* [XV6 Operating System Port](https://github.com/jbush001/xv6-nyuzi)
* [[Similar Projects]]
