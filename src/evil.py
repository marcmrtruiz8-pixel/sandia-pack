import fx as _f
from fx import G,st,PI2
EV=[]
def ev(group,name,desc):
    def w(f): EV.append(dict(group=group,name=name,desc=desc,fn=f)); return f
    return w
A,D,V,T,P="1 Crush","2 Destroy","3 Voices","4 Time","5 Nightmare"
IN=("in1","in2")
def rnd(g,s,seed): return g.v(f"wrap(sin({s}*12.9898 + {seed})*43758.5453,0.0,1.0)")
def stepf(g,m): b=g.v(f"pos*{m}.0"); s=g.v(f"floor({b} + 0.000001)"); u=g.v(f"clamp({b} - {s},0.0,1.0)"); return s,u
def edge(g,u,L): return g.v(f"min(1.0,min({u},1.0 - {u})*{L}/(0.0025*samplerate))")
VOW=((800,1150,2900),(420,1700,2600),(320,2100,2900),(450,820,2830),(325,700,2700))
def vowel(g,ix):
    f=[]
    for j in range(3):
        e=f"{VOW[4][j]}.0"
        for i in(3,2,1,0): e=f"(({ix} < {i}.5) ? {VOW[i][j]}.0 : {e})"
        f.append(g.lpf(e,"18.0"))
    return f
def formant(g,x,f,q=9.0):
    o=[]
    for fr,a in zip(f,(1.0,0.7,0.35)): l,b,h=g.svf(x,g.svfc(fr,str(q))); o.append(f"{b}*{a}")
    return g.v("("+"+".join(o)+")*0.34")
def mono(g): return g.v("(in1 + in2)*0.5")

# ---------------- CRUSH
@ev(A,"Hydraulic Press","Savage multiband compression: everything equally loud, no mercy")
def _(g):
    def ch(x,i):
        lo=g.lpf(x,"160.0"); hi=g.hpf(x,"2500.0"); mi=g.v(f"{x} - {lo} - {hi}"); o=[]
        for b,t,r in((lo,0.42,120.0),(mi,0.24,70.0),(hi,0.13,45.0)):
            e=g.env(b,"1.5",str(r)); q=g.v(f"exp(log({t}/({e} + 0.0008))*0.92*k)"); q=g.v(f"clamp({q},0.03,26.0)*{e}/({e} + 0.002*k + 0.0000001)"); o.append(g.v(f"{b}*{q}"))
        return g.v(f"tanh(({'+'.join(o)})*(1.0 + k*0.5))*(1.0 - k*0.12)")
    return st(ch)
@ev(A,"Skull Crusher","Way-too-much compressor that smashes the hit and breathes in 8ths")
def _(g):
    m=g.v("max(abs(in1),abs(in2))*(1.0 + k*14.0)"); e=g.env(m,"0.25","(bs/samplerate*420.0)"); q=g.v(f"mix(1.0,min(9.0,(1.0 + k*14.0)*0.62/max({e},0.62)),min(1.0,k*1.5))")
    return tuple(g.v(f"tanh({x}*{q}*(1.0 + k*1.6))*(1.0 - k*0.2)") for x in IN)
@ev(A,"Brick to the Face","Cranks it up and slams it into a wall")
def _(g):
    dr=g.v("1.0 + k*k*55.0 + k*4.0")
    def ch(x,i): lo=g.lpf(x,"70.0"); y=g.v(f"clamp({x}*{dr},-0.8,0.8)"); z=g.v(f"mix({x},{y},min(1.0,k*4.0))"); return g.lpf(f"{z}*(1.0 - k*0.58) + {lo}*k*0.35","17000.0 - k*8000.0")
    return st(ch)
@ev(A,"Inside-Out Brain","Inverted compressor: loud things vanish, hidden things scream")
def _(g):
    e=g.env("max(abs(in1),abs(in2))","1.0","55.0"); q=g.v(f"exp(log(0.11/({e} + 0.004))*1.75*k)"); q=g.v(f"clamp({q},0.0,14.0)*{e}/({e} + 0.004*k + 0.0000001)")
    return tuple(g.v(f"tanh({x}*{q}*1.3)*(1.0 + k*0.9)/mix(1.3,1.0,k)") for x in IN)
@ev(A,"Heart Attack","Your sound beats like a heart about to blow")
def _(g):
    p=g.ph("2.0"); a=g.v(f"exp(-{p}*13.0)*min(1.0,{p}*160.0)"); p2=g.v(f"wrap({p} - 0.28,0.0,1.0)"); b=g.v(f"exp(-{p2}*15.0)*min(1.0,{p2}*160.0)"); h=g.v(f"{a} + {b}*0.75"); e=g.env("max(abs(in1),abs(in2))","5.0","700.0"); o=g.osc(f"40.0 + {h}*26.0"); th=g.v(f"sin({PI2}*{o})*{h}*min(1.0,{e}*4.0)*k*0.5"); q=g.v(f"mix(1.0,0.06 + {h}*1.5,k)"); co=g.svfc(f"exp(mix(9.8,5.4 + {h}*3.0,k))","0.9")
    def ch(x,i): l,bb,hh=g.svf(x,co); return g.v(f"tanh({l}*{q}*(1.0 + k)) + {th}")
    return st(ch)
# ---------------- DESTROY
@ev(D,"Blender of Doom","Chops your sound and spits it out shuffled, reversed and at double speed")
def _(g):
    s,u=stepf(g,16); L=g.v("bs*0.25"); r1,r2,r3,r4=[rnd(g,s,x) for x in("1.7","5.3","9.1","3.9")]; off=g.v(f"({r2} < k*1.1) ? floor({r1}*8.0)*{L} : 0.0"); rv=g.v(f"({r3} < k*0.45)"); dbl=g.v(f"({r4} < k*0.4)"); e=edge(g,u,L)
    t=g.v(f"1.0 + {off} + {rv}*2.0*{u}*{L} + (1.0 - {rv})*{dbl}*{L}*(1.0 - {u})")
    def ch(x,i): d=g.D(); g.wr(d,x); z=g.rd(d,t); return g.v(f"{z}*mix(1.0,{e},min(1.0,k*8.0))")
    return st(ch)
@ev(D,"Chainsaw Massage","Wavefolding distortion with a chainsaw engine. Very relaxing")
def _(g):
    e=g.env("max(abs(in1),abs(in2))","4.0","180.0"); p=g.osc(f"58.0 + k*45.0 + {e}*70.0"); q=g.svfc("1500.0","0.9"); m=g.v(f"1.0 - k*(0.9*{p})")
    def ch(x,i): y=g.v(f"sin(clamp({x}*(1.0 + k*16.0),-9.0,9.0))"); y=g.v(f"mix({x},{y},min(1.0,k*3.0))*{m}"); l,b,h=g.svf(y,q); return g.v(f"tanh({y}*0.7 + {b}*k*0.8)*(1.0 + 0.3*(1.0 - k))")
    return st(ch)
@ev(D,"Short Circus","Random sparks, dropouts and pixelated sound")
def _(g):
    s,u=stepf(g,32); r1,r2,r3=[rnd(g,s,x) for x in("2.1","7.7","4.4")]; dr=g.v(f"({r1} > k*0.32) ? 1.0 : 0.0"); dr=g.lpf(dr,"900.0"); hr=g.v(f"({r2} < k) ? (0.015 + {r3}*{r3}*0.16) : 1.0"); h=g.H(); n=g.v(f"{h} + {hr}*48000.0/max(48000.0,samplerate)"); t=g.v(f"({n} >= 1.0)"); g.end(f"{h} = {n} - {t}"); q=g.v(f"({r3} < k*0.7) ? 5.0 : 4096.0"); e=g.env("max(abs(in1),abs(in2))","2.0","90.0"); sp=g.v(f"({r1} > 1.0 - k*0.13) ? {e}*0.6 : 0.0")
    def ch(x,i): y0=g.H(); y=g.v(f"({t} > 0.5) ? floor({x}*{q} + 0.5)/{q} : {y0}"); g.end(f"{y0} = {y}"); return g.v(f"{y}*{dr} + noise()*{sp}")
    return st(ch)
@ev(D,"Psycho Dentist","A drill that chases your sound all the way to the molar")
def _(g):
    e=g.env("max(abs(in1),abs(in2))","3.0","130.0"); w=g.osc("7.3"); f=g.v(f"1900.0 + {e}*3600.0 + sin({PI2}*{w})*160.0"); o=g.osc(f); o2=g.osc(f"{f}*1.013 + 41.0"); dn=g.v(f"(sin({PI2}*{o}) + sin({PI2}*{o2})*0.7)*{e}*k*0.2"); co=g.svfc(f,"2.0 + k*12.0")
    def ch(x,i): l,b,h=g.svf(x,co); return g.v(f"{x}*(1.0 - k*0.55) + tanh({b}*k*2.2)*0.7 + {dn}*{(1.0,0.85)[i]}")
    return st(ch)
@ev(D,"Acid Reflux","A filter that melts itself and boils over")
def _(g):
    a=g.lfo("0.75"); en=g.env("max(abs(in1),abs(in2))","2.0","400.0"); gt=g.v(f"min(1.0,{en}*12.0)")
    def ch(x,i):
        fb=g.H(); f=g.v(f"exp(mix(9.7,5.6 + {a}*0.7 + abs({fb})*3.4,min(1.0,k*1.3)))"); co=g.svfc(f,"0.75 + k*6.5"); l,b,h=g.svf(f"{x} + {fb}*k*0.35",co); y=g.v(f"mix({l},sin(clamp({l}*(1.0 + k*6.0),-7.0,7.0)),min(1.0,k*2.0))"); yd=g.hpf(y,"25.0"); g.end(f"{fb} = fixdenorm(tanh({yd})*{gt})"); return g.v(f"{yd}*(1.0 - k*0.6)*mix(1.0,{gt},min(1.0,k*4.0))")
    return st(ch)
# ---------------- VOICES
@ev(V,"Satan on Line 2","A voice from the underworld with terrible reception")
def _(g):
    m=mono(g); a=g.shift(m,"0.5",0.075); b=g.shift(m,"0.375",0.09); p=g.osc("37.0"); d=g.D(); z=g.rd(d,"bs*0.25"); y=g.v(f"({a} + {b}*0.9)*(0.65 + 0.35*sin({PI2}*{p}))"); y=g.lpf(g.hpf(f"tanh({y}*(1.0 + k*4.0))","75.0"),"2300.0"); g.wr(d,f"{y} + {z}*0.45")
    return g.v(f"in1*(1.0 - k) + ({y} + {z}*0.45)*k*0.95"),g.v(f"in2*(1.0 - k) + ({y} - {z}*0.45)*k*0.95")
@ev(V,"Haunted Dolly","A porcelain doll singing vowels nobody asked for")
def _(g):
    s,u=stepf(g,8); f=vowel(g,g.v(f"{rnd(g,s,'6.1')}*4.99 - 0.5")); p=g.osc("5.7"); r=g.v(f"1.0 + k*(0.5 + 0.07*sin({PI2}*{p}))")
    def ch(x,i): y=g.shift(x,r,0.05+0.008*i); w=formant(g,g.v(f"tanh({y}*3.0)"),f,8.0); return g.v(f"{x}*(1.0 - k*0.9) + tanh({w}*3.2)*k*0.8")
    return st(ch)
@ev(V,"Screaming Goat","Baaaaaah. At full power")
def _(g):
    p=g.osc("10.5"); w=g.v(f"sin({PI2}*{p})"); r=g.v(f"1.0 + k*(0.26 + 0.13*{w})"); am=g.v(f"1.0 - k*0.42*(1.0 - {w})")
    def ch(x,i): y=g.shift(x,r,0.045); y=g.v(f"tanh({y}*(1.0 + k*7.0))"); f=formant(g,y,("560.0","1850.0","2700.0"),6.5); return g.v(f"{x}*(1.0 - k*0.88) + tanh({f}*3.4)*{am}*k*0.85")
    return st(ch)
@ev(V,"Angry Gnome","A very small man yelling at you in 32nd notes")
def _(g):
    s,u=stepf(g,16); r1=rnd(g,s,"8.2"); b=g.v(f"wrap({u}*2.0,0.0,1.0)"); tr=g.lpf(f"({r1} < k*0.75) ? (({b} < 0.5) ? 1.25 : 0.0) : 1.0","220.0"); r=g.v(f"1.0 + k*(1.0 + floor({r1}*3.0)*0.12)")
    def ch(x,i): y=g.hpf(g.shift(x,r,0.038),"40.0 + k*260.0"); return g.v(f"tanh({y}*(1.0 + k*4.5))*{tr}*(1.0 - k*0.12)")
    return st(ch)
@ev(V,"Drunk Robot","A vocoder six drinks in")
def _(g):
    s,u=stepf(g,4); n=g.v(f"floor({rnd(g,s,'3.3')}*5.0)"); w=g.osc("0.63"); w2=g.osc("2.9"); f=g.lpf(f"82.41*exp({n}*0.1733) + sin({PI2}*{w})*6.0*k + sin({PI2}*{w2})*2.0*k","9.0"); o=g.osc(f); e=g.env("max(abs(in1),abs(in2))","3.0","110.0"); sw=g.v(f"({o}*2.0 - 1.0)*{e}"); vf=vowel(g,g.v(f"2.0 + 1.9*sin({PI2}*{w}*2.0)")); fo=formant(g,sw,vf,7.0)
    def ch(x,i): d=g.D(6000); z=g.rd(d,f"samplerate/max(45.0,{f}*{(1.0,1.007)[i]})"); q=g.lpf(z,"4200.0"); g.wr(d,f"{x}*0.35 + {q}*(0.6 + 0.33*k)"); return g.v(f"{x}*(1.0 - k*0.85) + tanh({z}*0.75 + {fo}*3.6)*k*0.85")
    return st(ch)
# ---------------- TIME
@ev(T,"Washing Machine Rave","Spins faster and faster until the end of the bar")
def _(g):
    p=g.ph("1.0"); n=g.v("floor(3.0 + k*22.0)"); r=g.v(f"{PI2}*{p}*{p}*{n}"); sn=g.v(f"sin({r})"); cs=g.v(f"cos({r})"); co=g.svfc(f"exp(9.6 - k*(1.6 - 1.5*{cs}))","0.9 + k*1.5")
    def ch(x,i): d=g.D(4000); g.wr(d,x); z=g.rd(d,f"2.0 + k*0.0022*samplerate*(1.0 + {sn}*{(1,-1)[i]}.0)"); l,b,h=g.svf(z,co); return g.v(f"{l}*(1.0 + k*0.85*{sn}*{(1,-1)[i]}.0)")
    return st(ch)
@ev(T,"Hungry Black Hole","Every echo falls lower until the void eats it")
def _(g):
    o=[]
    for i,x in enumerate(IN): d=g.D(); z=g.rd(d,f"bs*{(0.5,0.75)[i]}"); y=g.lpf(g.hpf(g.shift(z,"0.8",0.085),"38.0"),"3600.0"); g.wr(d,f"{x}*0.85 + tanh({y}*1.15)*(0.35 + 0.42*k)"); o.append(y)
    w=g.verb(o[0],o[1],"2.0 + k*4.0","1800.0",1.2); return tuple(g.v(f"{x}*(1.0 - k*0.6) + ({y}*0.95 + {z}*0.5)*k") for x,y,z in zip(IN,o,w))
@ev(T,"Déjà Vu","Bits of the past come back when you least expect it, sometimes backwards")
def _(g):
    s,u=stepf(g,8); L=g.v("bs*0.5"); r1,r2,r3=[rnd(g,s,x) for x in("1.1","2.9","6.7")]; on=g.v(f"({r1} < k*0.85) ? 1.0 : 0.0"); off=g.v(f"(1.0 + floor({r2}*4.0))*bs"); rv=g.v(f"({r3} < 0.4) ? 1.0 : 0.0"); e=edge(g,u,L); t=g.v(f"1.0 + {on}*({off} + {rv}*2.0*{u}*{L})")
    def ch(x,i): d=g.D(); g.wr(d,x); z=g.rd(d,t); l=g.hpf(z,"180.0"); return g.v(f"mix({x},({z}*0.75 + {l}*0.45)*{e},{on})")
    return st(ch)
@ev(T,"Stairway to Hell","One step down on every 16th note, bar after bar")
def _(g):
    s=g.v("floor(wrap(pos,0.0,1.0)*16.0 + 0.000001)"); r=g.lpf(f"exp(-0.057762265*{s}*k*1.25)","120.0")
    def ch(x,i): y=g.shift(x,r,0.055); return g.v(f"tanh({y}*(1.0 + k*2.2))*(1.0 - k*0.15)")
    return st(ch)
@ev(T,"Monday Hangover","Everything moves, everything spins and nothing is in tune")
def _(g):
    a,b,c=g.osc("0.31"),g.osc("1.7"),g.osc("0.13")
    def ch(x,i):
        o=i*0.21; d=g.D(12000); g.wr(d,x); t=g.v(f"2.0 + k*samplerate*(0.011*(1.0 + sin({PI2}*({a} + {o}))) + 0.0016*(1.0 + sin({PI2}*({b} + {o}))))"); z=g.rd(d,t); z2=g.rd(d,f"{t}*1.35 + k*0.031*samplerate"); co=g.svfc(f"exp(9.7 - k*(2.0 + 0.8*sin({PI2}*({c} + {o}))))","0.8 + k*0.9"); l,bb,h=g.svf(f"{z} + {z2}*k*0.55",co); return g.v(f"tanh({l}*(1.0 + k*0.7))/(1.0 + k*0.2)")
    return st(ch)
# ---------------- NIGHTMARE
@ev(P,"Budget Exorcism","A reverb that screams, climbs in pitch and refuses to leave")
def _(g):
    h=[g.H(),g.H()]; p=g.osc("83.0"); a=[g.hpf(f"{x} + {q}*k*0.5","260.0") for x,q in zip(IN,h)]; w=g.verb(a[0],a[1],"2.5 + k*4.0","5200.0",1.25); e=g.env("(in1 + in2)*0.5","2.0","190.0"); dk=g.v(f"1.0/(1.0 + {e}*{e}*40.0*k)"); o=[]
    for q,y in zip(h,w): s=g.shift(y,"1.335",0.06); s=g.v(f"tanh({s}*1.6)*(0.7 + 0.3*sin({PI2}*{p}))"); g.end(f"{q} = fixdenorm({s})"); o.append(formant(g,g.v(f"{s} + {y}*0.6"),("900.0","1500.0","2900.0"),3.0))
    return tuple(g.v(f"{x}*(1.0 - k*0.45) + tanh({y}*3.0)*{dk}*k") for x,y in zip(IN,o))
@ev(P,"Wasps in My Pants","A whole swarm inside your loop")
def _(g):
    def ch(x,i):
        d=g.D(4000); g.wr(d,x); s=[]
        for j,f in enumerate((71.0,97.0,128.0,163.0,191.0)):
            p=g.osc(f"{f+i*3.7} + k*{30+j*9}.0"); s.append(g.rd(d,f"{3+j*7}.0 + (0.0012 + {j*0.0007:.4f})*samplerate*(1.0 + sin({PI2}*{p})*0.92)"))
        w=g.hpf(f"tanh(({'+'.join(s)})*(0.4 + k*0.9))","420.0"); return g.v(f"{x}*(1.0 - k*0.72) + {w}*k*0.72")
    return st(ch)
@ev(P,"Sleep Paralysis Demon","A frozen low cloud breathing on top of you")
def _(g):
    hd=g.v("clamp((k - 0.55)*4.0,0.0,1.0)"); a=[g.shift(x,"0.5",0.1) for x in IN]; w=g.verb(a[0],a[1],"3.0 + k*9.0","1300.0",1.4,f"(1.0 - {hd}*0.88)",g.v(f"{hd}*0.9")); b=g.v(f"0.6 + 0.4*{g.lfo('0.5')}")
    return tuple(g.v(f"{x}*(1.0 - min(1.0,k*1.15)*0.9) + tanh({y}*1.2)*{b}*min(1.0,k*1.4)*0.85") for x,y in zip(IN,w))
@ev(P,"Elevator of Regret","Nosedives for two bars, then starts all over again")
def _(g):
    p=g.ph("0.5"); f=g.v(f"430.0*exp(-{p}*2.1)")
    def ch(x,i):
        o=[]
        for m in(1.0,1.51): d=g.D(6000); z=g.rd(d,f"samplerate/({f}*{m*(1+i*0.006):.4f})"); q=g.lpf(z,"3000.0"); g.wr(d,f"{x}*0.32 + tanh({q})*(0.55 + 0.38*k)"); o.append(z)
        return g.v(f"{x}*(1.0 - k*0.6) + tanh(({o[0]} + {o[1]}*0.7)*(0.6 + k*0.6))*k*0.75")
    return st(ch)
@ev(P,"Oopsie Apocalypse","Sinking sub bass, pixels and a nuclear reverb")
def _(g):
    p=g.ph("1.0"); o=g.osc(f"26.0 + 78.0*exp(-{p}*4.5)"); e=g.env("max(abs(in1),abs(in2))","5.0","900.0"); sb=g.v(f"tanh(sin({PI2}*{o})*2.0)*(1.0 - {p})*min(1.0,{p}*90.0)*min(1.0,{e}*4.0)*k*0.42"); h=g.H(); n=g.v(f"{h} + mix(1.0,0.1,k)"); t=g.v(f"({n} >= 1.0)"); g.end(f"{h} = {n} - {t}"); c=[]
    for x in IN: y0=g.H(); y=g.v(f"({t} > 0.5) ? {x} : {y0}"); g.end(f"{y0} = {y}"); c.append(g.lpf(f"tanh({y}*(1.0 + k*6.0))/(1.0 + k*1.1)","15000.0 - k*10500.0"))
    w=g.verb(g.hpf(c[0],"140.0"),g.hpf(c[1],"140.0"),"3.0 + k*7.0","2200.0",1.4); return tuple(g.v(f"{y}*(1.0 - k*0.3) + {z}*k*0.55 + {sb}") for y,z in zip(c,w))
def use(): _f.FX[:]=EV
