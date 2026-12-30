"""50 effects written once, compiled to GenExpr (Max) and C++ (tests)."""
import math
PI2="6.283185307179586"
class G:
    def __init__(s): s.h=[];s.d=[];s.c=[];s.e=[];s.n=0
    def _n(s,p): s.n+=1; return f"{p}{s.n}"
    def v(s,x): n=s._n("v"); s.c.append(f"{n} = {x};"); return n
    def H(s,i="0"): n=s._n("h"); s.h.append((n,i)); return n
    def D(s,size=192000): n=s._n("dl"); s.d.append((n,size)); return n
    def end(s,x): s.e.append(x+";")
    # --- building blocks
    def lp1(s,x,c): h=s.H(); y=s.v(f"{h} + ({c})*(({x}) - {h})"); s.end(f"{h} = fixdenorm({y})"); return y
    def fc(s,f): return s.v(f"1.0 - exp(-{PI2}*({f})/samplerate)")
    def lpf(s,x,f): return s.lp1(x,s.fc(f))
    def hpf(s,x,f): y=s.lpf(x,f); return s.v(f"({x}) - {y}")
    def svfc(s,f,q):
        g=s.v(f"tan(3.141592653589793*clamp({f},16.0,samplerate*0.45)/samplerate)"); r=s.v(f"1.0/({q})")
        a=s.v(f"1.0/(1.0 + {g}*({g} + {r}))"); return g,r,a
    def svf(s,x,co):
        g,r,a=co; i1=s.H(); i2=s.H(); x=s.v(x)
        b=s.v(f"{a}*({i1} + {g}*({x} - {i2}))"); l=s.v(f"{i2} + {g}*{b}"); h=s.v(f"{x} - {r}*{b} - {l}")
        s.end(f"{i1} = fixdenorm(2.0*{b} - {i1})"); s.end(f"{i2} = fixdenorm(2.0*{l} - {i2})"); return l,b,h
    def rd(s,d,t): return s.v(f"{d}.read(clamp({t}, 1.0, 191000.0))")
    def wr(s,d,x): s.end(f"{d}.write(fixdenorm({x}))")
    def ap(s,x,t,g=0.6):
        d=s.D(12000); z=s.rd(d,t); w=s.v(f"({x}) + {z}*{g}"); s.wr(d,w); return s.v(f"{z} - {w}*{g}")
    def ph(s,m,off="0.0"): return s.v(f"wrap(pos*({m}) + ({off}), 0.0, 1.0)")
    def lfo(s,m,off="0.0"): return s.v(f"sin({PI2}*{s.ph(m,off)})")
    def osc(s,f,off=0.0): # free-running phase in Hz
        h=s.H(); p=s.v(f"wrap({h} + ({f})/samplerate, 0.0, 1.0)"); s.end(f"{h} = {p}"); return p
    def env(s,x,at,rl):
        h=s.H(); a=s.v(f"abs({x})"); ca=s.v(f"1.0 - exp(-1.0/({at}*0.001*samplerate))"); cr=s.v(f"1.0 - exp(-1.0/({rl}*0.001*samplerate))")
        y=s.v(f"{h} + (({a} > {h}) ? {ca} : {cr})*({a} - {h})"); s.end(f"{h} = fixdenorm({y})"); return y
    def verb(s,l,r,rt,damp,size=1.0,inject="1.0",hold=None):
        l=s.ap(s.ap(l,f"{0.0047*size}*samplerate"),f"{0.0113*size}*samplerate"); r=s.ap(s.ap(r,f"{0.0053*size}*samplerate"),f"{0.0127*size}*samplerate")
        ms=[29.7,37.1,41.1,43.7,53.3,61.7,67.9,79.3]; dc=s.fc(damp); m=s.osc("0.31"); outs=[];ds=[]
        for i,t in enumerate(ms):
            t=t*size/1000; d=s.D(24000 if size<=.8 else 48000); ds.append(d)
            tt=f"{t:.6f}*samplerate"+(f" + sin({PI2}*{m} + {i*0.8:.1f})*0.00025*samplerate" if i%2 else "")
            z=s.rd(d,tt); f=s.lp1(z,dc)
            if hold: f=s.v(f"mix({f},{z},{hold})")
            g=s.v(f"exp(-6.907755*{t:.6f}/({rt}))")
            if hold: g=s.v(f"mix({g},0.99995,{hold})")
            outs.append(s.v(f"{f}*{g}"))
        q=s.v("("+" + ".join(outs)+")*0.25")
        for i,(d,o) in enumerate(zip(ds,outs)): s.wr(d,f"{o} - {q} + {(l,r)[i%2]}*({inject})")
        return s.v(f"({outs[0]} + {outs[2]} - {outs[4]} + {outs[6]})*0.42"),s.v(f"({outs[1]} - {outs[3]} + {outs[5]} + {outs[7]})*0.42")
    def shift(s,x,ratio,win=0.07):
        d=s.D(24000); w=s.v(f"{win}*samplerate"); h=s.H(); p=s.v(f"wrap({h} + (1.0 - ({ratio}))/{w}, 0.0, 1.0)"); s.end(f"{h} = {p}")
        p2=s.v(f"wrap({p} + 0.5, 0.0, 1.0)"); a=s.rd(d,f"1.0 + {p}*{w}"); b=s.rd(d,f"1.0 + {p2}*{w}"); s.wr(d,x)
        g=s.v(f"sin(3.141592653589793*{p})"); return s.v(f"{a}*{g}*{g} + {b}*(1.0 - {g}*{g})")
    def hilb(s,x):
        def chain(x,cs):
            for c in cs:
                x1,x2,y1,y2=[s.H() for _ in range(4)]; x=s.v(x); y=s.v(f"{c*c:.12f}*({x} + {y2}) - {x2}")
                s.end(f"{x2} = {x1}");s.end(f"{x1} = {x}");s.end(f"{y2} = {y1}");s.end(f"{y1} = fixdenorm({y})"); x=y
            return x
        a=chain(x,[0.6923878,0.9360654322959,0.9882295226860,0.9987488452737]); b=chain(x,[0.4021921162426,0.8561710882420,0.9722909545651,0.9952884791278])
        h=s.H(); s.end(f"{h} = {a}"); return h,b
def st(f): return f("in1",0),f("in2",1)

FX=[]
def fx(group,name,desc,lead=False):
    def w(f): FX.append(dict(group=group,name=name,desc=desc,fn=f)); return f
    return w
H,E,R,C,T="1 Hypnosis","2 Space","3 Rhythm","4 Heat","5 Transitions"

# ============ HYPNOSIS
@fx(H,"Phaser","Slow 4-bar phaser; more knob means deeper and more resonant")
def _(g):
    def ch(x,i):
        l=g.lfo("0.25",f"{i*0.12}"); f=g.v(f"500.0*exp({l}*(0.4 + k*1.3))"); t=g.v(f"tan(3.141592653589793*{f}/samplerate)"); c=g.v(f"({t}-1.0)/({t}+1.0)")
        fb=g.H(); y=g.v(f"{x} + {fb}*k*0.68")
        for _ in range(6):
            a=g.H(); z=g.v(f"{c}*{y} + {a}"); g.end(f"{a} = fixdenorm({y} - {c}*{z})"); y=z
        g.end(f"{fb} = tanh({y})"); return g.v(f"({x} + {y}*min(1.0,k*2.0))*(1.0 - 0.3*min(1.0,k*2.0))")
    return st(ch)
@fx(H,"Flanger","Flanger sweep over 8 bars")
def _(g):
    def ch(x,i):
        l=g.lfo("0.125",f"{i*0.2}"); d=g.D(4000); z=g.rd(d,f"(0.0045 + 0.0038*{l})*samplerate"); g.wr(d,f"{x} + tanh({z})*k*0.72")
        return g.v(f"({x} + {z}*k*0.9)*(1.0 - 0.3*k)")
    return st(ch)
@fx(H,"Chorus","Wide three-voice chorus")
def _(g):
    def ch(x,i):
        d=g.D(6000); g.wr(d,x); s=[]
        for j,f in enumerate((0.23,0.37,0.51)):
            p=g.osc(f"{f}"); s.append(g.rd(d,f"(0.013 + {j*0.004} + 0.0028*sin({PI2}*({p} + {i*0.27 + j*0.33:.2f})))*samplerate"))
        w=g.hpf(f"({'+'.join(s)})*0.42","130.0"); return g.v(f"{x}*(1.0 - 0.35*k) + {w}*k")
    return st(ch)
@fx(H,"Spiral","Echo that keeps climbing in pitch like a spiral")
def _(g):
    p=g.osc("k*7.0 + 0.3"); cs=g.v(f"cos({PI2}*{p})"); sn=g.v(f"sin({PI2}*{p})")
    def ch(x,i):
        d=g.D(); z=g.rd(d,f"bs*{0.25 if i==0 else 0.375}"); a,b=g.hilb(z); s=g.v(f"{a}*{cs} + {b}*{sn}" if i==0 else f"{a}*{cs} - {b}*{sn}")
        s=g.lpf(g.hpf(s,"160.0"),"7000.0"); g.wr(d,f"{x}*0.7 + tanh({s})*(0.3 + 0.36*k)"); return g.v(f"{x}*(1.0 - 0.25*k) + {s}*k*0.85")
    return st(ch)
@fx(H,"Resonator","Tuned metallic resonances that drift slowly")
def _(g):
    l=g.lfo("0.125")
    def ch(x,i):
        o=[]
        for j,f in enumerate((110.0,164.81,220.0)):
            d=g.D(4000); z=g.rd(d,f"samplerate/({f}*(1.0 + {l}*0.012*{(1,-1)[(i+j)%2]}))"); q=g.lpf(z,"3800.0"); g.wr(d,f"{x}*0.3 + {q}*(0.7 + 0.27*k)"); o.append(z)
        w=g.hpf("+".join(o),"90.0"); return g.v(f"{x}*(1.0 - 0.5*k) + tanh({w}*0.5)*k*0.8")
    return st(ch)
@fx(H,"Acid","Acid filter jumping on every 16th note")
def _(g):
    p=g.ph("16.0"); s=g.v(f"floor(wrap(pos,0.0,1.0)*16.0)"); r=g.v(f"wrap(sin({s}*12.9898 + 4.1)*437.585,0.0,1.0)"); r=g.lpf(r,"45.0")
    f=g.v(f"exp(mix(9.7, 5.5 + {r}*2.3 + (1.0 - {p})*(1.0 - {p})*0.9, sqrt(k)))"); co=g.svfc(f,"0.8 + k*7.0")
    def ch(x,i): l,b,h=g.svf(x,co); return g.v(f"tanh({l}*(1.0 + k*0.8))*(1.0 - 0.1*k)")
    return st(ch)
@fx(H,"Ring Mod","Ring modulation that drifts around")
def _(g):
    l=g.lfo("0.125"); p=g.osc(f"70.0 + k*260.0 + {l}*35.0")
    def ch(x,i): return g.v(f"{x}*(1.0 - k*0.75) + {x}*sin({PI2}*({p} + {i*0.25}))*k*1.1")
    return st(ch)
@fx(H,"Vibrato","Pitch that floats and goes out of tune")
def _(g):
    p=g.osc("0.6 + k*3.6")
    def ch(x,i): d=g.D(6000); g.wr(d,x); return g.rd(d,f"2.0 + k*0.0035*samplerate*(1.0 + sin({PI2}*({p} + {i*0.15})))")
    return st(ch)
@fx(H,"Auto Pan","Spins the sound left and right in dotted 8ths")
def _(g):
    l=g.v(f"{g.lfo('5.333333333333333')}*k"); lo=[g.lpf(x,"140.0") for x in("in1","in2")]
    return g.v(f"{lo[0]} + (in1 - {lo[0]})*(1.0 + {l}*0.95)*(1.0 - 0.2*k)"),g.v(f"{lo[1]} + (in2 - {lo[1]})*(1.0 - {l}*0.95)*(1.0 - 0.2*k)")
@fx(H,"Trance","3-against-4 cycling filter, pure hypnotic techno")
def _(g):
    p=g.ph("5.333333333333333"); e=g.v(f"exp(-{p}*3.2)*min(1.0,{p}*40.0)"); m=g.lfo("0.25"); f=g.v(f"exp(mix(9.8, 5.3 + {e}*3.0 + {m}*0.45, min(1.0,k*1.15)))"); co=g.svfc(f,"0.75 + k*3.6")
    def ch(x,i): l,b,h=g.svf(x,co); return g.v(f"tanh({l}*(1.0 + k*0.7))*(1.0 - k*0.2)")
    return st(ch)
# ============ SPACE
def rev(g,rt,damp,hp,amt,dryc,size=1.0,pre=None,post=None):
    a=[]
    for i,x in enumerate(("in1","in2")):
        if pre: d=g.D(24000); g.wr(d,x); x=g.rd(d,f"{pre}*samplerate")
        a.append(g.hpf(x,hp))
    w=g.verb(a[0],a[1],rt,damp,size)
    if post: w=post(w)
    return tuple(g.v(f"{x}*(1.0 - {dryc}*k) + {y}*k*{amt}") for x,y in zip(("in1","in2"),w))
@fx(E,"Reverb","Short, clean reverb to add some air")
def _(g): return rev(g,"0.7 + k*1.6","6500.0","180.0",0.9,0.2,0.7,"0.008")
@fx(E,"Hall","Huge cathedral with a long tail")
def _(g): return rev(g,"3.0 + k*7.0","5000.0","220.0",0.75,0.4,1.35,"0.028")
@fx(E,"Fog","Dark, deep reverb, like a rave in the distance")
def _(g): return rev(g,"2.0 + k*5.0","900.0","60.0",0.95,0.55,1.2,"0.02")
@fx(E,"Shimmer","Reverb with a glow one octave up")
def _(g):
    h=[g.H(),g.H()]; a=[g.hpf(f"{x} + {q}*k*0.42","200.0") for x,q in zip(("in1","in2"),h)]; w=g.verb(a[0],a[1],"3.0 + k*4.0","6000.0",1.3)
    s=[g.shift(y,"2.0",0.09) for y in w]
    for q,y in zip(h,s): g.end(f"{q} = tanh({y})")
    return tuple(g.v(f"{x}*(1.0 - 0.35*k) + ({y}*0.6 + {z}*0.45)*k") for x,y,z in zip(("in1","in2"),w,s))
@fx(E,"Abyss","Tail one octave down, for dark breaks")
def _(g):
    s=[g.shift(x,"0.5",0.1) for x in("in1","in2")]; s=[g.hpf(f"{x} + {y}*0.4","45.0") for x,y in zip(s,("in1","in2"))]; w=g.verb(s[0],s[1],"3.0 + k*5.0","1500.0",1.35)
    return tuple(g.v(f"{x}*(1.0 - 0.5*k) + tanh({y}*1.1)*k*0.62") for x,y in zip(("in1","in2"),w))
@fx(E,"Dub Delay","Dub delay that gets dirtier with every repeat")
def _(g):
    m=g.osc("0.4")
    def ch(x,i):
        d=g.D(); z=g.rd(d,f"bs*0.75 + sin({PI2}*({m} + {i*0.25}))*0.0006*samplerate"); y=g.lpf(g.hpf(z,"220.0"),"2600.0"); g.wr(d,f"{x}*0.8 + tanh({y}*1.3)*(0.35 + 0.42*k)")
        return g.v(f"{x}*(1.0 - 0.2*k) + {y}*k*1.15")
    return st(ch)
@fx(E,"Ping Pong","Delay bouncing from side to side")
def _(g):
    a,b=g.D(),g.D(); za=g.rd(a,"bs*0.5"); zb=g.rd(b,"bs*0.5"); fa=g.lpf(g.hpf(za,"300.0"),"6000.0"); fb=g.lpf(g.hpf(zb,"300.0"),"6000.0")
    g.wr(a,f"(in1 + in2)*0.5 + tanh({fb})*(0.3 + 0.45*k)"); g.wr(b,f"tanh({fa})*(0.55 + 0.35*k)")
    return g.v(f"in1*(1.0 - 0.15*k) + {fa}*k*0.95"),g.v(f"in2*(1.0 - 0.15*k) + {fb}*k*0.95")
@fx(E,"Tape Echo","Wobbly, worn-out tape echo")
def _(g):
    p=g.osc("0.7"); q=g.osc("5.1"); w=g.v(f"(sin({PI2}*{p})*0.0011 + sin({PI2}*{q})*0.00016)*samplerate*(0.4 + k)")
    def ch(x,i):
        d=g.D(); z=g.rd(d,f"bs*{0.5 if i==0 else 0.5} + {w} + {0.004*i}*samplerate"); y=g.lpf(g.hpf(z,"120.0"),"3200.0 - k*1200.0"); g.wr(d,f"tanh(({x}*0.8 + {y}*(0.4 + 0.45*k))*1.2)*0.9"); return g.v(f"{x}*(1.0 - 0.2*k) + {y}*k*1.05")
    return st(ch)
@fx(E,"Breathe","Reverb that ducks on every hit and grows in the gaps")
def _(g):
    e=g.env("(in1 + in2)*0.5","2.0","160.0"); dk=g.v(f"1.0/(1.0 + {e}*{e}*60.0*k)"); return rev(g,"3.0 + k*5.0","4500.0","150.0",1.7,0.15,1.3,"0.015",lambda w:[g.v(f"{y}*{dk}") for y in w])
@fx(E,"Wide","Opens up the stereo without breaking mono or the low end")
def _(g):
    m=g.v("(in1 + in2)*0.5"); s=g.v("(in1 - in2)*0.5"); d=g.D(4000); g.wr(d,m); z=g.hpf(g.rd(d,"0.011*samplerate"),"350.0"); s2=g.v(f"{s}*(1.0 + k*0.7) + {z}*k*0.6"); return g.v(f"{m} + {s2}"),g.v(f"{m} - {s2}")
# ============ RHYTHM
def gain(g,e): return tuple(g.v(f"{x}*{e}") for x in("in1","in2"))
@fx(R,"Sidechain","Classic quarter-note pumping, no kick needed")
def _(g): p=g.ph("4.0"); e=g.v(f"1.0 - k*(1.0 - min(1.0, {p}*{p}*2.6 + {p}*0.2))*0.98"); return gain(g,g.lpf(e,"90.0"))
@fx(R,"Gate","Chops the sound into 16ths that get shorter and shorter")
def _(g): p=g.ph("16.0"); e=g.v(f"({p} < (1.0 - k*0.7)) ? 1.0 : (1.0 - min(1.0,k*3.0))"); return gain(g,g.lpf(e,"140.0"))
@fx(R,"Trance Gate","One-bar gate pattern")
def _(g):
    s=g.v("floor(wrap(pos,0.0,1.0)*16.0)"); pat=[1,0,1,1,0,1,1,0,1,0,1,1,0,1,0,1]; e=g.v("+".join(f"({s} == {i}.0)" for i,x in enumerate(pat) if x)); p=g.ph("16.0"); q=g.v(f"{e}*(({p} < 0.8) ? 1.0 : 0.0)"); return gain(g,g.lpf(f"mix(1.0,{q},k)","110.0"))
@fx(R,"Tremolo","Volume pulsing in 8th notes")
def _(g): p=g.ph("8.0"); return gain(g,g.v(f"1.0 - k*0.95*(0.5 + 0.5*cos({PI2}*{p}))"))
@fx(R,"Offbeat","Only lets the offbeat through")
def _(g): p=g.ph("4.0"); e=g.v(f"(({p} > 0.48)*({p} < 0.94)) ? 1.0 : 0.0"); return gain(g,g.lpf(f"mix(1.0,{e},k)","70.0"))
def rep(g,win,n):
    w=g.v(f"4.0*bs*{win}"); t=g.v(f"wrap(pos/{win},0.0,1.0)*{w}"); sl=g.v(f"{w}/{n}"); q=g.v(f"floor({t}/{sl})"); u=g.v(f"{t} - {q}*{sl}"); e=g.v(f"min(1.0,min({u},{sl} - {u})/(0.002*samplerate))")
    def ch(x,i): d=g.D(); g.wr(d,x); z=g.rd(d,f"max(1.0,{q}*{sl})"); return g.v(f"{z}*{e}*(1.0 - k*0.25)")
    return st(ch)
@fx(R,"Repeat","Repeats slices of the sound; more knob, shorter slices")
def _(g): n=g.v("exp(0.6931471805599453*floor(1.0 + min(k,0.999)*4.0))"); return rep(g,"0.5",n)
@fx(R,"Stutter","Stutter that speeds up inside every beat")
def _(g): n=g.v("floor(2.0 + min(k,0.999)*11.0)"); return rep(g,"0.25",n)
@fx(R,"Polyrhythm","Five hits over sixteen steps, with a filter")
def _(g):
    b=g.v("wrap(pos,0.0,1.0)*16.0"); s=g.v(f"floor({b})"); tr=g.v(f"min(floor(({s} + 0.5)/3.0),4.0)"); u=g.v(f"{b} - {tr}*3.0"); e=g.v(f"exp(-{u}*0.85)*min(1.0,{u}*12.0)"); f=g.v(f"exp(mix(9.8,5.6 + {e}*3.6,min(1.0,k*1.2)))"); co=g.svfc(f,"0.8 + k*1.8"); a=g.v(f"mix(1.0,0.12 + {e}*1.25,k)")
    def ch(x,i): l,bb,h=g.svf(x,co); return g.v(f"{l}*{a}")
    return st(ch)
@fx(R,"Reverse","Plays the sound backwards, beat by beat")
def _(g):
    p=g.ph("4.0"); e=g.v(f"min(1.0,min({p},1.0 - {p})*40.0)")
    def ch(x,i): d=g.D(); g.wr(d,x); z=g.rd(d,f"1.0 + 2.0*{p}*bs"); return g.v(f"{x}*(1.0 - k) + {z}*{e}*k")
    return st(ch)
@fx(R,"Ghost","Ghost notes in 16ths between the hits")
def _(g):
    en=g.env("(in1 + in2)*0.5","1.0","70.0"); dk=g.v(f"1.0/(1.0 + {en}*{en}*40.0)")
    def ch(x,i): d=g.D(); z=g.rd(d,f"bs*{0.25 if i==0 else 0.27}"); y=g.lpf(g.hpf(z,"450.0"),"5200.0"); g.wr(d,f"{x} + {y}*(0.3 + 0.4*k)"); return g.v(f"{x} + {y}*{dk}*k*2.6")
    return st(ch)
# ============ HEAT
@fx(C,"Compressor","Punchier compression with make-up gain")
def _(g):
    e=g.env("max(abs(in1),abs(in2))","6.0","110.0"); db=g.v(f"8.685889638*log({e} + 0.00001)"); th=g.v("-10.0 - 16.0*k"); ov=g.v(f"max(0.0,{db} - {th})"); gr=g.v(f"exp((-{ov}*0.62*k + k*8.5)*0.115129255)"); return tuple(g.v(f"{x}*{gr}") for x in("in1","in2"))
@fx(C,"Drive","Warm everyday saturation")
def _(g):
    dr=g.v("1.0 + k*k*9.0 + k*2.0"); 
    def ch(x,i): return g.v(f"tanh({x}*{dr})/(1.0 + (({dr}) - 1.0)*0.17)")
    return st(ch)
def dcb(g,x): return g.hpf(x,"12.0")
@fx(C,"Tube","Asymmetric saturation with even harmonics")
def _(g):
    dr=g.v("1.0 + k*5.0"); b=g.v("k*0.35")
    def ch(x,i): y=g.v(f"(tanh({x}*{dr} + {b}) - tanh({b}))/(1.0 + k*1.3)"); return g.lpf(dcb(g,y),"16000.0 - k*7000.0")
    return st(ch)
@fx(C,"Fuzz","Beastly industrial distortion")
def _(g):
    dr=g.v("1.0 + k*22.0"); co=g.svfc("900.0","0.7")
    def ch(x,i): y=g.v(f"sin(clamp({x}*{dr},-7.0,7.0)*(1.0 + k*0.6))"); y=g.v(f"mix({x},{y},min(1.0,k*3.0))"); l=g.lpf(dcb(g,y),"14000.0 - k*8500.0"); return g.v(f"{l}*(1.0 - k*0.62)")
    return st(ch)
@fx(C,"Tape","Tape: saturates, softens the highs and wobbles a little")
def _(g):
    p=g.osc("0.8"); q=g.osc("6.3"); w=g.v(f"2.0 + k*samplerate*0.0009*(1.0 + sin({PI2}*{p})*0.7 + sin({PI2}*{q})*0.12)")
    def ch(x,i): d=g.D(4000); g.wr(d,x); z=g.rd(d,w); y=g.v(f"tanh({z}*(1.0 + k*2.6))/(1.0 + k*0.75)"); lo=g.lpf(y,"90.0"); return g.lpf(f"{y} + {lo}*k*0.3","18000.0 - k*11500.0")
    return st(ch)
@fx(C,"Vinyl","Old record: crackle, hiss and fewer highs")
def _(g):
    e=g.env("max(abs(in1),abs(in2))","5.0","900.0"); pr=g.v(f"min(1.0,{e}*8.0)"); p=g.osc("0.555"); w=g.v(f"2.0 + k*samplerate*0.0016*(1.0 + sin({PI2}*{p}))"); co=g.svfc("2600.0","1.6")
    def ch(x,i):
        d=g.D(4000); g.wr(d,x); z=g.rd(d,w); n=g.v("noise()"); m=g.v("noise()"); cr=g.v(f"(({n} > 0.9993) ? {m} : 0.0)*7.0"); l,b,h=g.svf(f"{cr} + {m}*0.012",co)
        y=g.lpf(g.hpf(z,"20.0 + k*130.0"),"17000.0 - k*12500.0"); return g.v(f"tanh({y}*(1.0 + k*0.6)) + {b}*k*0.55*{pr}")
    return st(ch)
@fx(C,"Bitcrush","Lowers bits and sample rate for dirty digital sound")
def _(g):
    r=g.v("mix(samplerate,1900.0,sqrt(k))/samplerate"); h=g.H(); n=g.v(f"{h} + {r}"); t=g.v(f"{n} >= 1.0"); g.end(f"{h} = {n} - {t}"); q=g.v("exp(0.6931471805599453*(15.0 - k*11.0))")
    def ch(x,i): s=g.H(); y=g.v(f"{t} ? floor({x}*{q} + 0.5)/{q} : {s}"); g.end(f"{s} = {y}"); return y
    return st(ch)
@fx(C,"Rumble","Low techno rumble built from your kick")
def _(g):
    m=g.lpf(g.lpf("(in1 + in2)*0.5","170.0"),"170.0"); w=g.verb(m,m,"1.1 + k*1.3","400.0",0.8); co=g.svfc("115.0","0.9"); l,b,h=g.svf(f"({w[0]} + {w[1]})*3.0",co); y=g.hpf(f"tanh({l}*(1.0 + k*2.0))","32.0"); p=g.ph("4.0"); dk=g.lpf(f"min(1.0,max(0.0,{p} - 0.08)*3.2)","60.0")
    return tuple(g.v(f"{x} + {y}*{dk}*k*0.4") for x in("in1","in2"))
@fx(C,"Sub","Boosts the low end and makes it audible on small speakers")
def _(g):
    m=g.v("(in1 + in2)*0.5"); co=g.svfc("75.0","0.8"); l,b,h=g.svf(m,co); s=g.v(f"tanh({l}*(1.2 + k*2.5))"); a=g.hpf(f"{s}*{s}*{s}","60.0")
    return tuple(g.v(f"{x}*(1.0 - k*0.12) + ({s}*0.42 + {a}*0.3)*k") for x in("in1","in2"))
@fx(C,"Sparkle","Adds brand-new highs with harmonics")
def _(g):
    def ch(x,i): h=g.hpf(g.hpf(x,"3200.0"),"3200.0"); y=g.v(f"tanh({h}*(2.0 + k*5.0))"); y=g.hpf(f"{y} + {y}*{y}*0.4","4500.0"); return g.v(f"{x} + {y}*k*0.7")
    return st(ch)
# ============ TRANSITIONS
@fx(T,"Filter","Closes the highs until only the bottom is left")
def _(g):
    f=g.v("exp(mix(9.85,4.95,k))"); co=g.svfc(f,"0.72 + k*(1.0 - k)*5.0"); c2=g.svfc(f,"0.7")
    def ch(x,i): l,b,h=g.svf(x,co); l,b,h=g.svf(l,c2); return l
    return st(ch)
@fx(T,"High Pass","Removes the lows bit by bit to build tension")
def _(g):
    f=g.v("exp(mix(3.0,8.1,k))"); co=g.svfc(f,"0.72 + k*(1.0 - k)*4.0"); c2=g.svfc(f,"0.7")
    def ch(x,i): l,b,h=g.svf(x,co); l,b,h=g.svf(h,c2); return h
    return st(ch)
@fx(T,"Bass Cut","Removes only the bass, for blending two tracks")
def _(g):
    co=g.svfc("210.0","0.7071")
    def ch(x,i):
        l,b,h=g.svf(x,co); l1,b,_h=g.svf(l,co); _l,b,h1=g.svf(h,co); return g.v(f"mix({x},{h1},clamp(k,0.0,1.0))")
    return st(ch)
@fx(T,"Riser","Noise rising on top of your sound")
def _(g):
    e=g.env("max(abs(in1),abs(in2))","20.0","1500.0"); p=g.ph("4.0"); a=g.v(f"min(1.0,{e}*3.0)*k*k*(0.45 + 0.55*{p})"); co=g.svfc("exp(mix(6.2,9.2,k))","1.3"); ch2=g.svfc("exp(mix(3.0,6.2,k))","0.8")
    def ch(x,i): l,b,h=g.svf("noise()",co); l2,b2,h2=g.svf(x,ch2); return g.v(f"{h2} + {b}*{a}*0.38")
    return st(ch)
@fx(T,"Washout","Everything dissolves into a giant reverb with no lows")
def _(g):
    f=g.v("60.0 + k*k*700.0"); a=[g.hpf(x,f) for x in("in1","in2")]; w=g.verb(a[0],a[1],"2.0 + k*k*14.0","6500.0",1.4); return tuple(g.v(f"{x}*(1.0 - k*k*0.95) + {y}*k*1.05") for x,y in zip(a,w))
@fx(T,"Freeze","Freezes the sound into an endless cloud")
def _(g):
    hd=g.v("clamp((k - 0.75)*5.0,0.0,1.0)"); a=[g.hpf(x,"120.0") for x in("in1","in2")]; w=g.verb(a[0],a[1],"2.0 + k*12.0","5500.0",1.4,f"(1.0 - {hd})",hd); return tuple(g.v(f"{x}*(1.0 - clamp(k*1.25,0.0,1.0)) + {y}*min(1.0,k*1.5)*0.95") for x,y in zip(("in1","in2"),w))
@fx(T,"Tape Stop","Slows the sound down like a stopping turntable")
def _(g):
    h=g.H(); n=g.v(f"(k < 0.02) ? 0.0 : min(185000.0,{h} + k*k)"); g.end(f"{h} = {n}"); a=g.v("sqrt(max(0.0,1.0 - k*k*k))"); lf=g.v("16000.0 - k*15000.0")
    def ch(x,i): d=g.D(); g.wr(d,x); z=g.rd(d,f"1.0 + {n}"); y=g.lpf(z,lf); return g.v(f"{y}*{a}")
    return st(ch)
@fx(T,"Pitch Rise","Raises the pitch up to an octave while cutting the lows")
def _(g):
    r=g.v("exp(0.6931471805599453*k)"); f=g.v("20.0 + k*k*500.0")
    def ch(x,i): return g.hpf(g.shift(x,r,0.06),f)
    return st(ch)
@fx(T,"Echo Out","Your sound leaves and only the echoes stay")
def _(g):
    sd=g.v("1.0 - clamp((k - 0.55)*2.6,0.0,1.0)")
    def ch(x,i): d=g.D(); z=g.rd(d,f"bs*{0.75 if i==0 else 0.5}"); y=g.lpf(g.hpf(z,"100.0 + k*250.0"),"7000.0 - k*3000.0"); g.wr(d,f"{x}*{sd} + tanh({y}*1.02)*(0.45 + 0.5*k)"); return g.v(f"{x}*(1.0 - k*k) + {y}*min(1.0,k*1.4)")
    return st(ch)
@fx(T,"Radio","Turns it into a distant radio")
def _(g):
    a=g.svfc("exp(mix(3.2,6.4,k))","0.8 + k*0.5"); b=g.svfc("exp(mix(9.8,7.7,k))","0.8 + k*0.7")
    def ch(x,i): l,_,h=g.svf(x,a); l,_,_h=g.svf(h,b); return g.v(f"tanh({l}*(1.0 + k*2.6))*(1.0 + k*0.7)")
    y=st(ch); m=g.v(f"({y[0]} + {y[1]})*0.5"); return tuple(g.v(f"mix({x},{m},k)") for x in y)

PRE="""kt = clamp(in3, 0.0, 1.0);
kn = kh + (kt - kh)*(1.0 - exp(-1.0/(0.02*samplerate)));
k = (abs(kt - kn) < 0.00001) ? kt : kn;
dif = in4 - lastb;
run = (dif > 0.000000001)*(dif < 0.001);
wrp = in4 < (lastb - 0.5);
ic0 = (inch <= 0.0) ? 125.0/240.0/samplerate : inch;
jmp = abs(dif - ic0) > ic0*0.2;
inc = run ? (jmp ? dif : ic0 + (dif - ic0)*0.002) : ic0;
flo = floor(posh);
fra = posh - flo;
bnk = flo + (in4 < (fra - 0.5));
posn = ((run + wrp) > 0.5) ? (bnk + in4) : (posh + inc);
pos = wrap(posn, 0.0, 96.0);
bs = min(0.25/inc, 180000.0);
""".strip().split("\n")
def build(f):
    g=G(); l,r=f["fn"](g)
    on="on = clamp(k*25.0, 0.0, 1.0);"
    post=[on]
    for n,x,i in(("a",l,"in1"),("b",r,"in2")):
        post+=[f"w{n} = {x};",f"m{n} = abs(w{n});",f"s{n} = (m{n} > 1.0) ? (1.0 + tanh(m{n} - 1.0)*0.5)*sign(w{n}) : w{n};"]
    post+=["out1 = mix(in1, sa, on);","out2 = mix(in2, sb, on);"]
    end=["kh = k;","lastb = in4;","inch = inc;","posh = pos;"]
    H=[("kh","0"),("lastb","0"),("inch","0"),("posh","0")]+g.h
    return dict(h=H,d=g.d,c=PRE+g.c+post,e=g.e+end)
def genexpr(b): return "\r\n".join([f"History {n}({i});" for n,i in b["h"]]+[f"Delay {n}({s});" for n,s in b["d"]]+b["c"]+b["e"])
