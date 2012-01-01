# New Cache Design

A l2 cache arbiter chooses between three sources that may want to access the cache:

  - Instruction cache load miss queue
  - Data cache load miss queue
  - Store buffer

### Load Miss Queue
Data and instruction caches work similarly.  The load miss queue stores missed L1 cache loads that are waiting to be filled by the L2 cache.  Each entry has the following fields:
<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Valid<td>1<td>Entry is in use
  <tr><td>Issued<td>1<td>Entry has been issued to L2 cache
  <tr><td>Strand Mask<td>4<td>One bit per strand for strands that are waiting
  <tr><td>Tag<td>21<td>Tag (top address bits)
  <tr><td>Line<td>5<td>Index of line
  <tr><td>Way<td>2<td>Which way to store data in
</table>

### Store Buffer

<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Valid<td>1<td>Entry is in use
  <tr><td>Issued<td>1<td>Entry has been issued to L2 cache
  <tr><td>Tag<td>21<td>Tag (top address bits)
  <tr><td>Line<td>5<td>Index of line
  <tr><td>Way<td>2<td>Which way to store data in
  <tr><td>Data<td>512<td>Data to be stored
  <tr><td>Mask<td>64<td>Which bytes are valid in store data.
</table>

For simplicity, does not do write combining right now

### Processor->Cache Interface (PCI)

(all items are outputs from processor except for ack)

<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Valid<td>1<td>There is valid data on this interface
  <tr><td>Ack<td>1<td>Acknowledgement from cache
  <tr><td>ID<td>4<td>ID of the requestor (0-11)
  <tr><td>Operation<td>2<td>Operation code:
    <ul>
      <li>00 - Load
      <li>01 - Store
      <li>10 - Flush
      <li>11 - Invalidate
    </ul>
  <tr><td>Way<td>2<td>Way that data should be stored in (valid only for load)
  <tr><td>Address<td>26<td>Address of data to access (line + tag)
  <tr><td>Data<td>512<td>Data to be stored
  <tr><td>Mask<td>64<td>Mask of which data bits are valid
</table>
* _barrier operations presumably don't need to interface with the L2 cache, since they can check the store buffer._

The recipient ID refers to:
  - A slot in the load miss queue for the instruction or data caches
  - A store buffer entry.

0-3 are for instruction cache load entries
4-7 are for data cache load entries
8-11 are for store buffer entries

### Cache->Processor Interface (CPI)

<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Valid<td>1<td>There is valid data on this interface
  <tr><td>ID<td>4<td>ID of recipient (0-11).  Will be copied from ID of request.
  <tr><td>Operation<td>2<td>Operation code:
    <ul>
      <li>00 - Load Ack
      <li>01 - Store Ack
      <li>10 - Write Invalidate
    </ul>
  <tr><td>Allocate<td>1<td>True if a store ack should update the L1 cache line (store RAW)
  <tr><td>Way<td>2<td>Way that data shoudl be stored in
  <tr><td>Data<td>512<td>Return data or invalidate address (low 5 bits) 
</table>

### Directory

The L2 cache is inclusive, meaning every line in an L1 cache always exists in the L2 cache.  The keeps track of where lines in the L2 cache are mapped.

For each line in the L2 cache, there are _n_ directory entries, where _n_ is the number of processor cores.  Each entry in the directory has a valid bit (indicating if this line exists in the given core's L1 data cache), and a way index.

So, the index consists of { core_id, l2_set, l2_way }, and each entry is { valid, l1_way }.

Directory lookups occur in a few circumstances:

 - Whenever an L2 cache line is evicted to load a new line, any L1 lines that contain this line must be evicted to maintain the inclusion property.  The L2 cache state machine has an additional state to handle this.
 - Whenever a store is performed to a line, there are two cases:

   * Any cores that have this line mapped should receive a new copy of the line.  This would traditionally be a write invalidate that would remove the line, but actually pushing a new value is actually no more expensive and prevents a subsequent strand rollback.
   * The core that did the store should have its own L1 line updated to reflect the store.  This seems a bit strange, since the L1 cache could presumably update its own line, but it prevents a subtle race condition where the core does a non-allocating store, and another strand performs a load miss.  While the entry is in the store buffer, the proper value would be returned, but once the store completes, the cache entry would be stale.  This also eliminates one write port for the L1 data cache memory, and removes the need to masking to the same.

_given that the L2 cache is non-blocking, this implies it needs two read ports, since stores will occur from the cores, but loads will occur independently_

### Use cases

#### Load Miss/Instruction Miss:

When a cache miss occurs, we first do a CAM lookup against the tag and line for all valid entries in the load miss queue.  If there is a match, we update the strand mask with our strand ID.  If there is not a match, allocate an unused entry, setting its valid bit to 1 and updating remaining fields.

When there is a valid entry in the load miss cache that has not been issued to the L2 cache, arbitrate for the L2 interface.  When access is granted, update the issued flag.

When a CPI message arrives with an ID that references the load miss queue:
  - Latch the data into data cache memory
  - Set the entry to be invalid.
  - Issue a wakeup signal with the strand mask from this strand.

_Need to handle case where a request comes in the same cycle we receive a cache ack_

#### Store 

Find an unused value in the store buffer queue.  If there are none available, block the current stand and stash the ID in a register (with one bit per strand)

When a CPI message comes into the L2 cache for an entry:

  - Check if the allocate bit is set in the message.  If so, latch the contents of the data field into cache memory.
  - Set the store buffer entry as invalid.
  - If there are suspended threads, wake one of them up.

## Cache Interconnect

All of the cores must connect to the L2 interface.  To reduce area and power usage, a simple ring bus is used.  The bus works as follows:

The ring consists of a series of stations, each of which is connected to two adjacent stations.  Each station is associated with a unit that communicates on the bus.  The station consists of a multiplexer, which can select from either the associated unit or the previous station, and a flip flop, which latches the bus signals (collectively termed a 'packet').  Each packet contains an entire PCI or CPI message, as documented above.  Packets proceed around the ring in one direction in this fashion.  When a packet reaches its destination, it is removed from the ring.

A central arbiter controls traffic on the ring by setting the state of each of the station multiplexers each cycle.  It receives a 'request' signal from each associated unit.  If a unit asserts a request signal and there is a message in the previous station, then the unit will not be able to insert a packet into the ring (since the ring cannot block, the previous message would be lost).  If a unit requests access and the previous station is empty, it is allowed to insert a packet.  The tricky part is making sure a station cannot be starved by upstream stations.  The arbiter has a priority scheme which will prevent a station from inserting a packet into an empty slot if there are downstream units that should have priority.

_there also needs to be a flow control mechanism.  Each station will have an incoming message FIFO.  When this is about to fill up, the arbiter should prevent new packets from being queued for that destination._





