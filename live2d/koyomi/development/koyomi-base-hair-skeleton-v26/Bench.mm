#import <Foundation/Foundation.h>
#import <Metal/Metal.h>
#import <MetalKit/MetalKit.h>
#include <vector>
#include <algorithm>
#include <chrono>
#include <numeric>
#include <cstdio>
using namespace std;
extern "C" {
void* csmReviveMocInPlace(void*,unsigned);
unsigned csmGetSizeofModel(void*);
void* csmInitializeModelInPlace(void*,void*,unsigned);
void csmUpdateModel(void*);
int csmGetDrawableCount(void*);
int csmGetParameterCount(void*);
const char** csmGetParameterIds(void*);
float* csmGetParameterValues(void*);
const int* csmGetDrawableVertexCounts(void*);
const int* csmGetDrawableIndexCounts(void*);
const int* csmGetRenderOrders(void*);
const float** csmGetDrawableVertexPositions(void*);
const float** csmGetDrawableVertexUvs(void*);
const unsigned short** csmGetDrawableIndices(void*);
const float* csmGetDrawableOpacities(void*);
}
static double nowms(){return chrono::duration<double,milli>(chrono::steady_clock::now().time_since_epoch()).count();}
int main(int argc,char**argv){@autoreleasepool{
 auto dev=MTLCreateSystemDefaultDevice();if(!dev)return 1;
 fprintf(stderr,"%s\n",dev.name.UTF8String);
 auto queue=[dev newCommandQueue];NSError *err=nil;
 auto lib=[dev newLibraryWithSource:@R"(
 #include <metal_stdlib>
 using namespace metal;
 struct V{float4 p[[position]];float2 uv;};
 vertex V vert(uint i[[vertex_id]],device const float2*x[[buffer(0)]],device const float2*t[[buffer(1)]]){
 return V{float4(x[i],0,1),float2(t[i].x,1-t[i].y)};}
 fragment float4 frag(V v[[stage_in]],texture2d<float> img[[texture(0)]],constant float& alpha[[buffer(0)]]){
 constexpr sampler s(filter::linear);float4 c=img.sample(s,v.uv);return float4(c.rgb,c.a*alpha);}
 )" options:nil error:&err];
 if(!lib){NSLog(@"%@",err);return 2;}
 auto desc=[MTLRenderPipelineDescriptor new];desc.vertexFunction=[lib newFunctionWithName:@"vert"];desc.fragmentFunction=[lib newFunctionWithName:@"frag"];
 auto a=desc.colorAttachments[0];a.pixelFormat=MTLPixelFormatRGBA8Unorm;a.blendingEnabled=YES;
 a.sourceRGBBlendFactor=MTLBlendFactorSourceAlpha;a.destinationRGBBlendFactor=MTLBlendFactorOneMinusSourceAlpha;
 auto pipeline=[dev newRenderPipelineStateWithDescriptor:desc error:&err];if(!pipeline)return 3;
 auto target=[MTLTextureDescriptor texture2DDescriptorWithPixelFormat:a.pixelFormat width:1024 height:1024 mipmapped:NO];target.usage=MTLTextureUsageRenderTarget;
 auto output=[dev newTextureWithDescriptor:target];auto pass=[MTLRenderPassDescriptor renderPassDescriptor];pass.colorAttachments[0].texture=output;
 pass.colorAttachments[0].loadAction=MTLLoadActionClear;pass.colorAttachments[0].clearColor=MTLClearColorMake(.96,.96,.99,1);pass.colorAttachments[0].storeAction=MTLStoreActionStore;
 puts("run,version,mode,deg,draws,triangles,core_ms,encode_ms,gpu_ms,wall_ms");
 bool capture=argc>1;
 for(int run=0;run<(capture?2:4);run++)@autoreleasepool{
 int v=run==0||run==3?25:26;
 NSString* dir=v==25?@"../koyomi-base-hair-skeleton-v25":@".";
 auto loader=[[MTKTextureLoader alloc]initWithDevice:dev];
 auto tex=[loader newTextureWithContentsOfURL:[NSURL fileURLWithPath:[dir stringByAppendingPathComponent:@"texture_0.png"]] options:@{MTKTextureLoaderOptionSRGB:@NO} error:&err];if(!tex)return 4;
 NSData* raw=[NSData dataWithContentsOfFile:[dir stringByAppendingPathComponent:[NSString stringWithFormat:@"Hair%d.moc3",v]]];
 void *data,*mem;if(!raw||posix_memalign(&data,64,raw.length))return 5;memcpy(data,raw.bytes,raw.length);
 auto moc=csmReviveMocInPlace(data,raw.length);if(!moc)return 6;
 unsigned size=csmGetSizeofModel(moc);if(posix_memalign(&mem,64,size))return 7;
 auto model=csmInitializeModelInPlace(moc,mem,size);if(!model)return 8;
 auto vals=csmGetParameterValues(model);int turn=-1,mode=-1;
 for(int i=0;i<csmGetParameterCount(model);i++){string name(csmGetParameterIds(model)[i]);if(name=="ParamHairTurn")turn=i;if(name=="ParamHairMode")mode=i;}
 if(turn<0||mode<0)return 9;
 int n=csmGetDrawableCount(model);vector<int> order(n);iota(order.begin(),order.end(),0);
 auto vc=csmGetDrawableVertexCounts(model),ic=csmGetDrawableIndexCounts(model);
 auto pos=csmGetDrawableVertexPositions(model),uv=csmGetDrawableVertexUvs(model);
 auto ix=csmGetDrawableIndices(model);auto alpha=csmGetDrawableOpacities(model);auto ranks=csmGetRenderOrders(model);
 NSMutableArray* ib=[NSMutableArray array],*tb=[NSMutableArray array];
 for(int j=0;j<n;j++){
 [ib addObject:[dev newBufferWithBytes:ix[j] length:ic[j]*2 options:MTLResourceStorageModeShared]];
 [tb addObject:[dev newBufferWithBytes:uv[j] length:vc[j]*8 options:MTLResourceStorageModeShared]];}
 vector<unsigned char> pixels(1024*1024*4);
 vector<unsigned char> rgb(256*256*3);
 FILE *samples=capture?fopen(v==25?"scratch/v25.rgb":"scratch/v26.rgb","wb"):nullptr;
 for(int frame=(capture?0:-90);frame<(capture?4320:2160);frame++)@autoreleasepool{
 int f=max(frame,0);int count=capture?1440:720;vals[turn]=(f%count)*(360.f/count);vals[mode]=f/count;
 double t0=nowms();csmUpdateModel(model);double t1=nowms();
 sort(order.begin(),order.end(),[&](int x,int y){return ranks[x]<ranks[y];});
 auto cb=[queue commandBuffer];auto e=[cb renderCommandEncoderWithDescriptor:pass];[e setRenderPipelineState:pipeline];[e setFragmentTexture:tex atIndex:0];
 int draws=0,tris=0;
 for(int j:order)if(alpha[j]>0){
 [e setVertexBytes:pos[j] length:vc[j]*8 atIndex:0];[e setVertexBuffer:tb[j] offset:0 atIndex:1];[e setFragmentBytes:alpha+j length:4 atIndex:0];
 [e drawIndexedPrimitives:MTLPrimitiveTypeTriangle indexCount:ic[j] indexType:MTLIndexTypeUInt16 indexBuffer:ib[j] indexBufferOffset:0];
 draws++;tris+=ic[j]/3;}
 [e endEncoding];[cb commit];double t2=nowms();[cb waitUntilCompleted];double t3=nowms();
 if(cb.status!=MTLCommandBufferStatusCompleted)return 10;
 if(capture){
    [output getBytes:pixels.data() bytesPerRow:4096 fromRegion:MTLRegionMake2D(0,0,1024,1024) mipmapLevel:0];
    int i=f%1440;
    if(f<1440 && (i==397 || i==447 || i==659 || i==975 || i==1179)){
        char file[96];snprintf(file,sizeof(file),"scratch/gpu%d_%d.raw",v,i);auto rawFile=fopen(file,"wb");
        fwrite(pixels.data(),1,pixels.size(),rawFile);fclose(rawFile);
    }
    for(int y=0;y<256;y++)for(int x=0;x<256;x++){
        int off=((74+(5*y+2)/2)*1024+192+(5*x+2)/2)*4;
        memcpy(rgb.data()+(y*256+x)*3,&pixels[off],3);
    }
    fwrite(rgb.data(),1,rgb.size(),samples);
 }
 else if(frame>=0)printf("%d,%d,%d,%.1f,%d,%d,%.6f,%.6f,%.6f,%.6f\n",run,v,f/720,vals[turn],draws,tris,t1-t0,t2-t1,(cb.GPUEndTime-cb.GPUStartTime)*1000,t3-t0);
 }
 if(samples)fclose(samples);
 free(data);free(mem);
 }
 return 0;
}}
