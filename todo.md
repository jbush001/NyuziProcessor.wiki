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

### Directory

The L2 cache is inclusive, meaning every line in an L1 cache always exists in the L2 cache.  The keeps track of where lines in the L2 cache are mapped.

For each line in the L2 cache, there are _n_ directory entries, where _n_ is the number of processor cores.  Each entry in the directory has a valid bit (indicating if this line exists in the given core's L1 data cache), and a way index.

So, the index consists of { core_id, l2_set, l2_way }, and each entry is { valid, l1_way }.

Directory lookups occur in a few circumstances:

 - Whenever an L2 cache line is evicted to load a new line, any L1 lines that contain this line must be evicted to maintain the inclusion property.  The L2 cache state machine has an additional state to handle this.
 - Whenever a store is performed to a line in the L2 cache, any lines that contain the data in L1 caches should be updated. This would traditionally be a write invalidate that would remove the line, but actually pushing a new value is actually no more expensive and prevents a subsequent strand rollback.  Note that this includes the core that did the store.  This seems a bit strange, since the L1 cache could presumably update its own line, but it prevents a subtle race condition where the core does a non-allocating store, and another strand performs a load miss.  

## Cache Interconnect

All of the cores must connect to the L2 interface.  To reduce area and power usage, a simple ring bus will be used.  The bus works as follows:

The ring consists of a series of stations, each of which is connected to two adjacent stations.  Each station is associated with a unit that communicates on the bus.  The station consists of a multiplexer, which can select from either the associated unit or the previous station, and a flip flop, which latches the bus signals (collectively termed a 'packet').  Each packet contains an entire PCI or CPI message, as documented above.  Packets proceed around the ring in one direction in this fashion.  When a packet reaches its destination, it is removed from the ring.

A central arbiter controls traffic on the ring by setting the state of each of the station multiplexers each cycle.  It receives a 'request' signal from each associated unit.  If a unit asserts a request signal and there is a message in the previous station, then the unit will not be able to insert a packet into the ring (since the ring cannot block, the previous message would be lost).  If a unit requests access and the previous station is empty, it is allowed to insert a packet.  The tricky part is making sure a station cannot be starved by upstream stations.  The arbiter has a priority scheme which will prevent a station from inserting a packet into an empty slot if there are downstream units that should have priority.

_there also needs to be a flow control mechanism.  Each station will have an incoming message FIFO.  When this is about to fill up, the arbiter should prevent new packets from being queued for that destination._

### Cache Coherence

This system will use a directory based coherence protocol.  Since the L1 data cache is write-through, it never has dirty lines.  All that is necessary is to invalidate all other cached copies of a line when a write is made by a core.

A central directory keeps track of which lines are in which L1 caches. The L2 cache interface expliclty knows what is loaded into all of the L1 caches because it is responsible for loading data into them.  Each time a read request is made to the L2 cache from an L1 cache, the directory is updated with core ID of the L1 cache, the way and set index.  The structure of the directory reflects that of L1 cache tag memory (Note that L2 is neither inclusive or exclusive.  Cache lines in L1 may or may not be in L2 memory).

When a write request is made to L2, it consults the directory.  If there are L1 caches that contain the line that is being written to, it will issue a 'write invalidate' command to them.  Each L1 cache has a single invalidate port (it only needs one, since writes are serialized at the L2 cache by the arbiter).  When a write invalidate is received, it clears the valid bit for that line.  If that memory is accessed subsequently, the L1 cache will re-fetch the updated copy from the L2 cache.