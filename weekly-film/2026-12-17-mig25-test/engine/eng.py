import cv2,numpy as np,json,math,subprocess,functools
from PIL import Image,ImageDraw,ImageFont
W,H,FPS=1920,1080,24
cv2.setNumThreads(1)
FB="/usr/share/fonts"; import glob,os
def ff(n):
    r=subprocess.run(["fc-match","-f","%{file}",n],capture_output=True,text=True).stdout; return r
FONT={"b":ff("Oswald:bold") if "Oswald" in ff("Oswald:bold") else ff("Inter Display:black"),"m":ff("Inter:semibold"),"t":ff("DejaVu Sans Mono:bold")}
@functools.lru_cache(64)
def im(k):
    i=cv2.imread(f"pre/{k}.jpg"); assert i is not None,k; return i
@functools.lru_cache(16)
def cut(k):
    i=cv2.imread(f"pre/{k}.png",-1); return i
def ez(t): t=min(max(t,0),1); return t*t*(3-2*t)
def eo(t): t=min(max(t,0),1); return 1-(1-t)**3
def lp(a,b,t): return a+(b-a)*t
yy,xx=np.mgrid[0:H,0:W].astype(np.float32); r=np.sqrt(((xx-W/2)/(W*.62))**2+((yy-H/2)/(H*.72))**2)
VIG=cv2.merge([(255*np.clip(1.08-.62*np.clip(r-.35,0,1)**1.3*1.5,.25,1)).astype(np.uint8)]*3)
rg=np.random.default_rng(3); GR=[cv2.merge([cv2.GaussianBlur(rg.normal(0,13,(H,W)).astype(np.float32),(0,0),.7)]*3) for _ in range(5)]
GP=[np.clip(g,0,255).astype(np.uint8) for g in GR]; GN=[np.clip(-g,0,255).astype(np.uint8) for g in GR]; del GR
def post(f,n):
    f=cv2.multiply(f,VIG,scale=1/255); k=(n*7)%5; return cv2.subtract(cv2.add(f,GP[k]),GN[k])
@functools.lru_cache(200)
def label(txt,size,font="m",col=(255,255,255),track=0,shadow=True):
    f=ImageFont.truetype(FONT[font],size); w=sum(f.getlength(c)+track for c in txt) if track else f.getlength(txt); P=int(size*.6)
    I=Image.new("RGBA",(int(w)+2*P,int(size*1.5)+2*P),(0,0,0,0)); d=ImageDraw.Draw(I); x=P
    S=Image.new("L",I.size,0); ds=ImageDraw.Draw(S)
    for c in (txt if track else [txt]):
        d.text((x,P),c,font=f,fill=col+(255,)); ds.text((x,P),c,font=f,fill=255); x+=f.getlength(c)+track
    a=np.array(I); s=cv2.GaussianBlur(np.array(S),(0,0),max(2,size*.12)).astype(np.float32)/255*.85 if shadow else np.zeros(a.shape[:2],np.float32)
    A=a[...,3].astype(np.float32)/255; out=np.clip(A+s*(1-A),0,1); rgb=a[...,2::-1].astype(np.float32)*(A/np.maximum(out,1e-4))[...,None]
    return rgb,out
def over(f,L,x,y,al=1.):
    rgb,a=L; h,w=a.shape; x,y=int(x),int(y); x0,y0,x1,y1=max(x,0),max(y,0),min(x+w,W),min(y+h,H)
    if x1<=x0 or y1<=y0 or al<=0: return f
    A=(a[y0-y:y1-y,x0-x:x1-x]*al)[...,None]; R=f[y0:y1,x0:x1]; f[y0:y1,x0:x1]=(R*(1-A)+rgb[y0-y:y1-y,x0-x:x1-x]*A).astype(np.uint8); return f
def tag(f,s,T,txt):      # source credit, lower left
    L=label(txt,30,"m",(255,255,255),0,False); w=L[1].shape[1]; R=f[H-104:H-52,52:52+w-14]; f[H-104:H-52,52:52+w-14]=(R*(1-.62*min(1,s/.3))).astype(np.uint8); return over(f,L,46,H-116,min(1,s/.3,max(0,(T-s)/.2)))
def recon(f): return over(f,label("RECONSTRUCTION",24,"m",(235,238,240),2),50,36,.85)
def big(f,s,txt,y=.5,size=150,col=(255,255,255),t0=0.,x=.5):
    u=(s-t0)/.16
    if u<0: return f
    L=label(txt,size,"b",col,4); a=min(1,u); dx=0; return over(f,L,W*x-L[1].shape[1]/2,H*y-L[1].shape[0]/2+(1-eo(u))*18,a)
def pan(i,a,b,t,shake=0,n=0):  # a,b=(cx,cy,zoom) relative to cover fit
    h,w=i.shape[:2]; e=lp(t,ez(t),.5); cx,cy,z=[lp(p,q,e) for p,q in zip(a,b)]; s=max(W/w,H/h)*z
    hw,hh=W/2/s/w,H/2/s/h; cx=min(max(cx,hw),1-hw); cy=min(max(cy,hh),1-hh)
    ox=shake*math.sin(n*2.1)+shake*.6*math.sin(n*3.7); oy=shake*math.cos(n*2.7)+shake*.5*math.sin(n*4.9)
    M=np.array([[s,0,W/2-cx*w*s+ox],[0,s,H/2-cy*h*s+oy]],np.float32); return cv2.warpAffine(i,M,(W,H),flags=cv2.INTER_LINEAR if s>.7 else cv2.INTER_AREA,borderMode=cv2.BORDER_REFLECT)
@functools.lru_cache(4)
def cl(k): 
    a=cv2.imread(f"pre/cloud{k}.png",0).astype(np.float32); B=700; w=np.linspace(0,1,B)[None]; a=np.hstack([a[:,:B]*w+a[:,-B:]*(1-w),a[:,B:-B]]).astype(np.uint8); return np.hstack([a,a[:,:W]])
def cloud(f,k,off,al,tone=150,y=0):
    a=cl(k); off=int(off)%(a.shape[1]-W); A=a[:,off:off+W]
    if y: A=np.roll(A,int(y),0)
    A=cv2.convertScaleAbs(A,alpha=al); A3=cv2.merge([A]*3); c=np.array([tone*1.06,tone*1.0,tone*.94])
    inv=cv2.bitwise_not(A3); return cv2.add(cv2.multiply(f,inv,scale=1/255),cv2.multiply(A3,np.full_like(A3,c.astype(np.uint8)),scale=1/255))
def sprite(f,S,cx,cy,sc,rot=0,dark=1.,blur=0,al=1.):
    h,w=S.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),-rot,sc); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2
    q=cv2.warpAffine(S,M,(W,H),flags=cv2.INTER_AREA if sc<.6 else cv2.INTER_LINEAR)
    if blur>1: q=cv2.blur(q,(int(blur),1))
    ys=np.where(q[...,3].max(1)>3)[0]; xs=np.where(q[...,3].max(0)>3)[0]
    if len(ys)==0: return f
    y0,y1,x0,x1=ys[0],ys[-1]+1,xs[0],xs[-1]+1; q=q[y0:y1,x0:x1].astype(np.float32); A=q[...,3:]/255*al; R=f[y0:y1,x0:x1]; f[y0:y1,x0:x1]=(R*(1-A)+q[...,:3]*dark*A).astype(np.uint8); return f
def rain(f,n,k=170,al=.35):
    r=np.random.default_rng(n); o=np.zeros_like(f)
    for x,y,l in zip(r.integers(-100,W,k),r.integers(-100,H,k),r.integers(50,170,k)): cv2.line(o,(int(x),int(y)),(int(x+l),int(y+l*.16)),(150,140,130),1,cv2.LINE_AA)
    return cv2.addWeighted(f,1,o,al,0)
# ---------- map ----------
LON0,LON1,LAT0,LAT1=124.,150.,33.,49.5; MW,MH=5200,4600
def mp(lo,la):
    m=lambda a: math.log(math.tan(math.pi/4+math.radians(a)/2)); return ((lo-LON0)/(LON1-LON0)*MW,(m(LAT1)-m(la))/(m(LAT1)-m(LAT0))*MH)
@functools.lru_cache(1)
def mbase():
    if os.path.exists("pre/map.png"): return cv2.imread("pre/map.png")
    b=np.zeros((MH,MW,3),np.uint8); b[:]=(46,30,18); g=cv2.resize(np.random.default_rng(5).random((60,60)).astype(np.float32),(MW,MH),interpolation=cv2.INTER_CUBIC); b=np.clip(b*(0.8+.4*g[...,None]),0,255).astype(np.uint8)
    L=np.zeros((MH,MW),np.uint8)
    for fn in("land.json","isl.json"):
        for ft in json.load(open(fn))["features"]:
            ge=ft["geometry"]; P=ge["coordinates"] if ge["type"]=="MultiPolygon" else [ge["coordinates"]]
            for p in P:
                r=np.array(p[0]);
                if r[:,0].max()<LON0-3 or r[:,0].min()>LON1+3 or r[:,1].max()<LAT0-3 or r[:,1].min()>LAT1+3: continue
                q=np.array([mp(np.clip(x,100,170),np.clip(y,20,65)) for x,y in r[:,:2]],np.int32); cv2.fillPoly(L,[q],255)
    tx=cv2.resize(np.random.default_rng(9).random((400,450)).astype(np.float32),(MW,MH)); land=np.array([66,62,58])*(0.85+.35*tx[...,None])
    b=np.where(L[...,None]>0,land,b).astype(np.uint8); e=cv2.morphologyEx(L,cv2.MORPH_GRADIENT,np.ones((5,5),np.uint8)); gl=cv2.GaussianBlur(e,(0,0),12); b=np.clip(b+gl[...,None]*np.array([.75,.55,.35]),0,255); b[e>0]=(170,150,125); b=b.astype(np.uint8)
    for lo in range(126,150,2): x=int(mp(lo,40)[0]); b[:,x:x+2]=cv2.addWeighted(b[:,x:x+2],.8,np.full_like(b[:,x:x+2],140),.2,0)
    for la in range(34,49,2): y=int(mp(130,la)[1]); b[y:y+2]=cv2.addWeighted(b[y:y+2],.8,np.full_like(b[y:y+2],140),.2,0)
    cv2.imwrite("pre/map.png",b); return b
RT=[(133.87,44.16),(134.9,43.75),(136.2,43.2),(137.6,42.75),(139.0,42.45),(139.9,42.2),(140.45,41.95),(140.82,41.77)]
def curve(P,n=240):
    P=np.array(P,float); Q=np.vstack([2*P[0]-P[1],P,2*P[-1]-P[-2]]); o=[]
    for i in range(1,len(Q)-2):
        for t in np.linspace(0,1,n//(len(P)-1),endpoint=False): a,b,c,d=Q[i-1:i+3]; o.append(.5*(2*b+(c-a)*t+(2*a-5*b+4*c-d)*t*t+(3*b-a-3*c+d)*t**3))
    return np.array(o+[P[-1]])
RC=curve(RT)
def vmap(v0,v1,t):
    e=ez(t); lo,la,z=[lp(a,b,e) for a,b in zip(v0,v1)]; x,y=mp(lo,la); s=z; M=np.array([[s,0,W/2-x*s],[0,s,H/2-y*s]],np.float32); f=cv2.warpAffine(mbase(),M,(W,H),flags=cv2.INTER_AREA if s<.6 else cv2.INTER_LINEAR)
    return f,(lambda lo,la:(mp(lo,la)[0]*s+M[0,2],mp(lo,la)[1]*s+M[1,2]))
def route(f,pj,C,p0,p1,s,col=(60,90,255),head=True):
    k=max(2,int(len(C)*p1)); P=np.array([pj(*c) for c in C[:k]],np.float32); o=np.zeros_like(f); Q=[np.int32(P*8)]; cv2.polylines(o,Q,False,col,16,cv2.LINE_AA,3); f=cv2.addWeighted(f,1,cv2.GaussianBlur(o,(0,0),12),.8,0); cv2.polylines(f,Q,False,(170,190,255),5,cv2.LINE_AA,3)
    if head:
        x,y=P[-1]; r=14+8*math.sin(s*7); cv2.circle(f,(int(x),int(y)),10,(255,255,255),-1,cv2.LINE_AA); cv2.circle(f,(int(x),int(y)),int(r+14),(150,170,255),3,cv2.LINE_AA)
    return f
def place(f,pj,lo,la,txt,al=1,dx=20,dy=-34,size=38,col=(255,255,255)):
    x,y=pj(lo,la); cv2.circle(f,(int(x),int(y)),8,(255,255,255),-1,cv2.LINE_AA); return over(f,label(txt,size,"m",col),x+dx-size*.6,y+dy-size*.6,al)
# ---------- documents ----------
@functools.lru_cache(2)
def desk():
    b=cv2.resize(np.random.default_rng(2).normal(0,1,(270,60)).astype(np.float32),(W,H),interpolation=cv2.INTER_CUBIC); g=np.random.default_rng(4).normal(0,1,(H,W)).astype(np.float32); d=np.clip(26+b*3+g*2,0,255)[...,None]*np.array([.75,.95,1.15]); return np.clip(d,0,255).astype(np.uint8)
@functools.lru_cache(20)
def paper(k,tone=1):
    i=cv2.imread(f"doc/{k}.png",0); i=np.clip(i.astype(np.float32)*.86+6,0,255); return (i[...,None]*np.array([.80,.92,.97])).astype(np.uint8)
def docv(k,a,b,t,s,hl=(),rot=-1.2):   # view centre+width as page fractions; hl=(x0,y0,x1,y1,tstart,dur)
    p=paper(k); h,w=p.shape[:2]; e=ez(t); cx,cy,vw=[lp(q,r_,e) for q,r_ in zip(a,b)]; z=W/(vw*w)
    q=p
    if hl:
        q=p.copy()
        for x0,y0,x1,y1,ts,du in hl:
            u=eo((s-ts)/du) if s>ts else 0
            if u>0: X0,X1,Y0,Y1=int(x0*w),int(lp(x0,x1,u)*w),int(y0*h),int(y1*h); R=q[Y0:Y1,X0:X1]; q[Y0:Y1,X0:X1]=(R*np.array([.32,.86,1.0])).astype(np.uint8)
    M=cv2.getRotationMatrix2D((cx*w,cy*h),rot,z); M[0,2]+=W/2-cx*w; M[1,2]+=H/2-cy*h
    m=cv2.warpAffine(np.full((h,w),255,np.uint8),M,(W,H)); f=desk().copy(); sh=cv2.GaussianBlur(np.roll(m,(26,20),(0,1)),(0,0),22); f=(f*(1-sh[...,None]/255*.75)).astype(np.uint8)
    g=cv2.warpAffine(q,M,(W,H),flags=cv2.INTER_AREA if z<.7 else cv2.INTER_CUBIC); A=m[...,None]/255.; return (f*(1-A)+g*A).astype(np.uint8)
# ---------- instruments ----------
def gauge(p,s,n,label_txt="FUEL",sec=None):
    f=np.zeros((H,W,3),np.uint8); f[:]=(18,15,13); cx,cy,R=960,560,400
    cv2.circle(f,(cx,cy),R+46,(52,48,45),-1,cv2.LINE_AA); cv2.circle(f,(cx,cy),R+46,(92,86,80),4,cv2.LINE_AA); cv2.circle(f,(cx,cy),R,(14,13,13),-1,cv2.LINE_AA)
    A=lambda q: math.radians(215-250*q)
    for i in range(51):
        q=i/50; a=A(q); L=46 if i%10==0 else 24; c=(60,70,235) if q<=.12 else (225,228,232); cv2.line(f,(int(cx+math.cos(a)*(R-18)),int(cy-math.sin(a)*(R-18))),(int(cx+math.cos(a)*(R-18-L)),int(cy-math.sin(a)*(R-18-L))),c,6 if i%10==0 else 3,cv2.LINE_AA)
    for i in range(6): a=A(i/5); L=label(str(i*3),58,"m",(228,232,235),0,False); f=over(f,L,cx+math.cos(a)*(R-112)-L[1].shape[1]/2,cy-math.sin(a)*(R-112)-L[1].shape[0]/2)
    L=label("FUEL  x1000 KG",34,"m",(190,195,200),2,False); f=over(f,L,cx-L[1].shape[1]/2,cy+110)
    q=p+.004*math.sin(n*1.9)+.003*math.sin(n*3.1); a=A(q); t=(cx+math.cos(a)*(R-60),cy-math.sin(a)*(R-60)); b=(cx-math.cos(a)*70,cy+math.sin(a)*70); nx,ny=math.sin(a)*13,math.cos(a)*13
    cv2.fillConvexPoly(f,np.int32([[cx-nx,cy-ny],t,[cx+nx,cy+ny],b]),(70,110,255),cv2.LINE_AA); cv2.circle(f,(cx,cy),34,(70,66,62),-1,cv2.LINE_AA)
    if p<.14:
        on=.5+.5*math.sin(s*9); g=np.zeros_like(f); cv2.circle(g,(1600,250),60,(30,30,255),-1); f=cv2.addWeighted(f,1,cv2.GaussianBlur(g,(0,0),70),1.6*on,0); cv2.circle(f,(1600,250),36,(int(60+90*on),int(60+90*on),int(120+135*on)),-1,cv2.LINE_AA); f=over(f,label("LOW FUEL",34,"m",(255,190,180),2),1480,310)
    gl=np.zeros_like(f); cv2.ellipse(gl,(cx-120,cy-170),(330,200),-25,0,360,(255,255,255),-1); f=cv2.addWeighted(f,1,cv2.GaussianBlur(gl,(0,0),80),.07,0)
    M=np.array([[1,0,3*math.sin(n*2.3)],[0,1,3*math.cos(n*3.1)]],np.float32); return cv2.warpAffine(f,M,(W,H),borderMode=cv2.BORDER_REFLECT)
def radar(s,n,blips,vanish=None,txt=None):
    f=np.zeros((H,W,3),np.uint8); cx,cy,R=960,540,470; f[:]=(8,14,8); cv2.circle(f,(cx,cy),R,(18,36,14),-1,cv2.LINE_AA)
    for q in(.25,.5,.75,1): cv2.circle(f,(cx,cy),int(R*q),(40,92,36),2,cv2.LINE_AA)
    cv2.line(f,(cx-R,cy),(cx+R,cy),(34,78,30),2); cv2.line(f,(cx,cy-R),(cx,cy+R),(34,78,30),2)
    ang=(s*130)%360; o=np.zeros_like(f)
    for k in range(40): cv2.ellipse(o,(cx,cy),(R,R),0,ang-k*2-2,ang-k*2,tuple(int(c*(1-k/40)**1.6) for c in (50,150,45)),-1)
    f=cv2.addWeighted(f,1,o,.75,0); a=math.radians(ang); cv2.line(f,(cx,cy),(int(cx+R*math.cos(a)),int(cy+R*math.sin(a))),(150,255,150),3,cv2.LINE_AA)
    for (x0,y0,x1,y1,c) in blips:
        al=1 if vanish is None or c!="m" else max(0,1-(s-vanish)/.5) if s>vanish else 1; x,y=lp(x0,x1,s/8),lp(y0,y1,s/8); th=math.degrees(math.atan2(y,x))%360; d=((ang-th)%360)/360; v=al*(1-d)**1.4
        g=np.zeros_like(f); cv2.circle(g,(int(cx+x*R),int(cy+y*R)),15,(int(90*v),int(255*v),int(120*v)) if c=="m" else (int(230*v),int(220*v),int(90*v)),-1,cv2.LINE_AA); f=cv2.add(f,cv2.add(g,cv2.GaussianBlur(g,(0,0),16)))
    return f
