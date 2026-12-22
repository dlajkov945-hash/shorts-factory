"""Звук для story-роликов: голос с обработкой, музыка с приглушением под голос, эффекты из Shot.sfx, громкость -14 LUFS.
mix(out, TL=[(трек,с,по,время)], vo={трек: путь}, shots, dur, mu=[(путь,отступ,с,по,громк,fadein,fadeout)], snd=fn(имя)->путь, gain={трек:к}, tail={имена, которые не резать})"""
import subprocess, numpy as np, os, tempfile
SR = 48000
def dec(f, af=None):
    r = subprocess.run(['ffmpeg','-v','error','-i',f]+(['-af',af] if af else [])+['-f','f32le','-ar',str(SR),'-ac','2','-'], capture_output=True, check=True).stdout
    return np.frombuffer(r, np.float32).reshape(-1, 2).copy()
VOICE = 'highpass=f=70,acompressor=threshold=-24dB:ratio=2.6:attack=8:release=160:makeup=2,equalizer=f=3200:t=q:w=1.2:g=1.5,loudnorm=I=-17:TP=-2:LRA=9'
def mix(out, TL, vo, shots, dur, mu, snd, gain={}, duck=.6, sfx_gain=.42, music_gain=.5, cut=(), lufs=-14.2):
    N = int(dur*SR); V, X, M = (np.zeros((N, 2), np.float32) for _ in range(3)); src = {k: dec(f, VOICE) for k, f in vo.items()}
    for s, i, o, t in TL:
        q = src[s][int(i*SR):int(o*SR)]*gain.get(s, 1.); f = int(.015*SR); q[:f] *= np.linspace(0,1,f)[:,None]; q[-f:] *= np.linspace(1,0,f)[:,None]; p = int(t*SR); L = min(len(q), N-p); V[p:p+L] += q[:L]
    b = 480; env = np.abs(V).max(1); act = np.zeros(N//b+1, np.float32); e = env[:N//b*b].reshape(-1, b).max(1); act[:len(e)] = e > .02
    act = np.convolve(np.maximum.reduce([np.roll(act, j) for j in range(-10, 22)]), np.ones(25)/25, 'same'); dk = np.repeat(act, b)[:N, None]
    for f, off, t0, t1, v, fi, fo in mu:
        x = dec(f)[int(off*SR):]; p = int(t0*SR); L = min(len(x), int((t1-t0)*SR), N-p); x = x[:L]*v*music_gain; a, z = max(1, int(fi*SR)), max(1, int(fo*SR)); x[:a] *= np.linspace(0,1,a)[:,None]; x[-z:] *= np.linspace(1,0,z)[:,None]; M[p:p+L] += x
    C = {}
    for sh in shots:
        for q, n, v in sh.sfx:
            if n not in C: x = dec(snd(n)); C[n] = x/max(1e-4, np.abs(x).max())
            p = max(0, int((sh.t+q)*SR)); L = min(len(C[n]), N-p, int((sh.end-sh.t-q+.2)*SR) if n in cut else 10**9)
            if L <= 0: continue
            y = C[n][:L]*v*sfx_gain; z = min(L, int(.12*SR)); y[-z:] = y[-z:]*np.linspace(1,0,z)[:,None]; X[p:p+L] += y
    Y = V+M*(1-duck*dk)+X*(1-.25*dk); raw = Y.astype(np.float32).tobytes(); I = ['ffmpeg','-y','-hide_banner','-f','f32le','-ar',str(SR),'-ac','2','-i','-']
    r = subprocess.run(I+['-af','ebur128','-f','null','-'], input=raw, capture_output=True).stderr.decode(); lu = float([l for l in r.splitlines() if 'I:' in l][-1].split()[1])
    subprocess.run(I+['-af',f'volume={lufs-lu}dB,alimiter=limit=0.84:attack=4:release=90:level=disabled','-ar',str(SR),'-c:a','aac','-b:a','192k',out], input=raw, capture_output=True, check=True)
