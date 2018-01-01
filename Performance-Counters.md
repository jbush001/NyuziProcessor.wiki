Performance counters measure the number of discrete events of a certain
type that occur.

| Address  |r/w |Environment|Description|
|----------|----|-----|-----------------|
| ffff0200 |  w | F V | Performance counter 0 event select |
| ffff0204 |  w | F V | Performance counter 1 event select |
| ffff0208 |  w | F V | Performance counter 2 event select |
| ffff020c |  w | F V | Performance counter 3 event select |
| ffff0210 | r  | F V | Performance counter 0 count |
| ffff0214 | r  | F V | Performance counter 1 count |
| ffff0218 | r  | F V | Performance counter 2 count |
| ffff021c | r  | F V | Performance counter 3 count |

The following performance events are available

| Index | Event |
|-------|-------|
| 0     | L2 writeback |
| 1     | L2 cache miss |
| 2     | L2 cache hit |
| 3     | Interrupt |
| 4     | Store rollback (core 0) |
| 5     | Store |
| 6     | Instruction retired |
| 7     | Instruction issued |
| 8     | L1 instruction cache miss |
| 9     | L1 instruction cache hit |
| 10     | Instruction TLB miss |
| 11    | L1 data cache miss |
| 12    | L1 data cache hit |
| 13    | Data TLB miss |
| 14    | Unconditional branch |
| 15    | Conditional branch, taken |
| 16    | Conditional branch, not taken |

Events 3-16 are duplicated for each core, starting at index 17