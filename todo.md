# todo
- Move computation of strided load/store offset into strand select stage with adder and eliminate multiplier.
- Handle nan and inf for multiplies
- Handle (exponent) overflow and underflow for floating point multiplies and adds
- Wide dcache path for single-cycle block loads/stores
- pipelined fp reciprocal (newton/raphson?)
- Finish implementing load_linked (change in writeback stage to write 1)
- Branch on load to PC (need to implement rollback from writeback stage)
- Call instruction that saves return address in r30


 