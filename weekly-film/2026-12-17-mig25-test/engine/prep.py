import cv2,numpy as np,json
def cut(k,rm,num,out,up=2.2,rot=0,flip=False):
    i=cv2.imread(f"img/cut_{k}.png",-1); rgb=cv2.imread(f"img/{k}.jpg"); a=i[...,3].astype(np.float32)/255
    a=np.clip((a-.5)/.4,0,1); m=np.ones_like(a)
    for p in rm: cv2.fillPoly(m,[np.array(p,np.int32)],0)
    a*=cv2.GaussianBlur(m,(3,3),0)
    if num:
        mk=np.zeros(a.shape,np.uint8); x0,y0,x1,y1=num; sub=rgb[y0:y1,x0:x1]; cv2.rectangle(mk,(x0,y0),(x1,y1),255,-1); rgb=cv2.inpaint(rgb,mk,5,cv2.INPAINT_TELEA)
        n=np.random.default_rng(1).normal(0,5,(y1-y0,x1-x0,1)); rgb[y0:y1,x0:x1]=np.clip(rgb[y0:y1,x0:x1]+n,0,255)
    s=cv2.merge([*cv2.split(rgb),(a*255).astype(np.uint8)]); s=cv2.resize(s,None,fx=up,fy=up,interpolation=cv2.INTER_LANCZOS4)
    if flip: s=s[:,::-1]
    if rot:
        h,w=s.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),rot,1); c,sn=abs(M[0,0]),abs(M[0,1]); W,H=int(h*sn+w*c),int(h*c+w*sn); M[0,2]+=W/2-w/2; M[1,2]+=H/2-h/2; s=cv2.warpAffine(s,M,(W,H),flags=cv2.INTER_CUBIC)
    ys,xs=np.where(s[...,3]>20); s=s[ys.min():ys.max()+1,xs.min():xs.max()+1]
    f=s[...,:3].astype(np.float32); g=f.mean(2,keepdims=True); f=g+(f-g)*.45; f=(f/255)**1.25*255; f=f*np.array([1.03,.97,.9]); s=np.dstack([np.clip(f,0,255).astype(np.uint8),s[...,3]])
    cv2.imwrite(f"pre/{out}.png",s); print(out,s.shape)
left=[[(0,100),(133,100),(140,150),(152,213),(100,222),(0,239)],[(0,250),(150,237),(160,252),(60,257),(45,262),(0,268)],[(283,170),(345,162),(352,187),(310,196),(290,190)],[(530,110),(600,110),(600,146),(535,152)]]
low=[(240,284),(300,268),(415,251),(440,261),(540,252),(590,246),(840,226),(1000,188),(1023,250),(1023,416),(0,416),(0,276),(160,276),(172,293),(215,300)]
cut("foxA",left+[low],(670,163,738,207),"jetA")
cut("foxA",left+[[(0,276),(160,276),(172,293),(255,300),(255,416),(0,416)],[(985,190),(1023,180),(1023,416),(620,416),(620,243),(840,227)]],(670,163,738,207),"jetAg")
E=[[(290,262),(396,262),(448,302),(500,338),(560,372),(602,372),(622,355),(662,362),(674,390),(742,434),(800,450),(800,684),(290,684)],[(822,441),(846,434),(858,372),(892,368),(905,684),(820,684)]]
cut("foxE",E,(358,168,404,226),"jetE",up=2.2,rot=0)          # climbing left
cut("foxE",E,(358,168,404,226),"jetEl",up=2.2,rot=27)         # level, nose left
cut("foxF",[],None,"jetF",up=2)
# graded stills, each pre-scaled to cover 1920x1080 with headroom
def grade(i,mode):
    f=i.astype(np.float32)/255; g=(f@np.array([.114,.587,.299],np.float32))[...,None]
    if mode=="cold": f=g+(f-g)*.42; f=np.clip((f-.5)*1.18+.45,0,1)**1.18; f*=np.array([1.1,1.0,.88],np.float32)
    if mode=="warm": f=g+(f-g)*.55; f=np.clip((f-.5)*1.15+.46,0,1)**1.15; f*=np.array([.8,.97,1.1],np.float32)
    if mode=="bw": f=np.repeat(np.clip((g-.5)*1.12+.46,0,1)**1.12,3,2)*np.array([1.0,.98,.95],np.float32)
    if mode=="night": f=g+(f-g)*.35; f=f**1.7*.8; f*=np.array([1.3,1.0,.72],np.float32)
    if mode=="scan": f=np.repeat(cv2.GaussianBlur(g[...,0],(0,0),1.3)[...,None],3,2); f=np.clip((f-.5)*.92+.37,0,1); f*=np.array([.9,.98,1.04],np.float32)
    return (np.clip(f,0,1)*255).astype(np.uint8)
G=dict(id="warm",knee="warm",hako="cold",f4A="cold",f4B="cold",gar1="cold",gar2="cold",gar3="cold",krem2="cold",wh="cold",whf="night",chute="bw",st1="cold",st2="warm",st3="cold",rw1="cold",rw2="cold",rwl="cold",ship="cold",dish="night",ford="bw",foxB="cold",foxC="cold",foxE="cold",foxF="cold",foxI="cold",foxJ="cold",foxA="cold",inlet="cold",c5A="cold",c5C="cold",c5D="cold",c5B="cold",f15A="bw",f15B="warm",f15C="warm",seaA="bw",seaB="cold",seaC="cold",cloudA="cold",tubeA="warm",tubeC="bw",moscow="warm",crateC="cold",radarA="cold",radarB="cold",b727="cold")
G["seaN"]=None
crop=dict(gar1=(0,0,.8,.8),gar2=(0,0,.8,.8),gar3=(0,0,.8,.8),seaA=(0,0,1,.88),b727=(.03,.05,.97,.95),crateC=(0,.12,1,.9),id=(.02,.02,.98,.98))
for k,m in G.items():
    if m is None: continue
    i=cv2.imread(f"img/{k}.jpg")
    if k in crop: h,w=i.shape[:2]; a,b,c,d=crop[k]; i=i[int(b*h):int(d*h),int(a*w):int(c*w)]
    h,w=i.shape[:2]; s=max(1920*1.12/w,1080*1.12/h); s=min(s,3) if w<1300 else min(s*1.6,1)
    i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_LANCZOS4 if s>1 else cv2.INTER_AREA)
    if s>1: i=cv2.addWeighted(i,1.5,cv2.GaussianBlur(i,(0,0),2.2),-.5,0)
    i=grade(i,m)
    if k in ("seaC","hako","st1","st3","gar1","gar2","gar3","krem2","wh","rwl","seaB"): i=(255*(i/255.)**(.46 if k=="seaC" else .62 if k=="hako" else .74)).astype(np.uint8)
    cv2.imwrite(f"pre/{k}.jpg",i,[1,94])
for k in "j1 j2 j3 j4 j5 j6 h1 h2 h3 h4 panel".split():
    i=cv2.imread(f"doc/{k}.png"); h,w=i.shape[:2]
    if k in("j1","j2","j3","j4","j5"): i=i[:int(h*.985),:]
    s=max(1920*1.12/i.shape[1],1080*1.12/i.shape[0]); s=max(s,1) if s>1 else s*1.25
    i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC if s>1 else cv2.INTER_AREA)
    if k[0]=="h": i=cv2.GaussianBlur(i,(0,0),2.4)
    cv2.imwrite(f"pre/{k}.jpg",grade(i,"scan"),[1,94])
# looping cloud alpha textures
rng=np.random.default_rng(7)
def noise(w,h,o,seed):
    r=np.random.default_rng(seed); out=np.zeros((h,w),np.float32); amp=1
    for k in range(o):
        n=2**(k+2); a=r.random((max(2,n*h//w+2),n)).astype(np.float32); a=np.hstack([a,a[:,:2]]); b=cv2.resize(a,(int(w*(n+2)/n),h),interpolation=cv2.INTER_CUBIC)[:,:w]; out+=b*amp; amp*=.55
    return (out-out.min())/(out.max()-out.min())
for s in range(3):
    n=noise(3840,1080,7,s); n=np.clip((n-.45)/.4,0,1); cv2.imwrite(f"pre/cloud{s}.png",(n*255).astype(np.uint8))
