import requests,time,re,json
H={"User-Agent":"OrbitOdysseyFilm/1.0 (https://github.com/Mohd99281/orbit-odyssey-videos)"}
def get(url,**k):
    for _ in range(8):
        r=requests.get(url,headers=H,timeout=60,**k)
        if r.status_code==429:
            time.sleep(int(r.headers.get("retry-after","30"))+2); continue
        r.raise_for_status(); time.sleep(1.5); return r
    raise SystemExit("rate limited: "+url)
