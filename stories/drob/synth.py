"""Свои звуки кодом: стук пальца по столу (4 тона), звон ложки, клавиша машинки"""
import numpy as np, subprocess
SR = 48000; R = np.random.default_rng(3)
def save(n, x):
    x = x/np.abs(x).max()*.9; subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','192k',f'snd/{n}.mp3'], input=np.concatenate([x, np.zeros(2400)]).astype(np.float32).tobytes(), check=True)
def lp(x, k): return np.convolve(x, np.ones(k)/k, 'same')
t = np.arange(int(.16*SR))/SR
for i, f in enumerate((205, 188, 172, 230)):
    x = np.sin(2*np.pi*f*t*(1+.25*np.exp(-t*90)))*np.exp(-t*42)+.5*np.sin(2*np.pi*f*2.7*t)*np.exp(-t*75)+.8*lp(R.normal(size=len(t)), 9)*np.exp(-t*260); save(f'tap{i}', x)
t = np.arange(int(.7*SR))/SR
for i, f in enumerate((3150, 3620)): save(f'ting{i}', sum(a*np.sin(2*np.pi*f*k*t)*np.exp(-t*d) for k, a, d in ((1, 1, 9), (1.51, .5, 14), (2.33, .3, 22))))
t = np.arange(int(.09*SR))/SR
save('key', R.normal(size=len(t))*np.exp(-t*130)+.7*np.sin(2*np.pi*420*t)*np.exp(-t*60)+.4*np.sin(2*np.pi*2100*t)*np.exp(-t*90))
