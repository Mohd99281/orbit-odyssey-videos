import numpy as np,json,soundfile as sf,os,sys
from scipy.signal import butter,sosfilt,resample_poly
SR=48000; TL=json.load(open("tl.json")); T=TL[-1]["t0"]+TL[-1]["dur"]+TL[-1]["gap"]+.2; N=int(T*SR); rg=np.random.default_rng(1)
L={q["id"]:(q["t0"],q["t0"]+q["dur"]+q["gap"],q["dur"]) for q in TL}
def bp(x,lo,hi,o=2):
    if lo and hi: s=butter(o,[lo,hi],"bandpass",fs=SR,output="sos")
    elif hi: s=butter(o,hi,"low",fs=SR,output="sos")
    else: s=butter(o,lo,"high",fs=SR,output="sos")
    return sosfilt(s,x)
def nz(d): return rg.normal(0,1,int(d*SR))
amb=np.zeros((N,2)); fx=np.zeros((N,2))
def put(b,x,t,g=1.,pan=0.):
    i=int(t*SR); x=np.asarray(x); 
    if i<0: x=x[-i:]; i=0
    n=min(len(x),N-i); 
    if n<=0: return
    b[i:i+n,0]+=x[:n]*g*np.sqrt((1-pan)/2)*1.4142; b[i:i+n,1]+=x[:n]*g*np.sqrt((1+pan)/2)*1.4142
def env(n,a,r):
    e=np.ones(n); a=int(a*SR); r=int(r*SR); e[:a]=np.linspace(0,1,a); e[-r:]*=np.linspace(1,0,r); return e
def bed(ids,fn,g,a=.5,r=.8,ext=.4):
    for p in ids:
        x0,x1=(L[p[0]][0],L[p[1]][1]) if isinstance(p,tuple) else L[p][:2]
        d=x1-x0+ext
        for c in(-.6,.6): x=fn(d); put(amb,x*env(len(x),min(a,d/3),min(r,d/3)),max(0,x0-.1),g,c)
def nrm(x): return x/(np.abs(x).max()+1e-9)
def jet(d):
    t=np.arange(int(d*SR))/SR; x=bp(nz(d),40,420)*1.0+bp(nz(d),900,3800)*.18; x=x/x.std()*.14; w=.02*np.sin(2*np.pi*(1180+14*np.sin(t*1.1))*t)+.012*np.sin(2*np.pi*2350*t); return x*(1+.15*np.sin(t*2.3))+w
def wind(d): t=np.arange(int(d*SR))/SR; x=bp(nz(d),180,900); return x/x.std()*.1*(1+.5*np.sin(t*.9+1)+.2*np.sin(t*2.7))
def sea(d): t=np.arange(int(d*SR))/SR; x=bp(nz(d),120,2600); return x/x.std()*.1*(.6+.4*np.sin(t*1.3))
def room(d): t=np.arange(int(d*SR))/SR; x=bp(nz(d),60,260); return x/x.std()*.05+.012*np.sin(2*np.pi*50*t)+.006*np.sin(2*np.pi*100*t)
def drone(d): 
    t=np.arange(int(d*SR))/SR; return .09*(np.sin(2*np.pi*41*t)+.6*np.sin(2*np.pi*41.6*t)+.35*np.sin(2*np.pi*61.5*t+np.sin(t*.7)))*(1+.25*np.sin(t*.5))
def hum(d): t=np.arange(int(d*SR))/SR; return .03*np.sin(2*np.pi*120*t)+.018*np.sin(2*np.pi*240*t)+bp(nz(d),2000,5000)*.006
def boom(g=1): t=np.arange(int(2.4*SR))/SR; return g*(np.sin(2*np.pi*(34*t+22*(1-np.exp(-t*9))/9*2))*np.exp(-t*2.3)+nrm(bp(nz(2.4),30,160))*.5*np.exp(-t*4))*.8
def whoosh(d=.7): n=int(d*SR); e=np.sin(np.pi*np.linspace(0,1,n))**2; return nrm(bp(nz(d),300,3500)[:n])*e*.5
def ping(): t=np.arange(int(1.1*SR))/SR; return np.sin(2*np.pi*1150*t)*np.exp(-t*5)*.28
def beep(): t=np.arange(int(.14*SR))/SR; return np.sin(2*np.pi*880*t)*env(len(t),.005,.02)*.22
def shot(): t=np.arange(int(1.6*SR))/SR; return (nrm(nz(1.6))*np.exp(-t*38)+nrm(bp(nz(1.6),80,900))*.6*np.exp(-t*7))*.95
def bang(): t=np.arange(int(1.2*SR))/SR; return (nrm(nz(1.2))*np.exp(-t*55)+nrm(bp(nz(1.2),40,400))*np.exp(-t*8))*.95
def screech(d): t=np.arange(int(d*SR))/SR; x=bp(nz(d),1500,2900,3); return nrm(x)*.32*env(len(x),.04,.4)*(1+.4*np.sin(2*np.pi*17*t))
def rumble(d): x=bp(nz(d),25,190); x=nrm(x); c=np.repeat(rg.random(int(d*28)+2),SR//28)[:len(x)]; return x*(.35+.9*c**3)*.9*env(len(x),.03,.5)
def scrape(d): x=bp(nz(d),250,1800); c=np.repeat(rg.random(int(d*40)+2),SR//40)[:len(x)]; return nrm(x)*(.25+c**2)*.45*env(len(x),.03,.6)
def clack(): t=np.arange(int(.05*SR))/SR; return nrm(bp(nz(.05),1200,5200))*np.exp(-t*120)*.45
def shut(): 
    x=np.zeros(int(.22*SR)); a=clack(); x[:len(a)]+=a; k=int(.11*SR); x[k:k+len(a)]+=a*.7; return x
def paper(): n=int(.35*SR); x=bp(nz(.35),1800,7000)[:n]; return nrm(x)*np.interp(np.linspace(0,1,n),[0,.15,.4,.6,1],[0,1,.3,.7,0])*.22
def metal(): t=np.arange(int(1.8*SR))/SR; return sum(a*np.sin(2*np.pi*f*t)*np.exp(-t*d) for f,a,d in((410,.5,4),(1093,.4,5),(1877,.3,7),(2911,.2,9)))*.5+np.r_[clack(),np.zeros(len(t)-int(.05*SR))]
def mark(d=.8): n=int(d*SR); return nrm(bp(nz(d),2500,6500)[:n])*.07*env(n,.05,.1)
bed(["A1",("A6","A6"),"B3","D1","D2","D3","C3","D9","E1","E2","G11","H2","H4","J3",("J4","J4")],jet,.62)
bed([("A1","A6"),("C1","C7"),("D4","D12"),("E6","F10"),("G4","G13"),("J1","J4")],drone,.75,1.2,1.5)
bed(["A1","D2","D8","D9","D11","I5",("F9","F9")],wind,.6); bed(["D3","I2"],sea,.75); bed([("B1","B7"),("G1","G10"),("F4","F8"),"I3","I6"],room,.8); bed(["A2","D4","D10","E6"],hum,.8)
bed([("E7","E9"),"F1","F2"],wind,.42)
# events
for i in["A1","A4","A6","C2","C7","D7","E4","F4","G6","H4","J4"]: put(fx,boom(),L[i][0]-.02,.62 if i!="G6" else .95)
for i in["A2","B1","D1","D3","D12","E1","F2","G2","I1","J2"]: put(fx,whoosh(),L[i][0]-.35,.45)
for i,g in(("D4",.3),("D10",.5),("E6",.5),("A2",.45)):
    t=L[i][0]+.2
    while t<L[i][0]+(L[i][1]-L[i][0])*(.45 if i=="A2" else 1): put(fx,beep(),t,g*(1 if i!="D4" else 0)); t+=.5
for i in["C3","D6","D7","D8"]:
    t=L[i][0]+.3
    while t<L[i][1]: put(fx,ping(),t,.35); t+=1.6
a,b,_=L["A5"]; m=a+(b-a)*.38; put(fx,rumble(m-a),a,.5); put(fx,scrape(m-a),a,.35); put(fx,shut(),m,.6); put(fx,shut(),a+(b-a)*.72,.6); put(fx,shot(),L["A5"][0]+L["A5"][2]-.15,.5)
a,b,_=L["E3"]; put(fx,bang(),a+.12,.6); put(fx,screech(b-a),a,.5); put(fx,rumble(b-a),a,.5); put(fx,whoosh(.5),a+(b-a)*.36,.8); put(fx,bang(),a+(b-a)*.74,.95)
a,b,_=L["E4"]; put(fx,rumble(b-a+.2),a,.6); put(fx,screech((b-a)*.5),a,.3)
a,b,_=L["E5"]; put(fx,rumble(b-a-.6),a,.85); put(fx,scrape(b-a-.4),a,.6); put(fx,metal(),b-.75,.35); put(fx,bang(),b-.75,.5)
a,b,_=L["E7"]; [put(fx,shut(),a+(b-a)*q,.6) for q in(0,.345,.69)]
a,b,d=L["E8"]; [put(fx,shut(),a+q,.6) for q in(0,1.9,2.3)]; put(fx,shot(),a+d+.0,.8)
for i in["B2","B6","C4","F5","F7","G3","G8","G9","G13"]: put(fx,paper(),L[i][0],.8)
a,b,_=L["F5"]; t=a+.3
while t<b+1.5: put(fx,clack(),t,.32,rg.uniform(-.2,.2)); t+=rg.uniform(.07,.16)
for i,o in(("B6",4.4),("B7",.5),("F6",.6),("F7",.5),("F7",4.6),("G7",.3),("G9",3.8),("G11",4.2),("G13",1),("H2",5.3)): put(fx,mark(),L[i][0]+o,1.)
a,b,d=L["G5"]; put(fx,metal(),b-.42,.75)
a,b,d=L["G1"]; put(fx,clack(),a+1.75,.9)
put(fx,boom(),L["I3"][0]+.15,.35); put(fx,boom(),L["I3"][0]+5.3,.45); put(fx,boom(),L["I3"][0]+9.4,.6)
vo=np.zeros(N)
alt=sys.argv[1] if len(sys.argv)>1 else ""
for q in TL:
    f=f"vo/{q['id']}{alt}.wav"; f=f if os.path.exists(f) else f"vo/{q['id']}.wav"; w,sr=sf.read(f); w=resample_poly(w,SR//100,sr//100); i=int(q["t0"]*SR)+int(.04*SR); vo[i:i+len(w)]+=w[:N-i]
vo=bp(vo,70,None); vo=vo+.18*bp(vo,90,220)+.10*bp(vo,3000,6500); e=np.sqrt(np.maximum(bp(vo**2,None,6),0))+1e-5; g=np.minimum(1,(.10/e))**.38; vo=vo*g; vo*=.105/np.sqrt((vo[np.abs(vo)>.01]**2).mean())
ir=np.r_[1,nz(.5)[:int(.5*SR)]*np.exp(-np.linspace(0,9,int(.5*SR)))*.012]; from scipy.signal import fftconvolve
wet=fftconvolve(vo,ir)[:N]; sp=np.convolve((np.abs(vo)>.012).astype(float)[::480],np.ones(40)/40,"same")>.02; dk=np.interp(np.arange(N),np.arange(len(sp))*480,np.convolve(np.where(sp,.5,1.),np.ones(30)/30,"same"))
mix=np.stack([wet,wet],1)+amb*dk[:,None]*.62+fx*np.maximum(dk,.62)[:,None]*.8
fo=int(1.0*SR); mix[-fo:]*=np.linspace(1,0,fo)[:,None]; mix=np.tanh(mix*1.05)/1.05; sf.write(f"mix{alt}.wav",mix,SR,subtype="PCM_24"); print(T)
