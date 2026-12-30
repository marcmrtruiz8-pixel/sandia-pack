import re
from fx import FX,build
o=['''#include <cmath>
#include <vector>
#include <cstdio>
#include <cstdlib>
#include <algorithm>
using namespace std; static double samplerate=48000;
static double clamp(double x,double a,double b){return x<a?a:x>b?b:x;} static double wrap(double x,double a,double b){double r=b-a;x=(x-a)/r;return a+(x-floor(x))*r;}
static double mix(double a,double b,double t){return a+(b-a)*t;} static double fixdenorm(double x){return fabs(x)<1e-300?0:x;} static double sign(double x){return x>0?1:x<0?-1:0;}
static unsigned sd=1; static double noise(){sd=sd*1664525u+1013904223u;return sd/2147483648.0-1;}
#define min(a,b) fmin(a,b)
#define max(a,b) fmax(a,b)
#define abs(a) fabs(a)
struct Dl{vector<double>b;long w=0;long n;Dl(long s):b(s+2,0.0),n(s+2){} double at(long i){if(i>n-1){fprintf(stderr,"OVER %ld/%ld\\n",i,n);exit(3);}return b[((w-i)%n+n)%n];} double read(double d){long i=(long)floor(d);double f=d-i;return at(i)*(1-f)+at(i+1)*f;} void write(double x){w=(w+1)%n;b[(w-1+n)%n]=x;}};
struct Fx{virtual void t(double in1,double in2,double in3,double in4,double&out1,double&out2)=0;virtual ~Fx(){}};
''']
for i,f in enumerate(FX):
    b=build(f); vs=[]
    for l in b['c']:
        m=re.match(r'(\w+) = ',l)
        if m and not m[1].startswith('out') and m[1] not in vs: vs.append(m[1])
    o.append(f"struct F{i}:Fx{{"+"".join(f"double {n}={v};" for n,v in b['h'])+"".join(f"Dl {n}{{{s}}};" for n,s in b['d'])+"void t(double in1,double in2,double in3,double in4,double&out1,double&out2){double "+",".join(vs)+";\n"+"\n".join(b['c']+b['e'])+"}};")
o.append("Fx*mk(int i){switch(i){"+"".join(f"case {i}:return new F{i};" for i in range(len(FX)))+"}return 0;}")
o.append('''int main(int c,char**a){ // idx sr mode infile outfile
 int i=atoi(a[1]);samplerate=atof(a[2]);int mode=atoi(a[3]);double kc=atof(a[4]),bpm=atof(a[5]);FILE*f=fopen(a[6],"rb"),*g=fopen(a[7],"wb");fseek(f,0,2);long n=ftell(f)/8;rewind(f);vector<float>b(n*2),y(n*2);if(fread(b.data(),4,n*2,f)==0)return 1;Fx*x=mk(i);double p=0;
 for(long s=0;s<n;s++){double q=(double)s/n,k=kc; if(mode==1)k=q<.1?0:q<.5?(q-.1)/.4:q<.7?1:q<.8?1-(q-.7)/.1:0; if(mode==2)k=(int)(q*37)%2; if(mode==3)k=q<.12?0:q<.88?kc*(q-.12)/.76:kc;
  double l,r;p=(mode==4)?0:fmod(s*bpm/240/samplerate,1.0);x->t(b[2*s],b[2*s+1],k,p,l,r);y[2*s]=l;y[2*s+1]=r;}
 fwrite(y.data(),4,n*2,g);fclose(g);}''')
open('t.cpp','w').write("\n".join(o))
