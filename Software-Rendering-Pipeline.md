This is a very high level diagram a possible software 3D rendering pipeline.  

![Pipeline Diagram](graphics-pipeline.png)

Optimizations like early-Z are ignored for now.  The stages are:

## Vertex Shade

Each vertex has a number of attributes attached to it by client software.  These are stored in vertex buffers.  During rendering, a small program runs that translates these into parameters.  Examples of parameters are normal vectors, colors, or texture coordinates. For the most part, the pipeline doesn't actually care what these actually represent.  They will be transparently interpolated and passed to the pixel shader later in the pipeline.  The exception is the vertex coordinate.  The vertex shader will return a 4 element homogenous coordinate vector (in screen coordinate space) which contains [ x y z w ]  These are used explicitly by other elements in the pipeline to render triangles.

The vertex shader in modern pipelines is typically provided by the client software.  The vertex shader runs 16 instances in parallel, once in each vector lane.  The shader compiler is responsible for enabling this.

There are a few sub-stages:

### Vertex unpack
Vertex attributes are located in arrays in system memory.  These need to be loaded into machine registers for the shader to utilize them.  There are a few considerations:

* Each core executes the shader program on 16 vertices in parallel, using one lane of the vector register for each instance. We need to load all lanes.
* The shader supports vector types with various sizes, but internally each element is a separate register and is essentially a scalar value.
* It is possible to have a stride between elements in an array and pack multiple attributes into the same array using this mechanism.
* It is possible that a vertex array contains only a few fields on a vector type and the other ones can be initialized to zero.

Here is an example.  Say we have a vertex array that contains a 3-element vector as follows:

    +-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+----
    |  x0 |  y0 |  z0 |  x1 |  y1 |  z1 |  x2 |  y2 |  z2 |  x3 |  y3 |  z3 | ...
    +-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+-----+----

This must be expanded into vector registers as follows:

        +-----+-----+-----+-----+--
    v0  |  x0 |  x1 |  x2 |  x3 | ...
        +-----+-----+-----+-----+--
        +-----+-----+-----+-----+--
    v1  |  y0 |  y1 |  y2 |  y3 | ...
        +-----+-----+-----+-----+--
        +-----+-----+-----+-----+--
    v2  |  z0 |  z1 |  z2 |  z3 | ...
        +-----+-----+-----+-----+--

Most likely, an intermediate memory buffer will be used, which will simply be a vector-aligned array of values.  The shader code will load attributes from the array.  Scalar code will handle copying the values into the proper format.

### Execute: 

Jump to the shader program and let it work on the program.  It will stash its results in registers

### Pack:

The results must be saved into a FIFO where they can be retrieved later by the pixel shader program.

## Perspective Divide

In this stage, the X and Y coordinates in the position vector are divided by the W element.  The W element allows programmers to control the perspective division using a matrix.  If the programmer multiplies incoming coordinates by the following matrix:

    | 1 0 0 0 |
    | 0 1 0 0 |
    | 0 0 1 0 |
    | 0 0 1 0 |

w will be set equal to z, effectively scaling them for distance.  An identity matrix will do no perspective division.

## Triangle Setup

This grabs the computed vertex parameters in groups of 3, using indices in the index buffer and passes them to the next stage.  We'll also compute some of the constants for rasterization and interpolation here (these are described in the next section).

Backface culling can be done at this stage as well. This is simply a check that the triangle is wound clockwise (if it is not, you are looking at the back of it):

    (x2 - x0)(x1 - x0)  - (y2 - y0)(y1 - y0) > 0

## Rasterize

Compute which pixels that are inside the triangle.  This is parallelized using the vector unit by computing edge equations at each pixel.  If we define an edge from x0,y0 to x1, y1, our edge equations is:

![Edge Equation](edge-equation.png)

The value is positive on the "right" side of the edge and negative on the "left" side. We can create 
three equations (one for each edge of the equation).  Where all three edge equations are positive (assume
clockwise winding), we know we are inside the triangle.  

We can perform hierarchical subdivision of the space with various sized tiles.  The covered pixels need to be written back to memory in a FIFO.

## Interpolate

The vertex shader only computes parameters at the vertices, but the pixel shader requires the value at each pixel.  The interpolator computes the intermediate values by scaling them across the triangle.  Although this is a linear interpolation, the previous stage delivered coordinates in screen space, so we must do a little extra work to make this perspective correct.  The easiest way to do this is to linearly interpolate the the value over z at each point, then divide it by the interpolated value of z again to get the actual value (note
that we use 'z' to refer to the depth, but it should actually be 'w' from the coordinate above).

#### Divide the parameter (we'll call it c) by Z at each of the vertices:

    c'0 = c0 / z0
    c'1 = c1 / z1
    c'2 = c2 / z2
   
#### Linear Interpolation

We can define a linear function c that is valid for any point in the triangle.  Given the value
at one vertex c0, we can determine it at any other point in the triangle as follows, assuming
we know gx and gy, which are the slope on the x and y axes:
  
![Linear Formula](linear-formula.png)

We need to solve for gx and gy, which we can do by setting up a system of equations using the two other 
points in the triangle:

![Matrix](interp-matrix.png)
    
Using Cramer's rule:

![Cramer](gradient-cramer.png)
    
substituting:

![Solve](solve-for-gradients.png)

Then compute the value of c at 0, 0:

![ZeroZero](solve-at-00.png)

#### Computation

We can now compute the value of any value c at a point x,y using this formula:

![ZeroZero](value-at-coord.png)

Then use the reciprocal to find the actual parameter value (note, c in the previous examples was used to denote any generic variable that was interpolated over a triangle.  In this example, c and c' represent the parameter and its inverse, respectively):

![ZeroZero](perspective-convert.png)

## Pixel shade

The pixel shader takes interpolated parameters from the last step and produces a color value.  It may do texture fetches as part of this process.

The pixel shader in modern pipelines is typically provided by the client software. The pixel shader runs 16 instances in parallel, once in each vector lane.  It is similar to the vertex shader, but has a few additional constraints.  When the pixel shader requests texels from the texture mapping unit, it may need to wait a while for the results to come back.  During this time, we'd like to execute other pixel shader programs.  

This can be achieved by software context switching and a continuation mechanism.  The shader compiler must structure the code in a continuation passing style.  When it makes a call to fetch a texel, it will save its state into a data structure, which is placed on a queue.  It will pass a pointer to a code address to jump to when the function is complete.

## Framebuffer Operations

The pixel is written back to the frame buffer.  It may have other operations like alpha blending or stenciling applied.

# Architecture

Almost all of the stages in the pipeline are highly amenable to parallelization.  However, the draw primitives are order dependent, so the pixels must be put back into order at some point in the pipeline before FB ops.  

There are a number of independent cores and strands that can execute the tasks.  The workload must be broken down to an appropriate granularity.  There are a number of considerations:

* Between any two tasks is a memory buffer that contains the results from the previous computation. The finer the granularity, the more memory traffic may be generated.
* Having too fine a granularity can result in excess synchronization overhead, since locking is required for each hand-off.  
* Having too coarse a granularity can end up with resources that are under or overutilized.  
* Since strands share an L1 cache, it is desirable to have strands on the same core work on the same task so there is some memory locality.