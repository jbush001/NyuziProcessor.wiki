Test run rendering Phong shaded teapot in Verilog simulation:

![Bilinear](https://github.com/jbush001/GPGPU/wiki/teapot.png)<br>

<pre>
ran for    23594066 cycles
strand states:
 wait for dcache/store     7117741
 wait for icache     7021471
 wait for RAW dependency    25858411
performance counters:
 memory_ins_issue              7996078
 vector_ins_issue              4706963
 l2_writeback                   107596
 l2_wait                         27489
 l2_hit                        1845094
 l2_miss                        149169
 l1d_hit                       5304736
 l1d_miss                       233465
 l1i_hit                      22520284
 l1i_miss                          253
 store                         1772348
 instruction_issue            20148775
 instruction_retire           19249183
 mispredicted_branch            471772
 uncond_branch                  161862
 cond_branch_taken              852938
 cond_branch_not_taken          452720
</pre>

Currently, this achieves around 85% issue utilization: about 15% of cycles do not have an instruction ready to issue. Increasing the number of threads does not appear to improve this.

|cycles|%total|function
|-----|-----|-----
|13549548| 67.24%| main
|1556715| 7.72%| &#95;ZN6render10Rasterizer13subdivideTileEiiiiiiDv16&#95;iS1&#95;S1&#95;S1&#95;S1&#95;S1&#95;iii
|1299103| 6.44%| &#95;ZN6render21ParameterInterpolator13computeParamsEffPDv16&#95;fRS1&#95;
|1014354| 5.03%| render::PixelShader::fillMasked(int, int, unsigned short)
|711966 |3.53%| memset
|584456| 2.9%| render::ParameterInterpolator::setUpParam(int, float, float, float)
|363428| 1.8%| render::LinearInterpolator::init(float, float, float, float, float, float, float, float, float)
|214422| 1.06%| &#95;ZN16PhongPixelShader11shadePixelsEPKDv16&#95;fPS0&#95;t
|195072| 0.96%| render::Rasterizer::fillTriangle(render::PixelShader*, int, int, int, int, int, int, int, int)
|186148| 0.92%| memcpy
|138667| 0.68%| render::Surface::clearTile(int, int, unsigned int)
|101532| 0.5%| render::ParameterInterpolator::setUpTriangle(float, float, float, float, float, float, float, float, float)
|67653| 0.33%| render::PixelShader::setUpParam(int, float, float, float)
|62078| 0.3%| render::Surface::flushTile(int, int)
|58271| 0.28%| render::VertexShader::processVertices(float*, float const*, int)
|13393| 0.06%| &#95;ZN17PhongVertexShader13shadeVerticesEPDv16&#95;fPKS0&#95;i
|13317| 0.06%| render::PixelShader::setUpTriangle(float, float, float, float, float, float, float, float, float)
|8390| 0.04%| render::LinearInterpolator::LinearInterpolator()
|7797| 0.03%| Matrix::operator*(Matrix const&) const
|1015| 0.0%| PhongVertexShader::PhongVertexShader(int, int)
|540| 0.0%| render::ParameterInterpolator::ParameterInterpolator(int, int)
|227| 0.0%| render::PixelShader::PixelShader(render::RenderTarget*)
|195| 0.0%| runtime::Fiber::initSelf()
|183| 0.0%| render::Surface::Surface(int, int, int)
|84| 0.0%| operator new(unsigned int)
|77| 0.0%| render::VertexShader::VertexShader(int, int)
|66| 0.0%| &#95;start
|49| 0.0%| allocMem(unsigned int)
|12| 0.0%| render::Rasterizer::Rasterizer()
|9| 0.0%| runtime::Core::addFiber(runtime::Fiber*)
|4| 0.0%| operator delete(void*)

The majority of time is spent in main. This is probably mostly related to bin assignment. For each bin, it walks through all of the triangles and does two checks: a bounding box check to determine if the triangle potentially overlaps the bin and a backface culling check.  There is quite a bit of redundancy here.  This would probably be the first place to optimize.

Here are the totals while rendering the Torus, which has fewer triangles:

<pre>
ran for     5342468 cycles
strand states:
 wait for dcache/store     4691351
 wait for icache     1223904
 wait for RAW dependency     5033241
performance counters:
 memory_ins_issue              1851068
 vector_ins_issue               992488
 l2_writeback                    96847
 l2_wait                         27128
 l2_hit                         400714
 l2_miss                        102820
 l1d_hit                        971472
 l1d_miss                        82611
 l1i_hit                       4909557
 l1i_miss                          265
 store                          420678
 instruction_issue             4198308
 instruction_retire            3737101
 mispredicted_branch             82545
 uncond_branch                   58938
 cond_branch_taken              131861
 cond_branch_not_taken           72760
</pre>
|Cycles|% Total|Function
|----|----|----
|1564323|37.26%|main
|696519|16.59%|render::PixelShader::fillMasked(int, int, unsigned short) const
|683209|16.27%|_ZNK6render21ParameterInterpolator13computeParamsEffPDv16_fRS1_
|632492|15.06%|_ZN6render10Rasterizer13subdivideTileEiiiiiiDv16_iS1_S1_S1_S1_S1_iii
|138793|3.3%|render::ParameterInterpolator::setUpParam(int, float, float, float)
|124925|2.97%|render::Surface::clearTile(int, int, unsigned int)
|86036|2.04%|render::LinearInterpolator::init(float, float, float, float, float, float, float, float, float)
|62444|1.48%|render::Surface::flushTile(int, int)
|45931|1.09%|_ZNK18GourandPixelShader11shadePixelsEPKDv16_fPS0_t
|45809|1.09%|render::Rasterizer::fillTriangle(render::PixelShader*, int, int, int, int, int, int, int, int)
|41220|0.98%|memcpy
|25136|0.59%|render::ParameterInterpolator::setUpTriangle(float, float, float, float, float, float, float, float, float)
|16017|0.38%|render::PixelShader::setUpParam(int, float, float, float)
|8430|0.2%|memset
|7759|0.18%|Matrix::operator*(Matrix const&) const
|6269|0.14%|render::VertexShader::processVertices(float*, float const*, int) const
|4783|0.11%|render::LinearInterpolator::LinearInterpolator()
|3457|0.08%|render::PixelShader::setUpTriangle(float, float, float, float, float, float, float, float, float)
|2023|0.04%|_ZNK19GourandVertexShader13shadeVerticesEPDv16_fPKS0_i
|1188|0.02%|GourandVertexShader::GourandVertexShader(int, int)
|546|0.01%|render::ParameterInterpolator::ParameterInterpolator(int, int)
|305|0.0%|render::Surface::Surface(int, int, int)
|218|0.0%|render::PixelShader::PixelShader(render::RenderTarget*)
|192|0.0%|runtime::Fiber::initSelf()
|83|0.0%|operator new(unsigned int)
|78|0.0%|render::VertexShader::VertexShader(int, int)
|58|0.0%|_start
|36|0.0%|allocMem(unsigned int)
|12|0.0%|render::Rasterizer::Rasterizer()
|9|0.0%|runtime::Core::addFiber(runtime::Fiber*)
|4|0.0%|operator delete(void*)
