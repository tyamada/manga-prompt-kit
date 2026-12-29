#include <algorithm>
#include <cmath>
struct V3 {
    double x,y,z;
    V3 operator+(V3 b)const{return {x+b.x,y+b.y,z+b.z};}
    V3 operator-(V3 b)const{return {x-b.x,y-b.y,z-b.z};}
    V3 operator*(double s)const{return {x*s,y*s,z*s};}
    double dot(V3 b)const{return x*b.x+y*b.y+z*b.z;}
};
extern "C" void settle(V3 *v, V3 *z, V3 *d, int n, int count, double limit){
    auto project=[&](int i,V3 u){
        if(i%180==0)return z[i]*z[i].dot(u);
        return V3{u.x,0,u.z};
    };
    for(int pass=0;pass<1300;pass++){
        for(int k=0;k<n;k++){
            int i=pass%100<50?k:n-1-k,j=(i+2)%n;
            V3 s=d[j]-d[i],worst{};
            double top=limit*limit;
            for(int b=0;b<count;b++){
                V3 a=v[i*count+b]+s;
                double r=a.dot(a);
                if(r>top){worst=a;top=r;}
            }
            V3 a=project(i,worst),b=project(j,worst);
            double den=worst.dot(a+b);
            if(den>1e-7){
                double r=(pass<1100?1.84:1.05)*(1-limit/sqrt(top))*top/den;
                d[i]=d[i]+a*r;
                d[j]=d[j]-b*r;
            }
        }
        if(pass%6==0 || pass>=1270)for(int i=0;i<n;i++)
            d[i]=project(i,d[i]*.69+(d[(i+n-1)%n]+d[(i+1)%n])*.155);
    }
}
