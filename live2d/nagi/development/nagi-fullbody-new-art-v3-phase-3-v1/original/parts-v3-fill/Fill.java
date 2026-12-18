import java.awt.*;
import java.awt.geom.*;
import java.awt.image.*;
import javax.imageio.ImageIO;
import java.io.*;
import java.util.*;

// Model-space underlays. Each record is a separate editable layer.
// First number = insert after this original layer. Anatomical left/right use screen coordinates.
public class Fill {
  static Graphics2D g;
  static BufferedImage img;
  static String name;
  static PrintWriter log;
  static void layer(int after,String id,String owner,String covers){
    img=new BufferedImage(640,1024,BufferedImage.TYPE_INT_ARGB);
    g=img.createGraphics();
    g.setRenderingHint(RenderingHints.KEY_ANTIALIASING,RenderingHints.VALUE_ANTIALIAS_ON);
    name=id;
    log.println(after+","+id+","+owner+","+covers);
  }
  static void done()throws Exception{
    g.dispose();
    ImageIO.write(img,"png",new File("stage/"+name+".png"));
  }
  static void p(String fill,String ink,double w,String path){
    var t=new StringTokenizer(path);
    var q=new Path2D.Double();
    while(t.hasMoreTokens())switch(t.nextToken()){
      case "M"->q.moveTo(f(t),f(t));
      case "L"->q.lineTo(f(t),f(t));
      case "Q"->q.quadTo(f(t),f(t),f(t),f(t));
      case "C"->q.curveTo(f(t),f(t),f(t),f(t),f(t),f(t));
      case "Z"->q.closePath();
      default->throw new IllegalArgumentException(path);
    }
    if(fill!=null){g.setColor(Color.decode("#"+fill));g.fill(q);}
    if(ink!=null){g.setColor(Color.decode("#"+ink));g.setStroke(new BasicStroke((float)w,1,1));g.draw(q);}
  }
  static void paint(String c,String s){p(c,null,0,s);}
  static void pen(String c,double w,String s){p(null,c,w,s);}
  static double f(StringTokenizer t){return Double.parseDouble(t.nextToken());}
  static void mirror(boolean right,int center2){if(right){g.translate(center2,0);g.scale(-1,1);}}
  public static void main(String[] args)throws Exception{
    new File("stage").mkdirs();
    log=new PrintWriter("stage/manifest.csv");
    layer(0,"BackCurtain","Hair_Back_Center","8-79");
    g.setRenderingHint(RenderingHints.KEY_INTERPOLATION,RenderingHints.VALUE_INTERPOLATION_BICUBIC);
    g.drawImage(ImageIO.read(new File("back.png")),119,60,402,404,null);
    done();
    layer(0,"Roots","Hair_Crown","61-77");
    p("393750","222139",.8,"M 259 138 Q 261 61 319 57 Q 379 59 382 140 Q 355 99 324 97 Q 297 97 259 138 Z");
    pen("595678",1.1,"M 317 64 Q 284 65 268 113 M 329 64 Q 363 75 372 114");
    done();
    layer(15,"UnderJaw","Neck","38-39 47 61-77");
    p("f6cdbb","5b3c3b",.8,"M 303 175 L 341 175 L 340 214 Q 335 225 323 236 Q 312 226 306 215 Z");
    paint("d9a28f","M 304 176 L 340 176 L 340 204 L 324 215 L 305 204 Z");
    done();
    layer(16,"PleatLining","Waist","17-26");
    p("2c2b40","201f31",1,"M 273 391 L 368 391 Q 408 470 416 560 Q 321 589 224 558 Q 233 474 273 391 Z");
    for(int i=-3;i<=3;i++){int a=320+i*13,b=320+i*25;
      paint("232236","M "+a+" 398 L "+b+" 574 L "+(b+5)+" 571 Z");}
    done();
    layer(26,"BlouseBase","Shirt","27-29 32-34 37-44 61-66");
    p("dcd2e5","524b63",.85,"M 236 246 Q 252 237 291 227 L 304 209 L 323 239 L 341 209 L 356 227 Q 391 237 405 246 L 385 326 L 371 388 L 272 388 L 257 328 Z");
    paint("c7bcd5","M 256 263 Q 257 309 276 344 L 269 362 L 248 302 Z M 390 269 Q 383 319 366 343 L 376 357 L 393 296 Z");
    pen("998da9",.8,"M 317 239 L 317 384 M 330 239 L 330 384 M 268 302 Q 268 324 278 341 M 378 296 Q 378 325 365 344");
    pen("f6eff9",1,"M 318 241 L 318 382");
    for(int v:new int[]{247,270,304,340})p("e9deed","8e829c",.7,"M 321 "+v+ " Q 323 "+(v-4)+" 325 "+v+" Q 323 "+(v+4)+" 321 "+v+" Z");
    done();
    layer(39,"KnotBacking","Ribbon_Knot","40-44");
    p("163f56","102c44",.75,"M 307 242 Q 322 246 338 242 L 335 259 L 311 260 Z");
    pen("347d92",1.2,"M 310 247 Q 323 250 335 246");done();
    layer(46,"Skin","Face","47-79");
    p("f8d0bd","422f36",.9,"M 278 138 C 277 108 288 84 322 82 Q 367 83 367 139 Q 366 172 348 185 L 323 202 Q 303 192 291 179 Q 279 164 278 138 Z");
    paint("e8b49f","M 278 130 Q 278 81 323 81 Q 363 80 367 130 Q 353 108 340 104 Q 310 92 278 130");
    paint("ecbaa5","M 280 132 Q 282 159 295 177 Q 279 168 280 132 M 365 131 Q 364 161 352 177 Q 366 166 365 131");
    done();
    layer(52,"OpenCavity","Lip_Top","switch");
    p("7c3745","613343",.85,"M 315 180 Q 322 179 330 180 Q 329 188 323 188 Q 317 188 315 180 Z");done();
    layer(52,"Tongue","Lip_Bottom","switch");
    paint("e58587","M 318 185 Q 322 182 328 185 Q 323 190 318 185");done();
    layer(52,"Teeth","Lip_Top","switch");
    paint("fff7f2","M 316 180 Q 322 179 329 180 L 328 181.5 Q 323 182 317 181.5 Z");done();
    for(boolean right:new boolean[]{false,true}){
      String s=right?"_R":"_L";
      int arm=right?33:28;
      layer(0,"BackSide"+s,"Hair_Back_Main"+s,"8-44 61-71");mirror(right,640);
      p("38364e","26233b",.8,"M 263 140 Q 256 254 219 337 Q 200 404 218 437 Q 230 364 250 343 Q 277 298 280 184 Z");
      paint("514e6e","M 265 192 Q 264 273 229 343 Q 258 273 265 192");
      pen("242238",.9,"M 262 226 Q 250 295 223 369 M 254 294 L 233 359");done();
      layer(7,"UpperLeg"+s,"Thigh"+s,"17-26");mirror(right,640);
      p("dca08a","614447",.95,"M 245 513 Q 241 532 249 581 Q 291 585 313 592 L 315 518 Z");
      paint("edbaa4","M 248 567 L 311 577 L 313 590 L 250 581 Z");done();
      layer(7,"Knee"+s,"Thigh"+s,right?"12-13":"8-9");mirror(right,640);
      paint("f5cbb8","M 265 668 L 308 671 L 302 709 L 263 709 Z");
      paint("dea48f","M 273 672 Q 289 689 304 671 Q 292 706 273 672");done();
      layer(7,"Ankle"+s,"Sock"+s,right?"15":"11");mirror(right,640);
      paint("302e43","M 272 917 L 299 917 L 300 944 L 270 945 Z");done();
      layer(27,"SleeveCap"+s,"Sleeve"+s,"32 37-39 61-66");mirror(right,640);
      p("ddd4e6","69617c",.7,"M 235 247 Q 242 240 284 230 L 292 246 Q 271 263 255 289 Z");
      pen("f4eff9",1,"M 238 248 Q 262 238 285 233");
      pen("a49ab6",1,"M 271 247 Q 264 265 256 278");done();
      layer(27,"Elbow"+s,"Sleeve"+s,""+(arm+1));mirror(right,640);
      p("d6cde0","6c617c",.75,"M 215 377 L 252 389 L 247 414 Q 228 428 211 404 Z");
      paint("b6abc8","M 217 388 Q 227 381 238 408 Q 225 389 217 393");done();
      layer(27,"Wrist"+s,"Hand"+s,""+(arm+3));mirror(right,640);
      p("f4c5ad","644747",.75,"M 199 504 L 218 507 L 211 539 L 191 535 Z");
      paint("d8a28c","M 194 514 L 216 519 L 215 524 L 194 520 Z");done();
      layer(27,"SleeveHem"+s,"Forearm"+s,""+(arm+3));mirror(right,640);
      p("c4b9d3","645b73",.7,"M 196 490 L 222 499 L 218 511 L 195 505 Z");done();
      layer(37,"Lapel"+s,"Collar"+s,"40-44 61-66");mirror(right,646);
      p("e7dded","786d88",.9,"M 289 228 L 304 206 L 321 231 L 295 257 Z");
      paint("cec4da","M 296 253 L 320 232 L 314 245 Z");done();
      layer(39,"RibbonReverse"+s,"Ribbon_Tail"+s,"42-44 61-66");mirror(right,646);
      p("1c566f","152f46",.85,"M 319 247 Q 307 251 293 275 L 312 285 L 323 253 Z");
      pen("377c92",.85,"M 318 254 L 307 270");done();
      layer(41,"LoopFold"+s,"Ribbon_Loop"+s,"44 61-66");mirror(right,646);
      p("286a83","132d43",.75,"M 322 248 Q 304 234 288 249 L 297 268 Q 315 263 322 254 Z");
      paint("16485f","M 296 254 Q 311 249 321 251 L 306 255 Z");done();
      layer(44,"EarRim"+s,"Ear"+s,"47 61-71");mirror(right,644);
      p("efbda7","593e42",.85,"M 268 145 Q 277 135 284 148 L 284 169 Q 270 169 268 145");
      pen("b47569",1.1,"M 272 149 Q 278 143 278 159 L 275 155");done();
      layer(47,"Sclera"+s,"White"+s,"50-51 55-60 68-77");mirror(right,644);
      p("fffafa","bc9698",.65,"M 284 146 Q 298 136 311 147 Q 301 164 284 146 Z");
      paint("c6bdcf","M 285 146 Q 299 136 311 147 Q 296 144 287 149 Z");done();
      layer(49,"IrisRim"+s,"Iris"+s,"55-60 68-77");mirror(right,644);
      p("665f97","262038",1,"M 293 147 Q 293 138 300 138 Q 307 138 306 148 Q 306 156 300 156 Q 293 156 293 147");
      paint("353052","M 293 146 Q 294 136 302 139 Q 306 139 306 146 Z");done();
      layer(77,"BrowEnd"+s,"Brow"+s,"switch");mirror(right,644);
      pen("47313a",1.1,"M 284 134 Q 299 128 313 134");done();
      layer(77,"ClosedLid"+s,"Lash_Upper"+s,"switch");mirror(right,644);
      p("282030",null,0,"M 283 148 Q 298 155 310 148 Q 303 156 288 152 L 283 151 L 287 151 Z");
      pen("604047",.65,"M 288 147 Q 298 150 307 147");done();
      layer(60,"LockJoin"+s,"Hair_Fall"+s,right?"65-66 70":"62-63 68");mirror(right,645);
      p("403e58","2b283e",.7,"M 274 162 Q 281 187 285 186 Q 293 243 280 281 Q 274 312 284 343 Q 264 317 271 275 Q 282 205 274 162");
      pen("5d597a",1,"M 277 270 Q 268 312 278 333");done();
    }
    layer(47,"ForeheadBlend","Face","switch");
    paint("f8d0bd","M 286 141 Q 297 132 306 114 L 317 93 L 338 101 L 352 123 L 347 130 L 339 110 L 333 139 L 325 149 L 314 153 L 311 141 L 307 138 L 289 142 Z");
    paint("f8d0bd","M 285 137 Q 302 99 322 98 Q 347 97 359 136 L 349 137 L 334 138 L 329 152 L 313 154 L 308 136 Z");
    paint("e8b49f","M 293 116 Q 321 91 355 117 Q 346 98 324 89 Q 301 94 293 116");
    paint("e8b49f","M 303 102 Q 320 88 340 101 L 339 108 Q 320 100 303 108 Z");
    pen("f8d0bd",3.2,"M 311 142 Q 316 121 316 98 M 338 107 Q 341 131 329 146 M 315 153 Q 326 149 329 139");
    done();
    layer(37,"PlacketBlend","Shirt","switch");
    paint("dcd2e5","M 287 248 L 305 239 L 324 247 L 341 239 L 359 248 L 358 288 L 288 288 Z");
    pen("998da9",.9,"M 317 243 L 317 278 M 330 243 L 330 278");
    p("e9deed","8e829c",.7,"M 321 246 Q 323 242 325 246 Q 323 250 321 246 Z");
    done();
    for(boolean right:new boolean[]{false,true}){
      String s=right?"_R":"_L";
      layer(37,"ChestBlend"+s,"Shirt","switch");mirror(right,645);
      paint("dcd2e5","M 267 261 Q 254 320 294 358 L 299 335 Q 276 319 292 250 L 289 238 L 275 240 Z");
      pen("c4b9d1",1.15,"M 268 295 Q 266 324 278 341 M 271 305 Q 272 323 279 330");
      done();
      layer(26,"SideSeam"+s,"Shirt",right?"33-34 37":"28-29 32");mirror(right,642);
      p("d4c9df","7f718d",.8,"M 246 258 L 256 247 L 267 321 L 263 367 Q 247 311 246 258");
      paint("b1a5c1","M 249 284 L 260 332 L 257 311 Z");done();
      layer(7,"Shin"+s,"Calf"+s,right?"14":"10");mirror(right,639);
      paint("f4cbb8","M 256 738 L 303 738 L 301 770 Q 281 778 257 767 Z");done();
    }
    log.close();
  }
}
