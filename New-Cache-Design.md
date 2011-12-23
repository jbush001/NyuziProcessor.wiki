# New Cache Design

A l2 cache arbiter chooses between three sources that may want to access the cache:
  - Instruction cache load miss queue
  - Data cache load miss queue
  - Store buffer

_notes_

### Load Miss Queue
Data and instruction caches work similarly.  The load miss queue stores missed L1 cache loads that are waiting to be filled by the L2 cache.  Each entry has the following fields:
<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Valid<td>1<td>
    <ul>
      <li>0 - Unused
      <li>1 - Entry is allocated an in-use
    </ul>
  <tr><td>Issued<td>1<td>
    <ul>
      <li>0 - Not issued to L2 cache yet
      <li>1 - Issued to L2 cache, waiting for response
    </ul>
  <tr><td>Tag<td>21<td>Tag (top address bits)
  <tr><td>Line<td>5<td>Index of line
  <tr><td>Way<td>2<td>Which way to store data in
  <tr><td>Strand Mask<td>4<td>One bit per strand for strands that are waiting
</table>

### Store Buffer

<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Valid<td>1<td>
    <ul>
      <li>0 - Unused
      <li>1 - Entry is allocated an in-use
    </ul>
  <tr><td>Issued<td>1<td>
    <ul>
      <li>0 - Not issued to L2 cache yet
      <li>1 - Issued to L2 cache, waiting for response
    </ul>
  <tr><td>Tag<td>21<td>Tag (top address bits)
  <tr><td>Line<td>5<td>Index of line
  <tr><td>Way<td>2<td>Which way to store data in
  <tr><td>Data<td>512<td>Data to be stored
  <tr><td>Mask<td>64<td>Which bytes are valid in store data.
</table>

### Processor->Cache Interface (PCI)

<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Operation<td>3<td>Operation code:
    <ul>
      <li>000 - Load
      <li>001 - Store
      <li>010 - Flush
      <li>011 - Invalidate
      <li>100 - Preload
    </ul>
  <tr><td>Way<td>2<td>Way that data should be stored in (valid only for load)
  <tr><td>Address<td>26<td>Address of data to access (line + tag)
  <tr><td>Data<td>512<td>Data to be stored
  <tr><td>Mask<td>64<td>Mask of which data bits are valid
  <tr><td>ID<td>4<td>ID of the requestor (0-11)
</table>
* _barrier operations presuambly don't need to interface with the L2 cache, since they can check the store buffer._

The recipient ID refers to:
  - A slot in the load miss queue for the instruction or data caches
  - A store buffer entry.

0-3 are for instruction cache load entries
4-7 are for data cache load entries
8-11 are for store buffer entries

### Cache->Processor Interface (CPI)

<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>Operation<td>3<td>Operation code:
    <ul>
      <li>000 - Load Ack
      <li>001 - Store Ack
      <li>010 - Barrier Ack
      <li>011 - Write Invalidate
    </ul>
  <tr><td>Way<td>2<td>Way that data shoudl be stored in
  <tr><td>Data<td>512<td>Return data
  <tr><td>Allocate<td>1<td>True if a store ack should update the L1 cache line (store RAW)
  <tr><td>ID<td>4<td>ID of recipient (0-11)
</table>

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

When a CPI message comes in for an entry:
  - Check if the allocate bit is set in the message.  If so, latch the contents of the data field into cache memory.
  - Set the store buffer entry as invalid.
  - If there are suspended threads, wake one of them up.
