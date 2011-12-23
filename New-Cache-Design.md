# New Cache Design

_notes_

### Load Miss Queue
Data and instruction caches work similarly.
The load miss queue stores missed L1 cache loads that are waiting to be filled by the L2 cache.  Each entry has the following fields:
<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>State<td>2<td>State of this entry
    <ul>
      <li>00 - Unused
      <li>01 - Queued, not sent to L2
      <li>10 - Sent to L2, waiting for response
    </ul>
  <tr><td>Tag<td>21<td>Tag (top address bits)
  <tr><td>Line<td>5<td>Index of line
  <tr><td>Way<td>2<td>Which way to store data in
  <tr><td>Strand Mask<td>4<td>One bit per strand for strands that are waiting
</table>

In the case of a collided load, the strand mask is updated to add an additional waiter.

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
      <li>101 - Barrier
    </ul>
  <tr><td>Way<td>2<td>Way that data should be stored in (valid only for load)
  <tr><td>Address<td>26<td>Address of data to access (line + tag)
  <tr><td>Data<td>512<td>Data to be stored
  <tr><td>Mask<td>64<td>Mask of which data bits are valid
  <tr><td>Strand<td>2<td>Strand ID of requestor
</table>
* _Need a way to determine whether the load is for the dcache or icache_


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
  <tr><td>Strand<td>2<td>Strand ID of requestor
</table>

### Misc Requirements


**IFU**

- Handle collided icache loads.  This will probably obviate the naeed for the hack that is currently in to detect when a load finishes the same cycle the same line is requested.

**MAU/DCache**

- Need extra store buffer entries
  * Need to keep track if whether a strand is blocked on the store buffer vs. just has a write queued.
- Need four entries for load misses.
- If a load miss occurs while an entry is in the store buffer, then the line will be stale once the store buffer entry is flushed.  Need a mechanism for resolving this.  One idea would be to have the L2 cache update the L1 cache line when a write occurs instead of doing it directly in the L1 cache.  This would use the same mechanism as a normal cache line fill.  The directory would determine if it needed to update the line or not.
- When dcache signals a load is complete, it needs to also flag a strand ID so we only wake up the appropriate thread.
- Need a way to handle collided cache line misses. Since the L2 will eventually trigger load completion based on a strand ID, perhaps a set of ancillary bits in each entry that tag other threads that are waiting for a specific line.
- If a thread that is waiting for a memory request is rolled back, may need to remove entries from request buffer.
- Create a new L2 arbiter that handles requests from new sources (12)
  * Store Buffers (4)
  * Load request buffers (4)
  * Instruction cache request buffer (4) 
- ~~There is a race condition in the data cache where, if a request is made in the cycle that L2 acks a load to the same address, the data will be reloaded into a different way.  This will be exposed with multiple strands. Create a test to reproduce the issue and resolve (this is already fixed in the instruction cache with an extra register.  Could probably just copy/paste rtl).~~ _Actually, this will be handled by the collided load logic.  We just need to be careful about the timing of removing a strand from the load miss queue_
