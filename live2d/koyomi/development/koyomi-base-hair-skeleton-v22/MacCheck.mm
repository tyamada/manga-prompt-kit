#import <AppKit/AppKit.h>
#import <QuartzCore/QuartzCore.h>
#include "all-hair.cpp"
#include <fstream>
using namespace std;
static void pump(double s){
 NSDate *end=[NSDate dateWithTimeIntervalSinceNow:s];
 while([end timeIntervalSinceNow]>0){
  NSEvent *e=[NSApp nextEventMatchingMask:NSEventMaskAny untilDate:end inMode:NSDefaultRunLoopMode dequeue:YES];
  if(e)[NSApp sendEvent:e];[NSApp updateWindows];
 }
}
static NSImage* imageOf(const vector<unsigned char>& src,int x,int y,int w,int h){
 NSBitmapImageRep *rep=[[NSBitmapImageRep alloc] initWithBitmapDataPlanes:nil pixelsWide:w pixelsHigh:h bitsPerSample:8 samplesPerPixel:3 hasAlpha:NO isPlanar:NO colorSpaceName:NSCalibratedRGBColorSpace bytesPerRow:w*3 bitsPerPixel:24];
 for(int j=0;j<h;j++)memcpy(rep.bitmapData+3*j*w,src.data()+3*((j+y)*1792+x),w*3);
 NSImage *img=[[NSImage alloc] initWithSize:NSMakeSize(w,h)];[img addRepresentation:rep];return img;
}
@interface Panel:NSView
@property(strong) NSImage *whole,*before,*after;
@property(copy) NSString *label;
@end
@implementation Panel
-(BOOL)isFlipped{return YES;}
-(void)drawRect:(NSRect)dirty{
 [[NSColor whiteColor]setFill];NSRectFill(self.bounds);
 auto text=^(NSString *str,int x,int y,int sz){
  [str drawAtPoint:NSMakePoint(x,y) withAttributes:@{NSFontAttributeName:[NSFont boldSystemFontOfSize:sz],NSForegroundColorAttributeName:[NSColor colorWithSRGBRed:.16 green:.18 blue:.3 alpha:1]}];
 };
 text(@"小坂こよみ　ヘアー骨格 v22",20,14,20);text(self.label,496,17,16);
 NSGraphicsContext.currentContext.imageInterpolation=NSImageInterpolationNone;
 auto paint=^(NSImage* im,NSRect rect){[im drawInRect:rect fromRect:NSZeroRect operation:NSCompositingOperationCopy fraction:1 respectFlipped:YES hints:nil];};
 paint(self.whole,NSMakeRect(0,54,448,373));
 text(@"v21",456,66,16);text(@"v22",728,66,16);
 paint(self.before,NSMakeRect(456,98,256,256));paint(self.after,NSMakeRect(728,98,256,256));
 text(@"同じ位置を拡大　／　左が補正前、右が補正後",456,377,14);
}
@end
int main(int argc,char **argv){@autoreleasepool{
 if(argc!=2)return 2;
 ifstream in(argv[1],ios::binary);unsigned char colors[72];in.read((char*)colors,72);if(!in)return 3;
 [NSApplication sharedApplication];[NSApp setActivationPolicy:NSApplicationActivationPolicyAccessory];[NSApp finishLaunching];
 NSWindow *win=[[NSWindow alloc] initWithContentRect:NSMakeRect(0,0,1004,442) styleMask:NSWindowStyleMaskTitled backing:NSBackingStoreBuffered defer:NO];
 win.title=@"小坂こよみ　描画確認";win.releasedWhenClosed=NO;
 Panel *v=[[Panel alloc]initWithFrame:win.contentView.bounds];win.contentView=v;
 [win center];[NSApp activateIgnoringOtherApps:YES];[win makeKeyAndOrderFront:nil];[win orderFrontRegardless];pump(.3);
 puts("stage,yaw,scale,dark_before,dark_after,max_abs_after,peak_dark_before,x,y,visible");
 for(int k=0;k<27;k++)@autoreleasepool{
  int info[4];in.read((char*)info,sizeof(info));int mode=info[0],i=info[1],n=info[2];
  if(!in||n<1||n>100000)return 4;
  vector<int> tags(n);vector<HairPoint> pts(n*3);in.read((char*)tags.data(),4*n);in.read((char*)pts.data(),3*n*sizeof(HairPoint));if(!in)return 5;
  vector<unsigned char> a(1792*1492*3,255),b(a),r(a);
  draw(pts.data(),tags.data(),info[3],colors,a.data(),r.data(),1792,1492);
  draw(pts.data(),tags.data(),n,colors,b.data(),r.data(),1792,1492);
  int count=0;in.read((char*)&count,sizeof(int));if(!in||count<1||count>100000)return 6;
  tags.resize(count);pts.resize(3*count);
  in.read((char*)tags.data(),4*count);in.read((char*)pts.data(),3*count*sizeof(HairPoint));if(!in)return 7;
  vector<unsigned char> ref(a.size(),255);
  draw(pts.data(),tags.data(),count,colors,ref.data(),r.data(),1792,1492);
  int peak=0,at=0,before=0,after=0,residual=0;
  for(int p=0;p<(int)a.size();p+=3){
   int pre=0,post=0;
   for(int t=p;t<p+3;t++){
    pre=max(pre,int(ref[t])-a[t]);post=max(post,int(ref[t])-b[t]);
    residual=max(residual,abs(int(ref[t])-b[t]));
   }
   before+=pre>12;after+=post>12;
   if(pre>peak){peak=pre;at=p/3;}
  }
  if(!peak)at=440*1792+896;
  int x=clamp(at%1792-32,0,1728),y=clamp(at/1792-32,0,1428);
  v.whole=imageOf(b,0,0,1792,1492);v.before=imageOf(a,x,y,64,64);v.after=imageOf(b,x,y,64,64);
  v.label=[NSString stringWithFormat:@"%@　%g°　／　%02d of 27",@[@"通常回転",@"肩上げ往復",@"最大肩上げ"][mode],i*.25,k+1];
  [v setNeedsDisplay:YES];[win display];[CATransaction flush];pump(.13);
  bool visible=win.visible&&(win.occlusionState&NSWindowOcclusionStateVisible);
  printf("%d,%g,%.1f,%d,%d,%d,%d,%d,%d,%d\n",mode,i*.25,win.backingScaleFactor,before,after,residual,peak,x,y,visible);fflush(stdout);
  if(i==260){
   pump(.18);
   NSBitmapImageRep *rep=[v bitmapImageRepForCachingDisplayInRect:v.bounds];
   [v cacheDisplayInRect:v.bounds toBitmapImageRep:rep];
   [[rep representationUsingType:NSBitmapImageFileTypePNG properties:@{}] writeToFile:[NSString stringWithFormat:@"native-%d.png",mode] atomically:YES];
   if(CGPreflightScreenCaptureAccess()){
    NSTask *shot=[NSTask new];shot.executableURL=[NSURL fileURLWithPath:@"/usr/sbin/screencapture"];
    shot.arguments=@[@"-x",@"-o",@"-l",@(win.windowNumber).stringValue,[NSString stringWithFormat:@"window-%d.png",mode]];
    if([shot launchAndReturnError:nil])[shot waitUntilExit];
   }
  }
 }
 [win close];pump(.15);return 0;
}}
