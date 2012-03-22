![Pipeline Diagram](graphics-pipeline.png)

This is a very high level diagram of the software 3D rendering pipeline.  Optimizations like early-Z are ignored for now.  The stages are:

# Stages in the Pipeline
## Vertex Shade

Each vertex has a number of attributes attached to it by client software.  These are stored in vertex buffers.  During rendering, a small program runs that translates these into parameters.  Examples of parameters are normal vectors, colors, or texture coordinates. For the most part, the pipeline doesn't actually care what these actually represent.  They will be transparently interpolated and passed to the pixel shader later in the pipeline.  The exception is the vertex coordinate.  The vertex shader will return a 4 element homogenous coordinate vector (in screen coordinate space) which contains [ x y z w ]  These are used explicitly by other elements in the pipeline to render triangles.

The vertex shader in modern pipelines is typically provided by the client software.  

The vertex shader runs 16 instances in parallel, once in each vector lane.  

## Perspective Divide

In this stage, the X and Y coordinates in the position vector are divided by the W element.  The W element allows programmers to control the perspective division using a matrix.  If the programmer multiplies incoming coordinates by the following matrix:

    | 1 0 0 0 |
    | 0 1 0 0 |
    | 0 0 1 0 |
    | 0 0 1 0 |

w will be set equal to z, effectively scaling them for distance.  An identity matrix will do no perspective division.

## Triangle Setup

This just grabs the computed vertex parameters in groups of 3, using indices in the index buffer and passes them to the next stage.

## Rasterize

Compute the pixels that are inside the triangle.

## Interpolate

The vertex shader only computes parameters at the vertices, but the pixel shader 
requires the value at each pixel.  The interpolator computes the intermediate 
values by scaling them across the triangle.  Although this is a linear 
interpolation, the previous stage delivered coordinates in screen space, so we 
must do a little extra work to make this perspective correct.  

#### Divide the parameter (we'll call it c) by Z at each of the vertices:

    c'0 = c0 / z0
    c'1 = c1 / z1
    c'2 = c2 / z2
   
#### Compute the delta X and delta Y of these parameters across the triangle.  
First, create horizontal and vertical lines from a point in the triangle and extend
the opposite edge to intersect them:

![extended triangle](extended-triangle.png)

    edge_slope = (x2 - x1) / (y1 - y2)

    x3 = x1 + (y3 - y1) * edge_slope
    y3 = y0

	x4 = x0
	y4 = y1 + (x1 - x0) *  1/edge_slope 

#### Now compute the value of the parameters at these two points
by linearly projecting them:

    distance_i,j = sqrt((x_j - x_i)^2 + (y_j - y_i)^2)
    dC = (c_2 - c_1) / distance_1,2
    c'3 = c2 + distance_2,3 * dC
    c'4 = c1 - distance_1,4 * dC
 
#### Then compute the X and Y gradients (which are constant across the entire triangle):

    dC/dX = (c'3 - c'0) / (x_3 - x_0)
    dC/dY = (c'4 - c'0) / (y_4 - y_0)

#### Once these are computed, we can compute c'x,y for any point in the triangle:

    c'x,y = (x - x_0) * dC/dX + (y - y_0) * dC/dY + c_0 
   
Also compute Z at that point (z_x,y) using the same procedure to above

#### Use the reciprocal to find the actual parameter value.

     c_x,y = c'x,y / z_x,y

## Pixel shade

The pixel shader takes interpolated parameters from the last step and produces a color value.  It may do texture fetches as part of this process.

The pixel shader in modern pipelines is typically provided by the client software.

The pixel shader runs 16 instances in parallel, once in each vector lane.  

## Framebuffer Operations

The pixel is written back to the frame buffer.  It may have other operations like alpha blending or stenciling applied.

# Architecture

Almost all of the stages in the pipeline are highly amenable to parallelization.  However, the draw primitives are order dependent, so the pixels must be put back into order at some point in the pipeline before FB ops.  

There are a number of independent cores and strands that can execute the tasks.  The workload must be broken down to an appropriate granularity.  There are a number of considerations:

* Between any two tasks is a memory buffer that contains the results from the previous computation. The finer the granularity, the more memory traffic may be generated.
* Having too fine a granularity can result in excess synchronization overhead, since locking is required for each hand-off.  
* Having too coarse a granularity can end up with resources that are under or overutilized.  
* Since strands share an L1 cache, it is desirable to have strands on the same core work on the same task so there is some memory locality.