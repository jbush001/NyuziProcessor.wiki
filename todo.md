# todo

- Add literal pool support to assembler
- Random instruction verification test

### Caches
 * Need to implement flush/invalidate/preload.
 * Uncached stores/loads.  Need a bypass path.

### Additional Instructions

- getfield, which will copy a single lane of a vector register into a scalar register
- combined bit mask/shift operation to (un)pack color values.
- Call to a register (will save link register as a side effect)

### Other

- Handle nan and inf for multiplies
- Handle (exponent) overflow and underflow for floating point multiplies and adds
- Pipelined fp reciprocal/division
   http://ee.istanbul.edu.tr/eng/jeee/main/pages/issues/is21/21011.pdf
- Saturation arithmetic
- Interrupts/Traps
  * Use rollback mechanism.  Allocate control registers to store a trap handler address and store the fault location and type.
- FP absolute value
- FP floor/frac
- Strided and scatter stores end up being rolled back for each lane because of the store buffer.  
- Move control registers out of memory access stage.  Instead, have a set of signals come out of memory access stage to read/write registers (like they are an external memory device)
- Make rtl test able to target emulator

### Performance optimizations
- Make instruction fetch stage automatically fetch from target address for unconditional branches (note that call instructions must still have a rollback because link is not forwarded properly)
- Predict conditional branches
- Suspend in strand select stage automatically when an instruction that will take a compulsory rollback is issued.
- Make memory address offsets be a multiple of the access size to increase range

## L2 cache

Notes below:

### Directory/Cache Coherence

This system will use a directory based coherence protocol.  Since the L1 data cache is write-through, 
it never has dirty lines.  All that is necessary is to update all other cached copies of a line when 
a write is made by a core.

For each line in the L2 cache there is one directory entry for each processor core.  Each entry in 
the directory has a valid bit (indicating if this line exists in the given core's L1 data cache), 
and a way index.

So, the index consists of { core_id, l2_set, l2_way }, and each entry is { valid, l1_way }.

A consequence of this structure is that the L2 cache must be inclusive, meaning every line in an L1 
cache always exists in the L2 cache.  Whenever an L2 cache line is evicted to load a new line, any 
L1 lines that contain this line must be evicted to maintain the inclusion property.  On any
L1 cache line fill, the directory must be checked and lines must be invalidated to maintain the 
inclusion propety.

When a write request is made to L2, it consults the directory.  If there are L1 caches in any cores that 
also contain the line that is being written to, it will issue a command to update them.
 
## Cache Interconnect

All of the cores must connect to the L2 interface.  To reduce area and power usage, a simple ring bus will be used.  The bus works as follows:

The ring consists of a series of stations, each of which is connected to two adjacent stations.  Each station is associated with a unit that communicates on the bus.  The station consists of a multiplexer, which can select from either the associated unit or the previous station, and a flip flop, which latches the bus signals (collectively termed a 'packet').  Each packet contains an entire PCI or CPI message, as documented above.  Packets proceed around the ring in one direction in this fashion.  When a packet reaches its destination, it is removed from the ring.

A central arbiter controls traffic on the ring by setting the state of each of the station multiplexers each cycle.  It receives a 'request' signal from each associated unit.  If a unit asserts a request signal and there is a message in the previous station, then the unit will not be able to insert a packet into the ring (since the ring cannot block, the previous message would be lost).  If a unit requests access and the previous station is empty, it is allowed to insert a packet.  The tricky part is making sure a station cannot be starved by upstream stations.  The arbiter has a priority scheme which will prevent a station from inserting a packet into an empty slot if there are downstream units that should have priority.

_there also needs to be a flow control mechanism.  Each station will have an incoming message FIFO.  When this is about to fill up, the arbiter should prevent new packets from being queued for that destination._

