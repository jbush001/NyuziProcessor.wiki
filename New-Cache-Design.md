# New Cache Design

_notes_

### Data Cache Load Miss Queue
The load miss queue stores missed L1 cache loads that are waiting to be filled by the L2 cache.  Each entry has the following bits:
<table>
  <tr><th>Name<th>Size<th>Description
  <tr><td>State<td>2<td>State of this entry
    <ul>
      <li>00 - Unused
      <li>01 - Queued, not sent to L2
      <li>10 - Sent to L2, waiting for response
    </ul>
  <tr><td>Line<td><td>Index of line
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
  <tr><td>Way<td>2<td>Way that data should be stored in
  <tr><td>Address<td>32<td>Address of data to access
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
