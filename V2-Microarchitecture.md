The version 2 microarchitecture is a complete redesign, implementation of which is currently in progress.  Goals were:
- Improve clock rate
- Scale up to larger core counts

## Status
- Floating point execution pipeline working (add/sub/mul/reciprocal)
- L1 instruction and data caches implemented
- Ring bus protocol implemented and tested for single core
- Cache coherence protocol implemented but not tested
- L2 cache not implemented

## Execution Pipeline
<center>![Pipeline Diagram](https://github.com/jbush001/GPGPU/wiki/v2-pipeline-diagram.png)</center>

### Instruction Fetch
- Maintains a program counter for each thread.
- Each cycle, it selects a thread using a round robin algorithm and issues 
its program counter to the instruction cache. It skips threads that are 
already waiting on an instruction cache miss or if the corresponding 
instruction FIFO is almost full.
- The tag stage contains four tag banks (one for each way in the
instruction cache). The low bits of the instruction address (set) index 
into the memories. Tag banks have one cycle of latency.
- In the next stage, combinational logic compares each of the results read from the tag memories
to the requested tag. If there is a cache hit, the instruction cache data
address (formed from the way index and the set index) is issued
to the instruction cache memory, which also has one cycle of latency.
- Data memory is naturally updated a cycle after tag memory because of the way
the ring interface is structured.  This ensures there isn't a hazard in this implementation
that reads from data memory a cycle after checking the tag.

### Decode
- Depending on instruction format, determine which operands are present, use multiplexers 
to extract them from the proper location within the instruction and map them to register 
file ports.
- Determine the latency of the instruction (number of execution stages in the pipeline), 
which later stages will use. Enqueue the returned instruction in the corresponding
instruction FIFO.

Decode must occur before schedule is because the latter uses this information to track 
register dependencies.

### Schedule
* Select a thread in a round robin fashion to issue an instruction from. 
* A scoreboard tracks read-after-write dependencies and write-after-write dependencies.
One bit is reserved for each register. Each time this stage issues an instruction, the bit 
corresponding to the destination register for that instruction is set to indicate it is busy. 
If the destination or one of the source operands of the next instruction is set in the
scoreboard, that strand will not be issued that cycle (the former handles WAW and WAR dependencies,
the latter RAW).
* When a rollback occurs, destinations for squashed instructions must be cleared in 
the scoreboard.
* When the instruction completes in the writeback stage, a signal goes back to
the scoreboard to clear the pending bit. 
* There is a hazard at the writeback stage because execution units have pipelines of 
different lengths. This means instructions issued in different cycles can arrive in the same 
cycle.  Since there is only one write port on the register file, only one instruction can
be retired per cycle. This stage schedules around that by keeping a shift register that 
tracks instructions in the pipeline and avoids issuing instructions that would conflict.
* The schedule stage also maintains a finite state machine for each thread. If the
thread blocks on a data cache access, it will be marked unrunnnable until the
cache signals it has gotten the data.
* There is general support for multi-cycle instructions. When one is encountered,
the same instruction will be issued multiple times with an additional signal that indicates
which cycle this is. This includes:
  * Scatter/gather memory transfers, which need a separate cycle per lane
  * If the number of execution units is configured to be less than the vector width.

### Operand fetch
The source register indices are issued to the register file, which has
one cycle of latency.

The results then go to one of the following pipelines.

### Long latency arithmetic pipeline
Used for floating point operations and integer multiply.
Addition:
* Compare exponents
* Align smaller significand by shifting
* Add/subtract (invert the significand for logical subtraction).  Rounding occurs here.
* Leading zero detection
* Normalize/Round.  Post normalization rounding is only necessary for overflows.

Multiplication
* Multiply stage 1/Subtract exponents
* Multiply stage 2
* Multiply stage 3
* Multiply stage 4
* Normalize/Round (shared with addition pipeline)

### Short latency arithmetic pipeline
Simple operations (integer, logical) that can execute in one stage.
This also checks for branches and dispatches them.

### L1 data cache
Similar to the instruction cache, the first stage performs a tag lookup and the
second stage does the data access, which can be either a read or a write. The
cache is write-back/write-allocate.

### Changes from previous architecture
- It is more deeply pipelined to improve clock rate. The instruction and data caches 
now have two stages, and the floating point arithmetic pipeline is longer.
- A scoreboard is used to track RAW and WAW dependencies. The previous implementation
would stall a thread whenever a long latency instruction was issued. The new design allows
multiple non-dependent, long latency instructions from the same thread to be in the 
pipeline. Part of this is to compensate for the longer arithmetic pipeline without
having to add more threads, but it is also an attempt to improve utilization in general.
This also necessitated moving the decode stage before the schedule stage.
- The arithmetic and memory pipelines are now structured in parallel instead of being end-to-end.
- The bypass network is gone. This was a timing critical path in the previous design.
Because the arithmetic and memory stages are now parallel, there are no places where
an intermediate result can be forwarded.
- Because of the way the pipeline is laid out, there is now only one point where rollbacks
can be triggered from (the writeback stage). This simplifies the rollback logic 
because it no longer needs to reconcile simultaneous rollbacks for multiple threads. There 
is simply a  'rollback_thread' signal that goes to all stages. Each can check the current 
thread  against it and rollback if there is a match. This reduces combinational delay.

## Interconnect
### Design
- Unidirectional ring bus for high clock speeds and scalability
- Write back/write allocate L1 data caches
- The ring is wide enough to contain an entire cache line
- Snoop based cache coherence protocol
- Non exclusive/non inclusive L2 cache

![Ring Overview](https://github.com/jbush001/GPGPU/wiki/v2-ring-diagram.png)

The cache coherence prototol is a 3 state (MSI) snooping protocol. It is based on the 
ideas described in this paper: "Cache Coherence on a Slotted Ring" Luiz A. Barroso and Michel Dubois 
http://barroso.org/publications/ring_coherence.pdf. This is a "greedy order" algorithm.

Implementing cache coherence on a ring bus has challenges that a shared bus doesn't have. Messages cannot be atomically, simultaneously broadcast to all nodes and messages will be received in different orders by different nodes based on the position in the ring. The central concept in this protocol is that each physical cache line address has an owner. The protocol guarantees that there is never more than one owner at a time. The owner always has the most up-to-date version of a cache line. The owner also acts as an arbiter for any read or write requests for the line. By default, the L2 cache owns all cache lines.

There are two types of coherence messages that traverse the ring: probes and block
- Probe:
 - A broadcast message that is removed by the sender after traversing the entire ring
 - Responses are piggybacked in the request. There are fields reserved in a request packet that are modified by the responding node ('ack' and 'data').
- Block:
 - A point-to-point message from one node to another.
 - Are removed by the receiver 
 
The protocol is structured so responses never need to be buffered.  They will either be piggy-backed onto the request packet or will replace a packet that was removed from the ring.  This simplifies the implementation.

Packet fields

| Name | Size | Description
| ---- | ----- | ---- |
| Valid | 1 | True if this has a message, false if it is availble to insert a message
| Packet Type | 3 | Describes contents of rest of packet (table below)
| Ack | 1 | Indicates success for INVALIDATE and READ_EXCLUSIVE messages
| Need Writeback | 1 | Indicates the receiving node should writeback to the L2 cache.
| Dest Node | _n_ | Which node should remove the message from the ring. For probe messages, address of source, for block messages, address of recipient.
| Address | 32 | Memory address of cache line
| Data | 512 | Cache line contents

Coherence Packet types:

| Name | Type | Meaning |
| ---- | ----- | ---- |
| read_shared | Probe | Request a cache line in the shared (read only) state
| write_invalidate | Probe | Request from a processor to set a cache line to the modified state
| l2_writeback | Block | Copies dirty data back to the L2 cache
| flush | Probe | Copies dirty data back to the L2 cache and cause it to flush its own data to main memory
| invalidate | Probe | Removes a specific address from all L1 caches.

### Cache Line State Machine

![State Machine](https://github.com/jbush001/GPGPU/wiki/v2-state-machine.png)

### Message Transfer
* All nodes on the ring will snoop probe messages, doing a tag lookup based on the address
in the message to determine if the data is in their cache, which state it is in, and
if there are pending transactions for that cache line.
* Only the owning node may respond to probe requests. By this manner, the owning node 
implicitly arbitrates requests to make a line exclusive for writing. In any cycle, there
is never more than one node that considers itself the owning node (however, when a message
is in transit, there may be temporary situations where no node considers itself an owner)
* If the sending node receives its probe message and it does not have the ack bit
set, it will resend the request.
  * If it is in the write pending state, it will invalidate the currently cached data
    if present (since another node won the arbitration and has modified a line)
* There are scenarios where the owning node will get reset before a probe 
message reaches it. In this case, the ack field will not be set when the 
probe reaches the sender and the sender will retry.
* The instruction cache is simpler because it never does writebacks or snoops.  It must be manually
invalidated.
* When a node consumes a response from the ring, it will leave that slot empty rather than
attempting to insert a new request into that slot (the exception to this is a writeback packet if the filled
cache line was dirty). This helps ensure fairness and avoids starvation.

### Write Invalidation
* When a processor wants to write and the cache line is not in the `modified` state 
it will send a `write_invalidate` request.  This will occur both if the data is already
stored in the `shared` state or if it is not present in the cache.  This might more properly be called 'request ownership'.
* When the owning node snoops a `write_invalidate` probe, it will invalidate 
its own copy, set the ack bit, and insert the contents of the cache line into the data 
field of the probe packet. __In this manner, it transfers ownership to the requesting node.__  A fresh copy of the data is always included with `write_invalidate` requests.
* Whenever the L2 cache receives a `l2_writeback` message, it will clear its ownership
directory for that line.
* When the owning node snoops a `read_shared` probe, it will set the state of the cache line
back to `shared`.  It will acknowledge the message and respond to the sending node. The `need_writeback` bit in the packet will be set. When the sending node receives the response, it will do one of two things:
 - If it does not have a dirty line that requires writeback, it will cache the new line in the `shared` state. It will send a `writeback` packet to the L2 cache with the same data, __transferring ownership back to the L2 cache.__ 
 - If it does have a dirty line that requires `writeback`, there is a conflict because it can only send one message (there is no way to buffer messages).  As such, it will send a `writeback` for the old line that is being replaced and will cache the new line to the `modified` state, __transferring ownership to the requesting node.__
* If a node has a write pending and it receives a `write_invalidate` probe, it ignores it.  The owning node will determine who wins.
* Any non-owning caches that snoop a `write_invalidate` probe and have the line cached 
will invalidate it. 
* If a processor is in the `read_pending` state and snoops a `write_invalidate` message,
it will set the state of the cache line to `invalidated`.  When it receives the acknowledgement, 
it will resend the original request to prevent a race condition where another read request comes in and sets the state to `read_pending` before the original response is received_
* The L2 cache tracks which processor nodes caches own cache lines and will update this 
directory when it snoops `write_invalidate`
* When a cache receives a response to the `write_invalidate` message, it must update
the cache line in the same cycle (the next message could be another `write_invalidate`
that would require the cache to remove the dirty line)
* If a write request occurs while a read request is pending, the write invalidate will
be sent.  The response to the read request will be ignored.

### Atomic Transactions
* Atomic transactions leverage the existing coherence protocol. There is no need for special handling in the ring protocol.
* Each core tracks an latched atomic address per thread
* An atomic load will acquire the cache line for **write** access and update the latched atomic address.
* If a cache line is invalidated by a bus transaction (that is, transitions from the exclusive state), it will clear the latched atomic address
* If another thread on the same core writes to the latched atomic address, it will be cleared.
* When an atomic store is performed, it will check if the latched atomic address is valid and matches the store address.  If so, it will perform the store. If not, it will set 0 as the result of the instruction and won't perform the store. The software in most cases will then retry with a new atomic load/store.
* Note that atomic stores cannot miss the cache (as a consequence of the rules above).

### Implementation

![Ring Station](https://github.com/jbush001/GPGPU/wiki/v2-dcache-ring.png)

Note that the cache tag memory only tracks states `invalid`, `read_shared`, and `modified`.  The
read and write pending states are implicit states that are inferred by the presence
of entries in the miss queue.

Each processor node on the bus has a three stage pipeline that bus packets go through:
- The first stage performs the snoop.  The address is forwarded to cache tag memory (which
has one cycle of latency; the result will be ready in the next stage).  This stage also
checks to see if the requested address is pending in the miss queue. 
- The second stage interprets the result from cache tag memory.  The state machine for the 
line is updated (both with writeback signals to tag memory and to the miss queue). This stage may
insert new messages into empty slots. If needed, the address of is issued to cache data memory. 
This may be either:
  - The contents of the line to be replaced if this is an acknowledgment and an eviction is required.
  - The contents of the existing line if this node is the owner and is being invalidated
- In the third stage, the contents of cache memory become available and may be inserted into the outgoing
packet.

The processor pipeline access the cache with two pipeline stages:
- The first stage does a tag check to see if the tag is present and in the correct state.
- In the second stage, if this was a cache miss, a result is put into the miss queue.
  If it was not a cache miss, data memory is accessed.
  
Tag and data memory have forwarding logic that automatically returns the newly written data
when the same address is written and read in the same cycle, which avoids update hazards.

The pending miss queue tracks which transactions are outstanding. Note that there are a number 
intermediate cache line states that are not actually stored in the cache metadata. This unit tracks
these states while transactions are outstanding. It contains the following information:

|  Field | Description |
|--------|-------------|
| Waiting thread | A bitmask that keeps track of which threads are waiting on this entry |
| Address | Memory address
| Write Mask | Write mask which indicates which byte lanes are to be written
| Write Data | Cache line sized block of data to be written
| State  | State of this entry

Entry states can be:
* Not pending
* Entry is valid but not sent on ring
* Entry sent but not acknowledged
* Entry acknowledged
* Entry invalidated
* Entry is waiting on L2 miss

There is a separate queue for flush requests.  These must originate in the first stage of the ring controller and can only if there is an empty slot in the ring.  The first stage does a tag lookup in the L1 data cache to determine if the data is present and dirty. The second stage clears the dirty bit. The third fills in the data field of the outgoing packet.  A `flush` message is sent, which is similar to a `writeback`, but causes the L2 cache to also perform a flush.

Invalidates are similar except stage 2 clears the valid state of the line if present. There is no writeback.  An `invalidate` probe message is sent which causes the L2 cache and all other L1 data caches to clear the contents.

The L2 cache is pipelined as well. When an L2 miss occurs, it will enqueue the request packet into an internal queue. A state machine will fulfill the request from the system memory interface.  When the request is complete, it will reissue the original request into the beginning of the L2 pipeline along with the data that was fetched from system memory (this arbitrates with incoming requests from the ring, with the latter taking priority).  As the request moves through the queue, it updates the state of the L2 cache.  Finally, the response for that request will be sent onto the ring.

If the L2 miss queue is full, the L2 miss will nack incoming miss requests. (_what to do with writeback requests, which do not have a retry mechanism_?)

A separate queue is used for l2 writebacks, which occur when a L2 fill is in the pipeline. The system memory interface arbitrates between writebacks and miss requests.
* The simplest implementation would be to have writebacks take priority. This avoids a few edge cases: 
 - A entry is in the writeback queue and a read miss occurs subsequently. Without some kind of bypass logic, stale old data would be potentially fetched for that line.
 - The writeback queue fills up.
* A more sophisticated implementation would allow multiple misses to be outstanding, which would better cover system bus latency.

### Examples

#### Read Miss
1. A read request comes in the processor pipeline.  It queries both the cache tag RAM and
checks the miss queue.
2. In the next cycle, it sees that it is not present or pending a load.  It writes the
request into the miss queue.  The thread is rolled back and put into an unrunnable state.
3. The ring pipeline detects that there is a slot available in the ring and that there is
a request pending.  It inserts a new probe packet in the ring.
4. The response for the probe packet comes in some cycles later.  It goes into the first
stage of the ring pipeline that checks both tag memory and the miss queue.
5. In the second stage, finding that this miss entry was pending, it clears the pending flags
on the cache entry (which also asserts the wakeup signal to restart the thread) and 
updates tag ram to reflect that the line is now present and in the `shared` state.
  - If this needs to evict a modified cache line, it also sets up a read to cache memory
    for the line that is about to be evicted.
6. In the third stage, the data from the ring is written into cache data memory and the ack
packet is removed from the ring.
  - If a modified cache line is being evicted, the contents of the old line appear in this
    cycle. The probe ack packet is replaced with a `l2_writeback` packet
    with the old contents of the data line.  This goes to the L2 cache.

#### Collided read miss

1. A read request comes in the processor pipeline.  It queries both the cache tag RAM and
checks the miss queue.
2. In the next cycle, it sees that the line not present but is pending a load. It sets 
a bit in the strand waiting bitmask in the miss queue entry.
3. When the response comes in for the original request, the thread will be woken as above.

#### Write Miss
1. A write request comes in the processor pipeline.  It queries both the cache tag RAM and
checks the miss queue.
2. In the next cycle, it sees that the line is not in the `modified` state.  It writes the
request into the miss queue, including the data to be updated and write mask.
3. The ring pipeline detects that there is a slot available in the ring and that there is
a request pending.  It inserts a new probe packet in the ring.
4. The response for the probe packet comes in some cycles later.  It goes into the first
stage of the ring pipeline that checks both tag memory and the miss queue.
5. In the second stage, finding that this miss entry was pending, it clears the pending flags
on the cache entry and updates tag ram to reflect that the line is now present and in the
`shared` state.
6. In the third stage it will set up a write to cache memory.  This will a mixture of 
the cache data in the packet and the data to be written from the miss queue (a bytewise
multiplexer combines them)

Writeback behaves as described above.

### Open issues
- When the L2 fills a miss, there are a few cycles before the restarted thread can access it.  During this time, the line could be replaced. In the worst case, this could cause a livelock. It seems very likely spinlocks would run into this issue. A few solutions:
  * When a write miss is queued, store the write data in the miss entry. When the miss is filled, mux the write data with the data from the ring bus and store it in the L1 cache. If an invalidate occurs in the next cycle, it will get the updated data.
  * For missed reads, the fact that there are multiple cache ways mitigates this somewhat (can it be proven that it cannot lock up?  What happens if the number of threads increases?).  
  * Considered a lock bit on a cache line that prevents replacement until the suspended thread has accessed it, but it seems like this could cause deadlocks.
- How to efficiently represent cache line ownership in L2 cache
 - An inclusive cache could have it associated with l2 cache lines, but this would 
 result in extra traffic to remove lines and retain inclusion
 - Shadow entries for all processor L1 caches that have one dirty bit (larger)
