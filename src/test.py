import numpy as np,subprocess,sys
from concurrent.futures import ThreadPoolExecutor
from fx import FX
def loop(sr,bpm=128,bars=8,tail=2.0):
    n=int(sr*240/bpm*bars);N=n+int(sr*tail);L=np.zeros(N);R=np.zeros(N);rng=np.random.default_rng(1);b=60/bpm
    def add(a,t,gl=1,gr=1):
        i=int(t*sr);e=min(N,i+len(a));L[i:e]+=a[:e-i]*gl;R[i:e]+=a[:e-i]*gr
    t=np.arange(int(sr*.35))/sr;kick=np.sin(2*np.pi*(48*t+ (150/35)*(1-np.exp(-35*t))))*np.exp(-t*9)*.62
    t2=np.arange(int(sr*.09))/sr;hat=np.diff(rng.standard_normal(len(t2)+1))*np.exp(-t2*60)*.07
    t3=np.arange(int(sr*.16))/sr;clap=rng.standard_normal(len(t3))*np.exp(-t3*28)*.09
    for q in range(bars*4):
        add(kick,q*b);add(hat,(q+.5)*b,1,.7)
        if q%2:add(clap,q*b)
        for s,(f,on) in enumerate([(55,1),(110,1),(55,0),(130.8,1)]):
            if on and s:
                t4=np.arange(int(sr*.11))/sr;x=sum(np.sin(2*np.pi*f*h*t4)/h for h in range(1,9))*np.exp(-t4*22)*.1;add(x,(q+s/4)*b,.8+.2*(q%2),1-.2*(q%2))
        if q%8==0:
            t5=np.arange(int(sr*b*7))/sr;x=sum(np.sin(2*np.pi*f*t5+.3*np.sin(2*np.pi*.2*t5)) for f in(220,261.6,329.6,392))*np.minimum(1,t5*3)*np.exp(-t5*.6)*.035;add(x,q*b,1,.8)
    return np.stack([L,R],1).astype('f4'),n
def run(i,sr,mode,kc,x,bpm=128,tag=''):
    import os;o=f'/tmp/o{i}_{sr}_{mode}_{kc}{tag}';x.tofile(o+'.in');r=subprocess.run(['./t',str(i),str(sr),str(mode),str(kc),str(bpm),o+'.in',o+'.out'],capture_output=True,text=True)
    if r.returncode: print(FX[i]['name'],'FAILED',r.stderr[:80]);return None
    y=np.fromfile(o+'.out','f4').reshape(-1,2);os.remove(o+'.in');os.remove(o+'.out');return y
def db(a): return 20*np.log10(np.sqrt(np.mean(np.square(a)))+1e-9)
if __name__=='__main__':
    X={sr:loop(sr) for sr in(48000,96000)}; x,n=X[48000]; hot=x*2.2; imp=np.zeros((48000*40,2),'f4'); imp[:48000]=x[:48000]
    slw,_=loop(96000,70,3)
    def one(i):
        r=[f"{FX[i]['name']:12}"]; bad=[]
        z=run(i,48000,0,0,x,tag='z'); nul=np.abs(z-x).max(); 
        if nul>0: bad.append(f'NULL {nul}')
        for kc in(.1,.3,.6,1):
            y=run(i,48000,0,kc,x); 
            if y is None: return FX[i]['name']+' X'
            r.append(f"{db(y[:n])-db(x[:n]):+5.1f}dB pk{np.abs(y).max():.2f}"); 
            if not np.isfinite(y).all(): bad.append('NaN')
            if kc==1: r.append(f"dif{db(y-x)-db(x):+.0f} dc{abs(y.mean()):.3f} tail{db(y[-4800:]):.0f}")
        for nm,yy in(('ramp',run(i,48000,1,0,x)),('jump',run(i,48000,2,0,x)),('hot',run(i,48000,0,1,hot)),('stop',run(i,48000,4,.8,x)),('96k',run(i,96000,0,.9,X[96000][0])),('slow',run(i,96000,0,1,slw,70))):
            if yy is None or not np.isfinite(yy).all(): bad.append(nm+' NaN')
            elif np.abs(yy).max()>2.21: bad.append(f'{nm} pk{np.abs(yy).max():.1f}')
        y=run(i,48000,0,1,imp); t=db(y[-48000:]); 
        if t>-60: bad.append(f'tail40s {t:.0f}')
        return ' | '.join(r)+'  '+' ; '.join(bad)
    with ThreadPoolExecutor(4) as p:
        for l in p.map(one,range(len(FX))): print(l,flush=True)
