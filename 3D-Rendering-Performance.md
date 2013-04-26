The 3D engine is located in [firmware/3d-engine](https://github.com/jbush001/VectorProc/tree/master/firmware/3d-engine). It uses a very simple design. The four hardware strands pull jobs out of a single, shared work queue (in LIFO order, to minimize the queue length and keep jobs moving downstream) and execute them to completion. Each job may in turn enqueue jobs for downstream stages with the results of its processing.  In this program, there are only a few types of jobs:
* A single job at the beginning transforms the vertices and batches them into triangles, creating a new job for each one.
* Each rasterization job computes the coverage of a triangle and creates jobs to fill the pixels.  It does this by recursively subdividing the scene into 4x4 grids and creating many smaller jobs with coverage masks (more information about the general algorithm is available [here](http://www.drdobbs.com/parallel/rasterization-on-larrabee/217200602)).
* Fill jobs write the pixel values into the framebuffer.  This is where more complex pixel shading normally would be performed, but in this case the "shader" just selects a hardcoded flat color value.

The result is the following:

![Output](3d-engine-output.png)

I profiled this by logging program counters of issued instructions and tabulating results by function with a script. 

![Profile Graph](3d-engine-profile.png)

Almost a third of the time is spent just acquiring the spinlock.  If we add the other runtime functions (AllocJob, EnqueueJob, and StrandMain), over half the execution time is spent just in task management overhead. 

Using another script (firmware/3d-engine/analyze-contention.py), I can measure how many times a spinlock looped waiting to acquire the lock.  

The results show that in only 24% of instances did a thread immediately acquire a spinlock.  In the remaining 76% of cases, it needed to loop at least once waiting for the lock. Furthermore, the spinlock is acquired a total of 726 times, but it ends up spinning a total of 3678 times. This means, if the lock were non-contended, it would take about 5x fewer instruction issue cycles.  Since the spinlock routine is the most expensive routine in the program (taking 30% of the issue cycles), this is significant.

This suggests breaking this down into multiple queues could improve performance substantially and may explain why other rendering architectures don't typically use a single work queue. 

However, if the instruction to write pixels back to the framebuffer is commented out, the program takes 21% longer to finish executing, because there is higher contention for the lock (and threads that are spinning on the lock are consuming execution cycles). Currently, the amount of work done to fill pixels is relatively small in this program.  If a true shader were used, each of those jobs would spend more time interpolating parameters and executing the shader, which would presumably reduce contention.

### Multi-core performance

When a second core is enabled (8 hardware threads total), performance increases only about 30%:

<table>
 <tr><th>Num Cores<th>Total Cycles<th>% time waiting on dcache
 <tr><td>1<td>85677<td>21%
 <tr><td>2<td>63922<td>27%
</table>

The difference in time waiting on the L2 cache is not increased by a huge amount. Presumably the contention for the shared work queue has consumed the extra cycles.