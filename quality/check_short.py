#!/usr/bin/env python3
"""Orbit Odyssey quality gate for vertical videos.
Use: python3 check_short.py video.mp4 [sheet.jpg]     exit code 0 = pass, 1 = fix first
     python3 check_short.py --master in.mp4 out.mp4   evens the loudness to -14 LUFS (picture untouched)
Needs ffmpeg, numpy, opencv-python-headless."""
import sys, json, re, subprocess as sp
import numpy as np, cv2
LIM = dict(w=1080, h=1920, kbps=3500, lufs=(-15.5, -12.5), peak=-0.8, hold_open=3.0, hold_all=5.0, dur=(12, 60), black=12)
def run(*a): return sp.run(a, capture_output=True, text=True)
def loud(p):
    e = run('ffmpeg','-hide_banner','-i',p,'-af','ebur128=peak=true','-vn','-f','null','-').stderr
    i = re.findall(r'I:\s+(-?[\d.]+|-inf) LUFS', e); k = re.findall(r'Peak:\s+(-?[\d.]+|-inf) dBFS', e)
    return (float(i[-1]) if i else None, float(k[-1]) if k else None)
def master(a, b):
    f = 'loudnorm=I=-14:TP=-1.5:LRA=11'
    e = run('ffmpeg','-hide_banner','-i',a,'-af',f+':print_format=json','-vn','-f','null','-').stderr
    m = json.loads(e[e.rindex('{'):e.rindex('}')+1])
    f += f":measured_I={m['input_i']}:measured_TP={m['input_tp']}:measured_LRA={m['input_lra']}:measured_thresh={m['input_thresh']}:offset={m['target_offset']}"
    r = run('ffmpeg','-v','error','-y','-i',a,'-map','0:v','-map','0:a','-c:v','copy','-af',f,'-ar','48000','-c:a','aac','-b:a','192k','-movflags','+faststart',b)
    print(r.stderr or 'loudness before %s, after %s' % (loud(a), loud(b)))
def check(p, sheet=None):
    j = json.loads(run('ffprobe','-v','error','-show_streams','-show_format','-of','json',p).stdout)
    v = next(s for s in j['streams'] if s['codec_type']=='video'); dur = float(j['format']['duration'])
    w, h = v['width'], v['height']; kbps = int(j['format']['size'])*8/dur/1000
    cap = cv2.VideoCapture(p); fps = cap.get(5) or 30; step = max(1, round(fps/4)); fr = []; big = []; n = 0
    while cap.grab():
        if n % step == 0:
            ok, im = cap.retrieve()
            if not ok: break
            # the caption area changes all the time, so blur small text away before comparing pictures
            fr.append((n/fps, cv2.GaussianBlur(cv2.resize(im, (54, 96), interpolation=cv2.INTER_AREA), (0,0), 3).astype(np.float32)))
            if len(fr) % 4 == 1: big.append(cv2.resize(im, (180, 320)))
        n += 1
    holds = []; t0, ref = fr[0]
    for t, g in fr[1:]:
        if np.abs(g-ref).mean() > 17: holds.append((t0, t-t0)); t0, ref = t, g
    holds.append((t0, fr[-1][0]-t0))
    op = max([x for x in holds if x[0] < 10], key=lambda x: x[1]); al = max(holds, key=lambda x: x[1])
    i, k = loud(p); R = []
    def add(name, ok, got, want): R.append((ok, name, got, want))
    add('size', w>=LIM['w'] and h>=LIM['h'], f'{w}x{h}', '1080x1920 or more, never upscaled')
    add('bitrate', kbps>=LIM['kbps'], f'{kbps:.0f} kbps', f">= {LIM['kbps']} (export about 8000-12000)")
    add('length', LIM['dur'][0]<=dur<=LIM['dur'][1], f'{dur:.1f} s', '12 to 60 s')
    add('loudness', i is not None and LIM['lufs'][0]<=i<=LIM['lufs'][1], f'{i} LUFS', '-14, between -15.5 and -12.5')
    add('peak', k is not None and k<=LIM['peak'], f'{k} dBFS', f"<= {LIM['peak']}")
    add('first picture', fr[0][1].mean()>LIM['black'], f'brightness {fr[0][1].mean():.0f}', 'not black')
    add('same picture, first 10 s', op[1]<=LIM['hold_open'], f'{op[1]:.1f} s from {op[0]:.1f}', f"<= {LIM['hold_open']} s")
    add('same picture, whole video', al[1]<=LIM['hold_all'], f'{al[1]:.1f} s from {al[0]:.1f}', f"<= {LIM['hold_all']} s (quiz countdowns may be longer)")
    for ok, a, b, c in R: print(('PASS ' if ok else 'FIX  ')+f'{a:26} {b:20} want {c}')
    if sheet:
        while len(big) % 10: big.append(np.zeros_like(big[0]))
        cv2.imwrite(sheet, np.vstack([np.hstack(big[a:a+10]) for a in range(0, len(big), 10)]))
    bad = [r for r in R if not r[0]]; print('RESULT:', 'PASS' if not bad else f'{len(bad)} to fix'); return not bad
if __name__ == '__main__':
    if sys.argv[1] == '--master': master(*sys.argv[2:4])
    else: sys.exit(0 if check(*sys.argv[1:3]) else 1)
