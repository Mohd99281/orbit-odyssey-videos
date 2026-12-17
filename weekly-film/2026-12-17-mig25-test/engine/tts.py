import soundfile as sf,numpy as np,json,os
from kokoro_onnx import Kokoro
d=os.path.expanduser("~/studio-models"); k=Kokoro(f"{d}/kokoro-v1.0.int8.onnx",f"{d}/voices-v1.0.bin")
R={"Belenko":"Belyenko","Hakodate":"Hah-koh-dah-teh","Chitose":"Chee-toh-seh","MiG":"Mig","Viktor":"Victor","C five":"C-five","F fifteen":"F-fifteen"}
os.makedirs("vo",exist_ok=True); T=[];t=.0
import sys; only=set(sys.argv[1:])
old={x["id"]:x for x in json.load(open("tl.json"))} if only else {}
for l in open("script.txt"):
    p=l.rstrip("\n").split("|"); i,txt=p[0],p[1]; gap=float(p[2]) if len(p)>2 else .22
    if not only or i in only:
        s=txt
        for a,b in R.items(): s=s.replace(a,b)
        w,sr=k.create(s,voice="bm_george",speed=.96,lang="en-gb"); e=np.where(np.abs(w)>.01)[0]; w=w[max(0,e[0]-600):e[-1]+2400]; sf.write(f"vo/{i}.wav",w,sr)
    w,sr=sf.read(f"vo/{i}.wav"); D=len(w)/sr; T.append(dict(id=i,t0=round(t,3),dur=round(D,3),gap=gap,text=txt)); t+=D+gap
json.dump(T,open("tl.json","w"),indent=0); print("total",t)
