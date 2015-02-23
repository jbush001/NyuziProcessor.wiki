Peripheral registers can be accessed by reading and writing the memory region from 0xffff0000 - 0xffffffff.
These must be 32-bit wide, aligned accesses: vector transfers or byte/short accesses are not supported.
These transfers control the following signals on the external chip interface:

| Signal | Width | Description |
|----|----|
| io_write_en | 1 | Write enable |
| io_read_en | 1 | Read Enable |
| io_address | 32 | Read/Write address |
| io_write_data | 32 | Data to be written |
| io_read_data | 32 | Response to read request |

When a read is requested, the io_read_en signal is asserted along with the desired address.  The peripheral
must drive the result one cycle later. External logic must multiplex the read response based on the selected
address.

[![read waveform](https://github.com/jbush001/NyuziProcessor/wiki/v2-execute-pipeline.png)](https://github.com/jbush001/NyuziProcessor/wiki/io-read-waveform.png)

When a write is requested, the io_write_en signal is asserted with the desired address and data:

[![write waveform](https://github.com/jbush001/NyuziProcessor/wiki/v2-execute-pipeline.png)](https://github.com/jbush001/NyuziProcessor/wiki/io-write-waveform.png)
