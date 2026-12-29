package fresh;
import java.io.*;
import java.util.*;
import java.awt.image.*;
import java.nio.file.*;
import javax.imageio.*;
import static java.lang.Math.*;
public class Audit {
 static int W=780,H=933;
 static boolean hair(int c){int r=c>>16&255;return (c>>>24)>120&&r<132&&(c&255)>r+9&&(c>>8&255)<135;}
 static boolean skin(int c){return (c>>>24)>120&&(c>>16&255)>146&&(c>>16&255)>(c&255)+8;}
 static int flags(boolean[] h,int j){
 if(j<9*(W+1)||j>=h.length-9*(W+1)||h[j])return 0;int mask=0;
 for(int d=-1;d<=1;d++){
 int k=1+d*W;boolean a=false,b=false;
 for(int t=1;t<=9;t++){a|=h[j+t*k];b|=h[j-t*k];}
 if(a&&b)mask|=1<<(d+1);}
 return mask;}
}
