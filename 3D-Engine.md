I profiled the 3d engine (firmware/3d-engine) running in Verilog simulation by logging program counters of issued instructions and tabulating results by function with a script. 

![Pipeline Diagram](3d-engine-profile.png)

Almost a third of the time is spent just acquiring the spinlock.  If we add the other runtime functions (AllocJob, EnqueueJob, and StrandMain), over half the execution time is spent just in task management overhead. 

Using another script (firmware/3d-engine/analyze-contention.py), I can measure how many times a spinlock looped waiting to acquire the lock.  

The results show that in only 24% of instances did a thread immediately acquire a spinlock.  In the remaining 76% of cases, it needed to loop at least once waiting for the lock. Furthermore, the spinlock is acquired a total of 726 times in the simulation, but it ends up spinning a total of 3678 times. This means, if the lock were non-contended, it would take about 5x fewer instruction issue cycles.  Since the spinlock routine is the most expensive routine in the program (taking 30% of the issue cycles), this is significant.

This suggests breaking this down into multiple queues would improve performance significantly. It also probably explains why other rendering architectures don't typically use a single work queue. 