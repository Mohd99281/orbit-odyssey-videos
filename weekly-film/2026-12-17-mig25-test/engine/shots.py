from eng import *
from multiprocessing import Pool
DL="Declassified U.S. intelligence photo, 1976 · Ford Presidential Library"; DD="Declassified U.S. document, 1976 · Ford Presidential Library"; MU="MiG-25, museum photo"
def ph(k,a,b,tg=None,bg=None,sh=0,by=.83,bs=150,col=(255,255,255),cloudy=0):
    def f(t,s,n,D):
        o=pan(im(k),a,b,t,sh,n)
        if cloudy: o=cloud(o,1,n*6,cloudy)
        if tg: o=tag(o,s,D,tg)
        if bg: o=big(o,s,bg,by,bs,col,.12)
        return o
    return f
def dc(k,a,b,hl=(),tg=None,bg=None,rot=-1.2,by=.83):
    def f(t,s,n,D):
        o=docv(k,a,b,t,s,hl,rot)
        if tg: o=tag(o,s,D,tg)
        if bg: o=big(o,s,bg,by,130,(255,255,255),.3)
        return o
    return f
def fly(bg,jet,p0,p1,ba=(.5,.5,1.12),bb=(.56,.5,1.18),c0=.5,c1=.5,rn=0,bgt=None,sp=26,sh=2.5,dk=1.,gap=None,rotw=1.2,by=.85,bs=150,rec=True,fade=0):
    def f(t,s,n,D):
        o=pan(im(bg),ba,bb,t,sh,n)
        if c0: o=cloud(o,0,n*sp*.35,c0,135)
        e=lp(t,ez(t),.6); x,y,z,r_=[lp(a,b,e) for a,b in zip(p0,p1)]
        o=sprite(o,cut(jet),x+5*math.sin(n*.11),y+9*math.sin(n*.07)+2*math.sin(n*1.7),z,r_+rotw*math.sin(n*.05),dk,al=1-fade*ez(t))
        if c1: o=cloud(o,1,n*sp*1.6+700,c1,150,0)
        if rn: o=rain(o,n,rn)
        if rec: o=recon(o)
        if bgt: o=big(o,s,bgt,by,bs,(255,255,255),.1)
        return o
    return f
@functools.lru_cache(4)
def gtex(kind):
    r=np.random.default_rng(1 if kind=="g" else 2); a=r.random((300,3840)).astype(np.float32); a=cv2.GaussianBlur(a,(0,0),3 if kind=="g" else 1.5); a=cv2.blur(np.hstack([a,a,a]),(61 if kind=="g" else 161,1))[:,3840:7680]; a=(a-a.mean())/a.std()
    c=np.array([38,62,60]) if kind=="g" else np.array([74,72,70]); d=13 if kind=="g" else 5; o=np.clip(c+a[...,None]*d,0,255).astype(np.uint8); return np.hstack([o,o[:,:W]])
def ground(kind,sp,p0,p1,slow=0,sky="st3",sh=7,dirt=0,bgt=None,chute=False):
    def f(t,s,n,D):
        o=pan(im(sky),(.5,.3,1.4),(.56,.3,1.4),t,sh*.5,n); hz=560; tx=gtex(kind); v=lp(1,1-slow,t); off=n*sp*lp(1,v,.5); vv=((np.arange(H-hz)+.5)/(H-hz)).astype(np.float32)[:,None]; sc=.75+1.1*vv
        mx=((np.arange(W,dtype=np.float32)[None]-W/2)/sc*.9+off*.9+W)%3840; my=np.repeat(297*vv**.6,W,1); o[hz:]=cv2.remap(tx,mx,my,cv2.INTER_LINEAR)
        g=np.linspace(.55,1.0,H-hz)[:,None,None]; o[hz:]=(o[hz:]*g).astype(np.uint8)
        if kind=="r":
            for k in range(6):
                x=int((k*620-off*1.15)%3720-620); cv2.fillConvexPoly(o,np.int32([[x,800],[x+330,800],[x+350,822],[x-10,822]]),(150,155,158),cv2.LINE_AA)
        o[hz-30:hz+30]=cv2.blur(o[hz-30:hz+30],(1,41))
        x,y,z,r_=[lp(a,b,t) for a,b in zip(p0,p1)]; y+=sh*.8*math.sin(n*2.2)+sh*.5*math.sin(n*3.3)
        sd=np.zeros((H,W),np.uint8); cv2.ellipse(sd,(int(x),int(y+165*z/.6)),(int(620*z/.6),34),0,0,360,170,-1); sd=cv2.GaussianBlur(sd,(0,0),22); o=cv2.multiply(o,cv2.merge([cv2.bitwise_not(sd)]*3),scale=1/255)
        if chute:
            u=eo((s-.35)/.5); X=int(x-620*z/.6-420*u); Y=int(y-50); 
            if u>0:
                for q in(-1,-.5,0,.5,1): cv2.line(o,(int(x-520*z/.6),int(y-30)),(X+20,int(Y+q*95*u)),(150,155,160),2,cv2.LINE_AA)
                cv2.ellipse(o,(X,Y),(int(70*u),int(112*u)),0,90,270,(168,176,182),-1,cv2.LINE_AA); cv2.ellipse(o,(X,Y),(int(22*u),int(112*u)),0,0,360,(120,128,134),-1,cv2.LINE_AA)
        base=o.copy(); o=sprite(o,cut("jetAg"),x,y,z,-r_,.92)
        yc=y+118*z/.6; m=np.clip((np.arange(H)-yc)/(26 if kind=="g" else 60),0,1 if kind=="g" else .55)[:,None,None].astype(np.float32); Y0=int(yc); o[Y0:]=(o[Y0:]*(1-m[Y0:])+base[Y0:]*m[Y0:]).astype(np.uint8)
        if kind=="r" and sh>=8:
            q=np.zeros_like(o); cv2.ellipse(q,(int(x-330*z/.6),int(y+130*z/.6)),(int(330*z/.6),34),0,0,360,(120,122,124),-1); o=cv2.add(o,cv2.GaussianBlur(q,(0,0),34))
        amt=dirt if kind=="g" else (.55 if sh>=8 else 0)
        if amt:
            N_=cl(2)[:, :]; k=int(n*46)%3000; nt=cv2.resize(N_[200:900,k:k+W],(W,H)).astype(np.float32)/255; k2=int(n*71)%3000; nt=.55*nt+.6*cv2.resize(cl(1)[0:500,k2:k2+1100],(W,H)).astype(np.float32)/255
            q=z/.6; bx,by=x-330*q,y+95*q; dx=(bx+60*q-xx)/(820*q); ht=(34+250*np.clip(dx,0,1.6)**.7)*q*(.6+.5*amt)
            m=np.clip(dx*6+.6,0,1)*np.exp(-np.abs((yy-(by-ht*.35))/ht)**2.2)*np.clip(1.9-dx,0,1)
            fx_=x+185*q; d2=(fx_+20-xx)/(230*q); h2=(16+60*np.clip(d2,0,1)**.8)*q; m2=np.clip(d2*8+.4,0,1)*np.exp(-np.abs((yy-(y+112*q-h2*.3))/h2)**2)*np.clip(1.2-d2,0,1)
            A=np.clip((m+m2*.8)*(.35+1.25*nt)*1.25*amt*(.45+.55*v),0,.97)[...,None]; c=np.array([50,66,80],np.float32) if kind=="g" else np.array([132,134,136],np.float32)
            o=(o*(1-A)+c*(.75+.5*nt[...,None])*A).astype(np.uint8)
            if kind=="g":
                r=np.random.default_rng(n)
                for _ in range(int(60*dirt*v)):
                    p=r.random(); X=bx-p*760*q+r.normal(0,30); Y=by+20*q-abs(r.normal(0,1))*(30+200*p)*q; s_=int(r.integers(2,7)); cv2.ellipse(o,(int(X),int(Y)),(s_*2,s_),int(r.integers(0,180)),0,360,(24,32,38),-1,cv2.LINE_AA)
        if sp>30: o[hz:]=cv2.blur(o[hz:],(5,1))
        o=recon(o)
        if bgt: o=big(o,s,bgt,.16,140)
        return o
    return f
def gm(p0,p1,sec=None,tx=None):
    def f(t,s,n,D):
        o=gauge(lp(p0,p1,t),s,n)
        if tx: o=big(o,s,tx,.88,110,(255,255,255),.1)
        return o
    return f
def rd(bl,van=None,tx=None,s0=0):
    def f(t,s,n,D):
        o=radar(s+s0,n,bl,None if van is None else van+s0)
        if tx: o=big(o,s,tx[0],.9,110,(255,255,255),tx[1])
        return o
    return f
def mapp(v0,v1,p0=None,p1=None,pl=(),C=None,tg=None,head=True,circ=None):
    def f(t,s,n,D):
        o,pj=vmap(v0,v1,t)
        if circ: x,y=pj(*circ[:2]); 
        if circ:
            for q in range(3): r_=((s*.35+q/3)%1); cv2.circle(o,(int(x),int(y)),int(40+r_*circ[2]),tuple(int(c*(1-r_)) for c in (190,230,150)),3,cv2.LINE_AA)
        if p1 is not None: o=route(o,pj,RC if C is None else C,0,lp(p0,p1,lp(t,ez(t),.4)),s,head=head)
        for (lo,la,tx,ts,dx,dy) in pl: 
            if s>ts: o=place(o,pj,lo,la,tx,min(1,(s-ts)/.3),dx,dy,42)
        if tg: o=tag(o,s,D,tg)
        return o
    return f
def magnet():
    def f(t,s,n,D):
        o=pan(im("j2"),(.62,.62,1.7),(.6,.6,1.78),t); y=lp(-260,330,eo(min(1,s/max(.5,D-.5))*.8)); 
        if s>D-.5: y=lp(y,470,eo((s-D+.5)/.12))
        c=(960,int(y)); g=o.copy(); cv2.ellipse(g,c,(150,150),0,180,360,(38,40,205),74,cv2.LINE_AA)
        for q in(-150,150): cv2.rectangle(g,(c[0]+q-37,c[1]-2),(c[0]+q+37,c[1]+150),(38,40,205),-1); cv2.rectangle(g,(c[0]+q-37,c[1]+95),(c[0]+q+37,c[1]+175),(205,208,210),-1)
        o=cv2.addWeighted(g,.96,o,.04,0); return tag(o,s,D,"Magnet is an illustration · photo: declassified, Ford Presidential Library")
    return f
def cards(a,b,s1):
    def f(t,s,n,D):
        o=pan(im("h2"),(.5,.5,1.0),(.5,.5,1.05),t); o=(o*.32).astype(np.uint8)
        o=over(o,label(a[0],46,"m",(190,205,215),3),960-label(a[0],46,"m",(190,205,215),3)[1].shape[1]/2,250,1); o=big(o,s,a[1],.39,170)
        if s>s1: L=label(b[0],46,"m",(190,205,215),3); o=over(o,L,960-L[1].shape[1]/2,600,min(1,(s-s1)/.2)); o=big(o,s,b[1],.72,170,(255,120,105),s1+.1)
        if s>9.4: o=big((o*.16).astype(np.uint8),s,"NEVER PAID",.5,230,(255,255,255),9.4)
        return o
    return f
def quote(lines,bg,a,b):
    def f(t,s,n,D):
        o=pan(im(bg),a,b,t); o=cloud(o,1,n*8,.35); o=(o*.55).astype(np.uint8)
        for j,l in enumerate(lines): L=label(l,84,"m",(255,255,255)); o=over(o,L,960-L[1].shape[1]/2,400+j*120,min(1,max(0,s-j*.5)/.4))
        return o
    return f
def fade(g,a=0,b=0):
    def f(t,s,n,D):
        o=g(t,s,n,D); k=1.
        if a: k=min(k,s/a)
        if b: k=min(k,(D-s)/b)
        return (o*max(0,min(1,k))).astype(np.uint8) if k<1 else o
    return f
CHU=(133.87,44.16); HAK=(140.82,41.77); CTS=(141.67,42.79); HYA=(140.41,36.18)
S={
"A1":[(1,fly("st1","jetA",(760,600,.74,-4),(1010,520,.80,-2),bgt="30 SECONDS OF FUEL",c1=.6,sp=34,sh=4,rec=False))],
"A2":[(1,gm(.055,.035)),(1.1,ground("r",75,(900,540,.50,1),(1010,640,.56,-1),sh=5))],
"A3":[(1,ph("krem2",(.5,.45,1.15),(.52,.45,1.05))),(1.1,ph("id",(.225,.68,3.3),(.235,.655,2.7),"His military ID · CIA Museum"))],
"A4":[(1,ph("foxB",(.62,.45,1.25),(.5,.45,1.05),None,"THE MOST FEARED JET ON EARTH",bs=100))],
"A5":[(1.1,ground("g",58,(820,640,.62,-6),(1010,665,.66,-5),slow=.3,sh=13,dirt=1)),(1,ph("h1",(.3,.5,1.05),(.55,.5,1.05),DL)),(.8,ph("h3",(.4,.5,1.25),(.5,.5,1.1),DL))],
"A6":[(1,dc("cover1",(.5,.75,1.1),(.52,.62,.95),(),DD,rot=-3)),(1,ph("j6",(.5,.5,1.25),(.5,.5,1.02),DL)),(1.2,ph("j1",(.7,.42,1.9),(.6,.45,1.1),DL))],
"B1":[(1.2,mapp((133,44,.5),(133.87,44.16,1.05),pl=[(*CHU,"Chuguyevka air base",.7,24,-40),(131.9,43.12,"Vladivostok",.3,24,-40)])),(1,fade(ph("gar4" if False else "gar1",(.5,.55,1.2),(.5,.55,1.0),"Abandoned Soviet garrison (illustration)")))],
"B2":[(1,ph("id",(.5,.5,1.0),(.4,.55,1.25),"Viktor Belenko's military ID · CIA Museum")),(1,ph("id",(.24,.68,2.5),(.23,.66,2.9),"Viktor Belenko, 29"))],
"B3":[(1,fly("st2","jetA",(700,560,.66,-3),(1040,500,.72,-3),c1=.3,c0=.3)),(1.1,ph("knee",(.55,.5,1.05),(.42,.62,1.7),"His knee-pad flight notes · CIA Museum"))],
"B4":[(1,ph("id",(.22,.66,3.4),(.225,.655,3.8)))],
"B5":[(1,ph("gar3",(.5,.5,1.25),(.5,.5,1.02),"Abandoned Soviet garrison (illustration)")),(1,ph("gar2",(.6,.5,1.02),(.4,.5,1.15),"Abandoned Soviet garrison (illustration)"))],
"B6":[(1,dc("slide_bel",(.5,.5,1.25),(.5,.42,.98),(),DD,rot=-.8)),(1,dc("slide_bel",(.46,.3,.72),(.46,.3,.64),[(.17,.262,.80,.325,.4,.9)],DD,rot=-.8))],
"B7":[(1,dc("slide_bel",(.5,.78,.8),(.5,.78,.68),[(.2,.715,.85,.835,.5,1.2)],DD,rot=-.8))],
"C1":[(1,ph("foxE",(.35,.4,1.5),(.4,.4,1.2),MU))],
"C2":[(1,ph("foxF",(.42,.5,1.15),(.42,.5,1.4),MU))],
"C3":[(1,ph("dish",(.5,.5,1.1),(.5,.45,1.3))),(1,rd([(-.75,.5,.9,-.6,"m"),(-.8,.8,-.1,.2,"j")],s0=1)),(1.1,fly("cloudA","jetE",(1250,640,.62,0),(760,440,.5,0),(.5,.4,1.2),(.45,.4,1.25),c0=.25,c1=.3,bgt="MACH 3.2",by=.85))],
"C4":[(1,ph("foxI",(.5,.55,1.25),(.45,.5,1.6),MU)),(1.1,ph("inlet",(.5,.5,1.3),(.5,.62,1.7),"MiG-25 air intake, real photo")),(.9,ph("foxC",(.35,.45,1.5),(.5,.5,1.2),MU))],
"C5":[(1,ph("f15A",(.45,.5,1.3),(.5,.5,1.05),"F-15 Eagle · U.S. Air Force","F-15"))],
"C6":[(1,ph("foxB",(.75,.45,2.0),(.68,.45,1.7),MU))],
"C7":[(1,ph("moscow",(.5,.35,1.7),(.5,.45,1.3),"A calendar from Moscow, 1976"))],
"D1":[(1,mapp((134.5,43.9,.95),(134.8,43.8,.9),0,.1,[(*CHU,"Chuguyevka  12:50",.2,24,-44)])),(1.1,fly("st2","jetA",(620,660,.62,-9),(1080,470,.7,-12),c0=.3,c1=.3))],
"D2":[(1,fly("st1","jetA",(820,380,.64,2),(1060,700,.60,16),c0=.4,c1=.6,sp=34))],
"D3":[(.8,fly("st1","jetA",(860,420,.62,14),(1040,640,.6,14),c0=.8,c1=1.2,sp=42)),(1.2,fly("seaC","jetA",(760,690,.6,3),(1030,740,.62,-1),(.45,.56,1.25),(.6,.56,1.28),c0=0,c1=.12,rn=90,sp=60,sh=4,bgt="100 FEET",by=.2))],
"D4":[(1,gm(.74,.42))],
"D5":[(1,mapp((138.2,43.2,.62),(138.6,43,.66),.1,.42,[(*CHU,"Chuguyevka",0,24,-44),(*CTS,"Chitose military base",1.2,26,-44)],tg="Approximate route")),(1,mapp((139.6,42.8,.95),(140.2,42.7,1.1),.42,.62,[(*CTS,"Chitose",0,26,-44)],tg="Approximate route"))],
"D6":[(1,rd([(-.6,-.2,-.1,.05,"m"),(.7,-.5,.2,-.1,"j")],s0=2)),(1,ph("f4A",(.55,.5,1.05),(.5,.5,1.3),"F-4 Phantom of Japan's 302 Squadron (later photo)",sh=2))],
"D7":[(1,rd([(-.2,.02,.1,.2,"m"),(.45,-.3,.1,0,"j")],van=.5,s0=3))],
"D8":[(1,ph("st3",(.5,.35,1.2),(.6,.35,1.5),None,sh=2,cloudy=.9)),(1,rd([(.45,-.3,-.2,.2,"j"),(.55,-.2,-.1,.3,"j")],s0=1)),(1,ph("radarA",(.7,.45,1.2),(.72,.5,1.5)))],
"D9":[(1,fly("st3","jetA",(820,560,.5,-1),(1010,540,.46,1),(.5,.35,1.3),(.6,.35,1.4),c0=1.1,c1=1.3,sp=30)),(1,mapp((140.6,42.4,1.0),(140.5,42.1,1.15),.62,.86,[(*CTS,"Chitose",0,26,-44)],tg="Approximate route"))],
"D10":[(1,gm(.14,.05))],
"D11":[(1,None)],
"D12":[(1,mapp((140.7,42.0,1.0),(140.8,41.85,1.7),.9,1.,[(*HAK,"Hakodate civilian airport",.9,30,-50)],tg="Approximate route"))],
"E1":[(1,fly("st3","jetA",(700,480,.52,8),(1150,560,.62,4),(.5,.35,1.3),(.62,.35,1.35),c0=.4,c1=.5)),(1,ph("b727",(.5,.6,1.5),(.45,.5,1.15),"Boeing 727, archive photo")),(.7,fly("st3","jetA",(1500,440,1.5,-6),(300,520,1.9,-10),(.5,.35,1.3),(.7,.35,1.3),c0=.5,c1=.7,sp=80,sh=10))],
"E2":[(1,ground("r",80,(820,440,.5,2),(980,630,.56,-2),sh=5))],
"E3":[(.7,ph("rw1",(.45,.5,1.1),(.5,.5,1.35),"Aircraft landing gear, real photo",sh=12)),(1.2,ground("r",85,(1180,645,.6,-4),(1240,655,.62,-5),sh=10,chute=True)),(.7,ph("rw1",(.45,.5,1.9),(.42,.5,2.4),None,sh=26))],
"E4":[(1,ground("r",60,(900,655,.62,-6),(1060,662,.66,-7),slow=.2,sh=10,bgt="OUT OF RUNWAY"))],
"E5":[(1,ground("g",55,(760,655,.64,-8),(980,668,.68,-7),slow=.5,sh=16,dirt=1)),(1,ground("g",30,(960,668,.72,-7),(1010,672,.74,-7),slow=1,sh=9,dirt=.7))],
"E6":[(1,gm(.04,.012,tx="30 SECONDS LEFT"))],
"E7":[(1,ph("h2",(.25,.5,1.04),(.75,.5,1.04),DL)),(1,ph("h1",(.8,.5,1.04),(.35,.5,1.04),DL)),(.9,ph("h4",(.3,.5,1.04),(.7,.5,1.04),DL))],
"E8":[(1,ph("h2",(.1,.75,2.1),(.16,.72,1.8),DL)),(1,ph("h1",(.72,.45,1.9),(.74,.45,1.5),DL)),(.6,ph("h3",(.5,.5,1.2),(.5,.5,1.6),None,sh=8))],
"E9":[(1,ph("id",(.22,.68,2.0),(.225,.66,2.7),"Viktor Belenko · CIA Museum"))],
"F1":[(1,ph("hako",(.5,.5,1.25),(.55,.45,1.05),"Hakodate"))],
"F2":[(1,mapp((136,44,.42),(140.2,42.2,.8),pl=[(*HAK,"Hakodate",.1,30,-50),(133.87,44.16,"USSR",.4,30,-50)],circ=(*HAK,420))),(1,ph("h4",(.2,.5,1.04),(.6,.5,1.04),DL)),(1,ph("f4B",(.35,.5,1.3),(.5,.5,1.05),"Japanese F-4 Phantom (later photo)"))],
"F3":[(1,ph("krem2",(.35,.45,1.4),(.55,.45,1.2),"Moscow"))],
"F4":[(1,ph("wh",(.5,.55,1.6),(.5,.58,1.15),"The White House"))],
"F5":[(1,dc("tg",(.5,.5,1.25),(.45,.6,.95),(),DD,rot=-2.2))],
"F6":[(1,dc("tg",(.42,.66,.8),(.42,.68,.72),[(.5,.64,.755,.675,.5,1.)],DD,rot=-2.2)),(1.1,dc("memo",(.47,.465,.78),(.47,.475,.72),[(.45,.459,.755,.4745,.2,.8),(.16,.4765,.78,.4915,1.1,1.0),(.16,.493,.36,.5085,2.0,.5)],DD))],
"F7":[(1,dc("memo",(.48,.54,.85),(.48,.545,.76),[(.12,.5275,.84,.5425,.4,1.)],DD)),(1,dc("memo",(.55,.565,.66),(.6,.568,.56),[(.46,.5615,.822,.577,.7,1.)],DD))],
"F8":[(1,ph("id",(.32,.45,1.5),(.25,.6,2.1)))],
"F9":[(1,ph("ford",(.5,.45,1.25),(.5,.42,1.05),"President Gerald Ford · U.S. National Archives")),(.8,fly("cloudA","jetA",(0,0,0.01,0),(0,0,.01,0),(.4,.35,1.1),(.55,.35,1.25),c0=.3,c1=.3,rec=False))],
"F10":[(1,ph("j5",(.5,.5,1.35),(.5,.5,1.02),DL))],
"G1":[(1,None)],
"G2":[(1,ph("c5C",(.4,.5,1.3),(.5,.5,1.05),"Lockheed C-5 Galaxy · U.S. Air Force")),(1.2,dc("slide_air",(.6,.5,1.15),(.72,.5,.8),[],DD,rot=-.6))],
"G3":[(1,ph("j4",(.5,.5,1.02),(.5,.35,1.45),DL)),(1,ph("j5",(.3,.4,2.0),(.45,.35,1.5),DL)),(1,ph("j1",(.75,.35,2.0),(.55,.5,1.05),DL))],
"G4":[(1,ph("panel",(.5,.5,1.0),(.5,.3,1.0),DL)),(1,ph("j6",(.2,.45,1.9),(.6,.4,1.4),DL))],
"G5":[(1,magnet())],
"G6":[(1,ph("inlet",(.5,.4,1.6),(.5,.4,1.8),None,"STEEL",by=.5,bs=330))],
"G7":[(1,dc("d_steel",(.48,.49,.85),(.45,.48,.74),[(.1,.4465,.58,.4635,.3,.8),(.145,.477,.71,.4935,1.2,.7),(.145,.506,.785,.5225,1.9,.8)],DD)),(1,ph("j3",(.3,.5,1.2),(.65,.45,1.3),DL))],
"G8":[(1.2,dc("slide_rough",(.5,.5,1.2),(.36,.42,.72),[],DD,rot=-.6)),(1,dc("slide_rough",(.22,.45,.6),(.2,.4,.5),[],DD,rot=-.6))],
"G9":[(1,ph("j6",(.16,.5,2.2),(.2,.45,1.7),DL)),(1.5,dc("d_sum",(.5,.55,.86),(.5,.556,.76),[(.15,.5565,.84,.571,.9,1.8)],DD))],
"G10":[(1,ph("tubeC",(.5,.5,1.35),(.4,.5,1.1),"Vacuum tubes")),(1,ph("tubeA",(.6,.45,1.1),(.65,.4,1.5),"A vacuum tube")),(1.1,dc("d_sum",(.48,.475,.9),(.48,.475,.8),[(.36,.455,.82,.4695,.3,.8),(.15,.4705,.64,.485,1.1,.7)],DD))],
"G11":[(1,fly("cloudA","jetE",(1200,620,.66,0),(800,430,.56,0),(.5,.4,1.2),(.45,.4,1.25),c0=.25,c1=.35,sp=50)),(1,dc("d_fast",(.45,.46,.7),(.43,.48,.58),[(.18,.4835,.66,.501,.6,.9)],DD)),(.9,ph("panel",(.45,.25,1.1),(.5,.22,1.7),"The real autopilot speed dial of jet 31 · Ford Presidential Library"))],
"G12":[(1,ph("foxC",(.6,.5,1.1),(.4,.45,1.4),MU)),(1.2,fly("st2","jetE",(1300,760,.6,-12),(760,330,.42,-14),(.5,.6,1.15),(.45,.5,1.2),c0=.25,c1=.25,sp=44))],
"G13":[(1,dc("d_sum",(.5,.48,.95),(.42,.505,.66),[(.48,.4995,.775,.5145,.9,.5),(.15,.5145,.58,.5295,1.5,1.2)],DD))],
"H1":[(1,ph("foxE",(.5,.5,1.1),(.35,.35,1.5),MU))],
"H2":[(1,fly("st2","jetA",(720,560,.8,-2),(1020,520,.86,-2),c0=.3,c1=.35,sp=50)),(1.3,dc("d_pow",(.45,.375,.85),(.45,.378,.74),[(.09,.3685,.78,.3845,.8,1.5)],DD))],
"H3":[(1,ph("j2",(.6,.5,1.05),(.4,.5,1.3),DL)),(1,ph("foxA",(.75,.5,1.5),(.5,.5,1.05),MU))],
"H4":[(1,fly("st1","jetE",(1080,620,.6,0),(940,500,.62,0),c0=.5,c1=.8,sp=20,fade=.0))],
"I1":[(1,ph("krem2",(.6,.45,1.2),(.45,.45,1.3),"Moscow")),(1,ph("j3",(.6,.5,1.3),(.45,.5,1.05),DL))],
"I2":[(1,ph("crateC",(.5,.5,1.05),(.5,.4,1.3),"Wooden crates (illustration)")),(1,ph("ship",(.5,.5,1.05),(.6,.55,1.35),"Cargo ship (illustration)"))],
"I3":[(1,cards(("JAPAN'S BILL","$40,000"),("MOSCOW'S BILL","MILLIONS"),5.2))],
"I4":[(1,ph("whf",(.5,.5,1.2),(.6,.5,1.05))),(1,ph("id",(.4,.5,1.15),(.28,.6,1.9),"Viktor Belenko · CIA Museum"))],
"I5":[(1,quote(["“I just changed my flight plans","slightly in the air.”"],"cloudA",(.5,.4,1.2),(.55,.4,1.3)))],
"I6":[(1,fade(ph("id",(.23,.66,2.5),(.23,.66,2.85),"Viktor Belenko, 1947 - 2023"),0,.8))],
"J1":[(1,fade(mapp((138,42,.55),(140.6,41.5,.62),0,1,[(*HAK,"Hakodate",.2,30,-50)],circ=(*HAK,700),tg="Approximate route"),.4))],
"J2":[(1,ph("f15C",(.5,.5,1.25),(.55,.45,1.05),"F-15 Eagle · U.S. Air Force")),(1,ph("f15B",(.5,.55,1.1),(.5,.5,1.25),"F-15 Eagle · U.S. Air Force"))],
"J3":[(1,fly("st1","jetE",(1060,580,.64,0),(900,480,.58,0),c0=.5,c1=.9,sp=16,fade=.95,rec=False))],
"J4":[(1,fly("seaC","jetA",(560,700,.5,0),(1000,640,.6,-3),(.45,.56,1.25),(.6,.56,1.3),c0=0,c1=.15,rn=60,sp=50,rec=False)),(1.4,None)],
}
def gapshot(t,s,n,D):
    o=pan(im("hako"),(.5,.5,1.5),(.55,.45,1.1),t,2,n); a=lp(2.6,.15,ez(t*1.25)); o=cloud(o,0,n*14,a,150); o=cloud(o,1,n*30,a*.8,165); return tag(o,s,D,"Hakodate (later photo)")
def subs(t,s,n,D):
    o=pan(im("j4"),(.5,.5,1.3),(.5,.45,1.05),t); u=eo((s-1.7)/.25)
    if s>1.7:
        g=o.copy(); w=int(250*u)+1; cv2.rectangle(g,(960-w,860),(960+w,970),(40,40,215),-1,cv2.LINE_AA); o=cv2.addWeighted(g,.95,o,.05,0); o=over(o,label(WORD,56,"b",(255,255,255),3,False),960-label(WORD,56,"b",(255,255,255),3,False)[1].shape[1]/2,852,u)
    return o
import os; WORD=os.environ.get("WORD","SUBSCRIBE")
def last(t,s,n,D): return fade(fly("st1","jetA",(700,600,.70,-4),(1000,530,.79,-2),c1=.6,sp=34,sh=3,rec=False),0,1.1)(t,s,n,D)
S["D11"]=[(1,gapshot)]; S["G1"]=[(1,subs)]; S["J4"][1]=(1.4,last)
TL=json.load(open("tl.json")); OUT=[]; fr=0
for q in TL:
    a=round(q["t0"]*FPS); b=round((q["t0"]+q["dur"]+q["gap"])*FPS); L=S[q["id"]]; w=sum(x[0] for x in L); c=a
    for j,(k,g) in enumerate(L):
        e=b if j==len(L)-1 else a+round((b-a)*sum(x[0] for x in L[:j+1])/w); OUT.append((f"{q['id']}_{j}",c,e,g)); c=e
def one(ix):
    nm,a,b,g=OUT[ix]; D=(b-a)/FPS; p=subprocess.Popen(["ffmpeg","-v","error","-y","-f","rawvideo","-pix_fmt","bgr24","-s",f"{W}x{H}","-r",str(FPS),"-i","-","-c:v","libx264","-preset","veryfast","-crf","14","-pix_fmt","yuv420p",f"seg/{nm}.mp4"],stdin=subprocess.PIPE)
    for k in range(b-a):
        f=g(k/max(1,b-a-1),k/FPS,a+k,D); f=post(f,a+k)
        p.stdin.write(f.tobytes())
    p.stdin.close(); p.wait(); return nm
if __name__=="__main__":
    import sys
    if sys.argv[1]=="still":
        fs=[]
        for nm,a,b,g in OUT:
            if len(sys.argv)>2 and not any(nm.startswith(x) for x in sys.argv[2:]): continue
            D=(b-a)/FPS
            for u in ((.12,.8) if len(sys.argv)>2 else (.55,)):
                k=int((b-a)*u); f=cv2.resize(post(g(k/max(1,b-a-1),k/FPS,a+k,D),a+k),(480,270),interpolation=cv2.INTER_AREA); cv2.putText(f,f"{nm} {D:.1f}s",(6,16),0,.45,(0,255,255),1,cv2.LINE_AA); fs.append(f)
        while len(fs)%5: fs.append(np.zeros_like(fs[0]))
        per=40
        for i in range(0,len(fs),per): P=fs[i:i+per]; cv2.imwrite(f"st_{i//per}.jpg",np.vstack([np.hstack(P[j:j+5]) for j in range(0,len(P),5)]))
        print(len(OUT),"shots",OUT[-1][2]/FPS)
    else:
        os.makedirs("seg",exist_ok=True); ix=[i for i,o in enumerate(OUT) if sys.argv[1]=="all" or any(o[0].startswith(x) for x in sys.argv[1:])]
        with Pool(2) as P:
            for nm in P.imap_unordered(one,ix): print(nm,end=" ",flush=True)
