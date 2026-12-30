import json,struct,io,os,shutil,math,unicodedata,sys
from PIL import Image,ImageDraw,ImageFont,ImageFilter,ImageEnhance
from fx import FX,build,genexpr
W,HH=200,169; S=2; KC=(100,92); KR=39
SRC=Image.open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'sandia.jpg')).convert('RGB') # 800x712
BASE=SRC.crop((0,36,W*4,712)); BASE_EVIL=SRC.crop((0,0,W*4,HH*4)) # Evil sits a bit lower: its label is taller
F='Poppins-Bold.ttf'  # download it from Google Fonts
EVIL=False
def art(name):
    if EVIL: return artevil(name)
    q=4; im=BASE.copy().convert('RGBA'); 
    # soft shadow under labels and knob
    ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    f=ImageFont.truetype(F,17*q); t="Sandía "+name
    while f.getlength(t)>178*q: f=ImageFont.truetype(F,f.size-2)
    tw=f.getlength(t); d.rounded_rectangle([(W*q-tw)/2-9*q,8*q,(W*q+tw)/2+9*q,33*q],12*q,fill=(16,18,16,205))
    d.rounded_rectangle([(100-27)*q,142*q,(100+27)*q,160*q],8*q,fill=(16,18,16,205))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse([(KC[0]-KR-1)*q,(KC[1]-KR+2)*q,(KC[0]+KR+1)*q,(KC[1]+KR+5)*q],fill=(0,0,0,150)); sh=sh.filter(ImageFilter.GaussianBlur(4*q))
    im=Image.alpha_composite(Image.alpha_composite(im,sh),ov); d=ImageDraw.Draw(im)
    c=lambda r:[(KC[0]-r)*q,(KC[1]-r)*q,(KC[0]+r)*q,(KC[1]+r)*q]
    d.ellipse(c(KR+3),fill=(24,25,26,255)); 
    for i in range(24): # knob cap, subtle gradient
        r=27-i; g=58+int(i*0.7); d.ellipse(c(r),fill=(g,g,g+1,255))
    d.ellipse(c(27),outline=(92,92,94,255),width=q)
    d.text((W*q/2,20.5*q),t,font=f,fill=(255,255,255,255),anchor='mm')
    return im.convert('RGB').resize((W*S,HH*S),Image.LANCZOS)
def artevil(name):
    from PIL import ImageOps
    q=4; im=ImageOps.invert(BASE_EVIL.convert('RGB')).convert('RGBA'); ov=Image.new('RGBA',im.size,(0,0,0,0)); d=ImageDraw.Draw(ov)
    f=ImageFont.truetype(F,15*q); f1=ImageFont.truetype(F,9*q)
    while f.getlength(name)>172*q: f=ImageFont.truetype(F,f.size-2)
    tw=max(f.getlength(name),f1.getlength("EVIL SANDÍA")); d.rounded_rectangle([(W*q-tw)/2-9*q,5*q,(W*q+tw)/2+9*q,43*q],11*q,fill=(12,6,16,215)); d.rounded_rectangle([73*q,142*q,127*q,160*q],8*q,fill=(12,6,16,215))
    sh=Image.new('RGBA',im.size,(0,0,0,0)); ImageDraw.Draw(sh).ellipse([(KC[0]-KR-1)*q,(KC[1]-KR+2)*q,(KC[0]+KR+1)*q,(KC[1]+KR+5)*q],fill=(0,0,0,170)); sh=sh.filter(ImageFilter.GaussianBlur(4*q))
    im=Image.alpha_composite(Image.alpha_composite(im,sh),ov); d=ImageDraw.Draw(im); c=lambda r:[(KC[0]-r)*q,(KC[1]-r)*q,(KC[0]+r)*q,(KC[1]+r)*q]
    d.ellipse(c(KR+3),fill=(24,25,26,255))
    for i in range(24): r=27-i; g=58+int(i*0.7); d.ellipse(c(r),fill=(g,g,g+1,255))
    d.ellipse(c(27),outline=(92,92,94,255),width=q)
    d.text((W*q/2,14*q),"EVIL SANDÍA",font=f1,fill=(120,255,235,255),anchor='mm'); d.text((W*q/2,30*q),name,font=f,fill=(255,255,255,255),anchor='mm')
    return im.convert('RGB').resize((W*S,HH*S),Image.LANCZOS)
AL=".ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789+"
def b64max(b):
    n=int.from_bytes(b,'little'); bits=bin(n)[2:].zfill(len(b)*8)[::-1]; bits+= '0'*(-len(bits)%6)
    return "".join(AL[int(bits[i:i+6][::-1],2)] for i in range(0,len(bits),6))
def unb64(s,n):
    v=0; bits="".join(bin(AL.index(c))[2:].zfill(6)[::-1] for c in s)[:n*8]; return int(bits[::-1],2).to_bytes(n,'little')
APP={"major":8,"minor":1,"revision":0,"architecture":"x64","modernui":1}
def box(id,cls,ni,no,rect,out=None,**k):
    b=dict(id=id,maxclass=cls,numinlets=ni,numoutlets=no,patching_rect=[float(a) for a in rect],**k)
    if no: b["outlettype"]=out
    return {"box":b}
def line(a,i,b,j): return {"patchline":{"source":[a,i],"destination":[b,j]}}
def patch(f):
    name=f['name']; asc=unicodedata.normalize('NFD',name).encode('ascii','ignore').decode(); long=("Evil " if EVIL else "Sandia ")+asc
    png=io.BytesIO(); art(name).quantize(256,dither=Image.FLOYDSTEINBERG).save(png,'PNG',optimize=True); png=png.getvalue()
    gb=[box(f"obj-{i}","newobj",0,1,[40+70*i,20,30,22],[""],text=f"in {i}") for i in(1,2,3,4)]+[box("obj-5","codebox",4,2,[40,60,700,480],["",""],code=genexpr(build(f)),fontname="Arial",fontsize=12.0),box("obj-6","newobj",1,0,[40,560,35,22],text="out 1"),box("obj-7","newobj",1,0,[140,560,35,22],text="out 2")]
    gen={"fileversion":1,"appversion":APP,"classnamespace":"dsp.gen","rect":[80.0,100.0,800.0,640.0],"bglocked":0,"openinpresentation":0,"default_fontsize":12.0,"default_fontface":0,"default_fontname":"Arial","gridonopen":1,"gridsize":[15.0,15.0],"gridsnaponopen":1,"objectsnaponopen":1,"statusbarvisible":2,"toolbarvisible":1,"boxes":gb,"lines":[line(f"obj-{i}",0,"obj-5",i-1) for i in(1,2,3,4)]+[line("obj-5",0,"obj-6",0),line("obj-5",1,"obj-7",0)]}
    kr=lambda r:[float(KC[0]-r),float(KC[1]-r),2.0*r,2.0*r]
    dial=dict(size=100.0,floatoutput=1,degrees=270,vtracking=1,parameter_enable=0,bgcolor=[0,0,0,0.0],presentation=1)
    B=[ # first box is frontmost
     box("obj-knob","dial",1,1,[300,60,80,80],["float"],mode=0,thickness=60.0,needlecolor=[1,1,1,1.0],outlinecolor=[0.32,0.33,0.34,1.0],presentation_rect=kr(KR),annotation=f["desc"],varname="Knob",**dial),
     box("obj-needle","dial",1,1,[400,60,50,50],["float"],mode=4,thickness=60.0,needlecolor=[1,1,1,1.0],outlinecolor=[0,0,0,0.0],presentation_rect=kr(24),ignoreclick=1,**dial),
     box("obj-val","live.numbox",1,2,[300,170,50,15],["","float"],parameter_enable=1,appearance=0,textjustification=1,presentation=1,presentation_rect=[78.0,143.5,44.0,15.0],annotation=f["desc"],varname=long,
         activebgcolor=[0,0,0,0.0],activetextcolor=[1,1,1,1.0],textcolor=[1,1,1,1.0],bordercolor=[0,0,0,0.0],focusbordercolor=[1,1,1,0.5],
         saved_attribute_attributes={"valueof":{"parameter_initial":[0],"parameter_initial_enable":1,"parameter_longname":long,"parameter_mmin":0.0,"parameter_mmax":100.0,"parameter_modmode":0,"parameter_shortname":asc,"parameter_type":0,"parameter_unitstyle":5}}),
     box("obj-set","message",2,1,[380,170,50,22],[""],text="set $1"),
     box("obj-div","newobj",2,1,[300,200,50,22],["float"],text="/ 100."),
     box("obj-sig","newobj",1,1,[300,230,40,22],["signal"],text="sig~"),
     box("obj-pha","newobj",2,1,[380,230,130,22],["signal"],text="phasor~ 1n @lock 1"),
     box("obj-in","newobj",2,2,[60,200,55,22],["signal","signal"],text="plugin~"),
     box("obj-gen","newobj",4,2,[60,280,340,22],["signal","signal"],text="gen~",patcher=gen),
     box("obj-out","newobj",2,2,[60,320,60,22],["signal","signal"],text="plugout~"),
     box("obj-img","fpic",1,1,[560,40,W,HH],["jit_matrix"],autofit=1,embed=1,forceaspect=1,ignoreclick=1,background=1,data=[len(png),"png",b64max(png)],presentation=1,presentation_rect=[0.0,0.0,float(W),float(HH)]),
    ]
    L=[line("obj-knob",0,"obj-val",0),line("obj-val",0,"obj-set",0),line("obj-set",0,"obj-knob",0),line("obj-set",0,"obj-needle",0),line("obj-val",0,"obj-div",0),line("obj-div",0,"obj-sig",0),line("obj-in",0,"obj-gen",0),line("obj-in",1,"obj-gen",1),line("obj-sig",0,"obj-gen",2),line("obj-pha",0,"obj-gen",3),line("obj-gen",0,"obj-out",0),line("obj-gen",1,"obj-out",1)]
    P={"fileversion":1,"appversion":APP,"classnamespace":"box","rect":[80.0,100.0,820.0,460.0],"openrect":[0.0,0.0,float(W),169.0],"bglocked":0,"openinpresentation":1,"default_fontsize":10.0,"default_fontface":0,"default_fontname":"Arial Bold","gridonopen":1,"gridsize":[8.0,8.0],"gridsnaponopen":1,"objectsnaponopen":1,"statusbarvisible":2,"toolbarvisible":1,"boxanimatetime":200,"enablehscroll":0,"enablevscroll":0,"devicewidth":float(W),"description":f["desc"],"digest":"Sandia Pack - "+f["desc"],"tags":"sandia","style":"","subpatcher_template":"","boxes":B,"lines":L,
     "parameters":{"obj-val":[long,asc,0],"parameterbanks":{"0":{"index":0,"name":"","parameters":[long]+["-"]*7}}},"dependency_cache":[],"latency":0,
     "project":{"version":1,"creationdate":3590052493,"modificationdate":3590052493,"viewrect":[0.0,0.0,300.0,500.0],"autoorganize":1,"hideprojectwindow":1,"showdependencies":1,"autolocalize":0,"contents":{"patchers":{}},"layout":{},"searchpath":{},"detailsvisible":0,"amxdtype":1633771873,"readonly":0,"devpathtype":0,"devpath":".","sortmode":0,"viewmode":0},"autosave":0}
    assert unb64(B[-1]["box"]["data"][2],len(png))==png
    return {"patcher":P}
def amxd(j):
    b=json.dumps(j,indent="\t",ensure_ascii=False).encode()+b"\n\0"
    return b"ampf"+struct.pack("<I",4)+b"aaaa"+b"meta"+struct.pack("<II",4,0)+b"ptch"+struct.pack("<I",len(b))+b
