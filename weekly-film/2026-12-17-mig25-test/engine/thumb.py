import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
import subprocess
F=subprocess.run(["fc-match","-f","%{file}","Inter Display:black"],capture_output=True,text=True).stdout
def cov(i,w,h,cx=.5,cy=.5,z=1.):
    H,W=i.shape[:2]; s=max(w/W,h/H)*z; i=cv2.resize(i,None,fx=s,fy=s,interpolation=cv2.INTER_CUBIC); H,W=i.shape[:2]; x=int(min(max(cx*W-w/2,0),W-w)); y=int(min(max(cy*H-h/2,0),H-h)); return i[y:y+h,x:x+w].copy()
def paste(bg,S,cx,cy,sc,rot,gl=None):
    h,w=S.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),rot,sc); M[0,2]+=cx-w/2; M[1,2]+=cy-h/2; q=cv2.warpAffine(S,M,(1280,720),flags=cv2.INTER_AREA).astype(np.float32); A=q[...,3:]/255
    if gl is not None: g=cv2.GaussianBlur(q[...,3],(0,0),26)[...,None]/255; bg=bg*(1-g*.75)+np.array(gl)*g*.75
    c=np.clip((q[...,:3]/255-.5)*1.3+.56,0,1)*255; return bg*(1-A)+c*A
def txt(im,s,xy,size,col=(255,255,255),an="la",st=10):
    d=ImageDraw.Draw(im); f=ImageFont.truetype(F,size); sh=Image.new("RGBA",im.size,(0,0,0,0)); ImageDraw.Draw(sh).text((xy[0]+6,xy[1]+8),s,font=f,fill=(0,0,0,230),anchor=an,stroke_width=st); im.paste(Image.new("RGB",im.size,(0,0,0)),mask=sh.filter(ImageFilter.GaussianBlur(9)).split()[3]); d.text(xy,s,font=f,fill=col,anchor=an,stroke_width=st,stroke_fill=(8,8,10))
P=lambda a:Image.fromarray(np.clip(a,0,255).astype(np.uint8)[...,::-1])
st=cov(cv2.imread("pre/st1.jpg"),1280,720,.5,.4,1.1).astype(np.float32); red=np.zeros((720,1280),np.float32); cv2.ellipse(red,(1000,640),(760,300),0,0,360,1,-1); red=cv2.GaussianBlur(red,(0,0),130)[...,None]; stR=np.clip(st*.75+red*np.array([18,40,190]),0,255)
# 1 storm jet, nose to camera side
a=paste(stR.copy(),cv2.imread("pre/jetE.png",-1)[:,::-1],760,300,.66,-8,(60,90,200)); a=P(a); txt(a,"HE",(48,400),150); txt(a,"ESCAPED",(48,540),150,(255,214,40)); a.save("th1.png")
# 2 ID portrait plus jet
i=cv2.imread("img/id.jpg"); h,w=i.shape[:2]; p=i[int(.50*h):int(.80*h),int(.185*w):int(.385*w)]; p=cv2.warpAffine(p,cv2.getRotationMatrix2D((p.shape[1]/2,p.shape[0]/2),-19,1.22),(p.shape[1],p.shape[0]),borderMode=cv2.BORDER_REFLECT); cv2.imwrite("face.png",p)
# 3 real hangar photo
b=cov(cv2.imread("doc/j1.png"),1280,720,.62,.42,1.25).astype(np.float32); b=np.clip((b/255-.5)*1.25+.42,0,1)*255*np.array([.92,1,1.04]); vg=np.linspace(.25,1,1280)[None,:,None]; b=b*vg; b=P(b); txt(b,"TOP",(48,370),160); txt(b,"SECRET",(48,525),160,(255,60,48)); b.save("th3.png")
a=stR.copy(); S=cv2.imread("pre/jetE.png",-1)[:,::-1].copy(); S[...,:3]=np.clip(S[...,:3].astype(np.float32)*1.5+18,0,255); a=paste(a,S,560,235,.60,-10,(70,110,235))
f=cv2.imread("face.png"); h,w=f.shape[:2]; f=f[int(.03*h):int(.93*h),int(.09*w):int(.97*w)]; f=cv2.resize(f,(350,int(350*f.shape[0]/f.shape[1]))); f=np.clip((f.astype(np.float32)/255-.5)*1.15+.56,0,1)*255; f=cv2.copyMakeBorder(f.astype(np.uint8),12,12,12,12,cv2.BORDER_CONSTANT,value=(235,240,242)); f=np.dstack([f,np.full(f.shape[:2],255,np.uint8)]); f=cv2.copyMakeBorder(f,4,4,4,4,cv2.BORDER_CONSTANT,value=(0,0,0,0))
m=np.zeros((720,1280),np.float32); cv2.rectangle(m,(890,270),(1265,700),1,-1); a=a*(1-.75*cv2.GaussianBlur(m,(0,0),28)[...,None]); h,w=f.shape[:2]; M=cv2.getRotationMatrix2D((w/2,h/2),-5,1); M[0,2]+=1070-w/2; M[1,2]+=478-h/2; q=cv2.warpAffine(f,M,(1280,720),flags=cv2.INTER_AREA).astype(np.float32); A=q[...,3:]/255; a=a*(1-A)+q[...,:3]*A
a=P(a); txt(a,"HE",(44,402),155); txt(a,"ESCAPED",(44,545),155,(255,214,40)); a.convert("RGB").save("out/mig-25-thumbnail.jpg",quality=93); t=Image.new("RGB",(1300,740),"gray"); t.paste(a.resize((960,540)),(0,0)); t.paste(a.resize((320,180)),(970,0)); t.paste(a.resize((120,68)),(970,200)); t.save("ths.png")
