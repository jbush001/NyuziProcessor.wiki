![Pipeline Diagram](graphics-pipeline.png)

This is a very high level diagram of the software 3D rendering pipeline.  Optimizations like early-Z are ignored for now.  The stages are:

# Stages in the Pipeline
## Vertex Shade

Each vertex has a number of attributes attached to it by client software.  These are stored in vertex buffers.  During rendering, a small program runs that translates these into parameters.  Examples of parameters are normal vectors, colors, or texture coordinates. For the most part, the pipeline doesn't actually care what these actually represent.  They will be transparently interpolated and passed to the pixel shader later in the pipeline.  The exception is the vertex coordinate.  The vertex shader will return a 4 element homogenous coordinate vector (in screen coordinate space) which contains [ x y z w ]  These are used explicitly by other elements in the pipeline to render triangles.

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

The vertex shader only computes parameters at the vertices, but the pixel shader requires the value at each pixel.  The interpolator computes the intermediate values by scaling them across the triangle.  Although this is a linear interpolation, the previous stage delivered coordinates in screen space, so we must do a little extra work to make this perspective correct.  The easiest way to do this is to divide the parameter value by the Z coordinate at each of the three vertices.  This value is then linearly interpolated over the surface of the triangle.  In order to compute the actual value at a pixel, the value from the previous step is divided by 1/z at the pixel location.

## Pixel shade

The pixel shader takes interpolated parameters from the last step and produces a color value.  It may do texture fetches as part of this process.

## Framebuffer Operations

The pixel is written back to the frame buffer.  It may have other operations like alpha blending or stenciling applied.

