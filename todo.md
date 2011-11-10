# todo
- Move computation of strided load/store offset into strand select stage with adder and eliminate multiplier.
- Handle nan and inf for multiplies
- Handle (exponent) overflow and underflow for floating point multiplies and adds

- Create a multi stage multiplier and move it into the multi-cycle pipeline
- Make integer multiplies move through the multi-cycle pipeline instead of single cycle
- Make floating point multiplies use the multi-stage multiplier

- Wide dcache path for single-cycle block loads/stores

- pipelined fp reciprocal (newton/raphson?)

- Finish implementing load_linked (change in writeback stage to write 1)
- Implement control register moves

- Branch on load to PC (need to implement rollback from writeback stage)


 