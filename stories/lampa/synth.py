"""Звуки кодом: щелчок выключателя, звон тарелки, скрип лампы, гул лампы."""
import numpy as np, subprocess
SR = 48000; R = np.random.default_rng(3)
def save(n, x):
    x = x/np.abs(x).max()*.89; subprocess.run(['ffmpeg','-y','-v','error','-f','f32le','-ar',str(SR),'-ac','1','-i','-','-b:a','192k',f'snd/{n}.mp3'], input=x.astype(np.float32).tobytes(), check=True)
def t(d): return np.arange(int(d*SR))/SR
def tick(f, dec, a):
    q = t(.12); return a*(np.sin(2*np.pi*f*q)*np.exp(-q*dec)+.7*np.sin(2*np.pi*f*2.71*q)*np.exp(-q*dec*1.6)+.8*R.normal(size=len(q))*np.exp(-q*900))
x = np.zeros(int(.3*SR))
for p, f, d, a in ((0, 1500, 130, .55), (.022, 950, 70, 1.), (.024, 210, 45, .8)): y = tick(f, d, a); i = int(p*SR); x[i:i+len(y)] += y
save('click', x)
q = t(1.1); x = R.normal(size=len(q))*np.exp(-q*60)*1.2
for i in range(26):
    p = 0 if i < 9 else R.uniform(.03, .42); f = R.uniform(1800, 7800); a = R.uniform(.2, .8)*(1 if p == 0 else .55); k = int(p*SR); z = t(1.1)[:len(q)-k]; x[k:] += a*np.sin(2*np.pi*f*z)*np.exp(-z*R.uniform(14, 40))
save('plate', x)
q = t(.32); f = 900+500*np.sin(np.pi*q/.32)+40*np.sin(2*np.pi*31*q); x = np.sign(np.sin(2*np.pi*np.cumsum(f)/SR))*.25+np.sin(2*np.pi*np.cumsum(f)/SR); x *= np.sin(np.pi*q/.32)**1.5*(.6+.4*np.sin(2*np.pi*43*q)); save('squeak', x)
q = t(4); save('hum', (np.sin(2*np.pi*100*q)+.5*np.sin(2*np.pi*200*q)+.25*np.sin(2*np.pi*300*q))*np.minimum(1, q*8)*np.minimum(1, (4-q)*4)+.05*R.normal(size=len(q)))
q = t(2.2); n = R.normal(size=len(q)); w = np.convolve(n, np.ones(6)/6, 'same')-np.convolve(n, np.ones(60)/60, 'same'); save('water', w*(.75+.25*np.sin(2*np.pi*2.3*q))*np.minimum(1, q*6)*np.minimum(1, (2.2-q)*5))
