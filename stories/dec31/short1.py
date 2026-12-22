"""Вертикальный тизер к длинной истории. short1.py --all out.mp4 | --sheet file | --seg a b file"""
import sys, os; sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import film as F0
from film import *
SH = json.load(open(f'{D}/vo/wh_sh1.json'))['sh1']
CL2 = [('sh1',0,7.95,.05),('sh1',8.42,16.55,.12),('dad',2.12,3.42,.25),('sh1',17.4,31.04,1.0)]
TL2 = []; _q = .0
for s_, i_, o_, g_ in CL2: TL2.append((s_, i_, o_, _q)); _q += o_-i_+g_
D2 = _q
def b(x, src='sh1'):
    for s, i, o, t in TL2:
        if s == src and i-.3 <= x <= o+.05: return max(0, t+x-i)
    raise ValueError(x)
WORDS = 'Ты сбросил звонок отца тысячу раз подряд, потому что застрял в 31 декабря, и этот день повторяется снова и снова Одна и та же минута Под окном орёт сигнализация, звонит папа, сброс Но сегодня ты впервые берёшь трубку И тут ты слышишь За его голосом орёт сигнализация Та самая, которая прямо сейчас орёт у тебя под окном Ты подходишь к окну И видишь, кто все эти дни сидел внизу на лавочке'.split()
assert len(WORDS) == len(SH), (len(WORDS), len(SH))
GR = []; cur = []; k0 = 0
for i, q in enumerate(WORDS):
    if cur and (q[0].isupper() or cur[-1].endswith(',') or len(cur) == 4 or len(' '.join(cur+[q])) > 23): GR.append((b(SH[k0][1]), ' '.join(cur).rstrip(','))); cur = []
    if not cur: k0 = i
    cur.append(q)
GR.append((b(SH[k0][1]), ' '.join(cur)))
def caps(c, F, sh, lt, dur):
    t = sh.t+lt
    for i, (t0, tx) in enumerate(GR):
        t1 = GR[i+1][0] if i+1 < len(GR) else D2
        if t0 <= t < min(t1, t0+1.9):
            if b(16.55)+.05 < t < b(17.4)-.05: return
            u = back((t-t0)/.18); y = F.H*(.18 if sh.bg == 'in_phone' else .74); s = 58
            while font('black', s).measureText(tx) > F.W*.88: s -= 6
            c.save(); c.translate(F.W/2, y); c.scale(.8+.2*u, .8+.2*u); F.text(c, tx, 0, 0, s, 'black', '#ffffff', stroke='#0b1024', sw=s*.2, shadow=1); c.restore()
S2 = []
def ad(t, *p, **k): k['ui'] = list(k.get('ui', []))+[caps]; S2.append(Shot(t, *p, **k))
ad(0, 'in_phone', ((.5,.5,1.0),(.5,.5,1.12)), fx=[phone('missed')], fxv=.498, sfx=[(0,'phone',.5),(0,'boom',.4)])
ad(b(1.96), 'bg_room', ((.5,.42,1.2),(.5,.4,1.35)), sp=[Sp('hero_face_1',.5,1.12,.86,shadow=False,tint=COLD,blink='hero_face_2')], trans='punch', fxv=.5)
ad(b(3.24), '#0b1024', ui=[snow(110,.2), big('31', .1, size=322, y=.47), big('ДЕКАБРЯ', .3, size=143, y=.56, color='#ffcf6a')], trans='flash', sfx=[(0,'bell',.7)], vig=.3)
for i, (n, x) in enumerate(((1,5.9),(2,6.45),(300,6.95),(1000,7.45))):
    ad(b(x), 'in_alarm', ((.4875,.5,1.0),(.4875,.5,1.06)), fx=[hands(.4875,.505,300,7,0,shake=9)], ui=[big(str(n), 0, size=186, y=.24, color='#ffcf3a'), big('ДЕНЬ', 0, size=77, y=.175, color='#ffffff')], trans='punch', shake=1.4, sfx=[(0,'clock' if i == 0 else 'swish',.4)], fxv=.4875)
ad(b(8.44), 'in_alarm', ((.4875,.5,1.05),(.4875,.5,1.25)), fx=[hands(.4875,.505,300,14,20)], ui=[big('14:20', .1, size=161, y=.185, f_='wide', color='#ffffff')], fxv=.4875, sfx=[(0,'tick',.7)])
ad(b(10.14), 'bg_yard', ((.8,.6,1.15),(.8,.6,1.3)), fx=[carlights(YL)], ui=[snow(80)], trans='punch', fxv=.85, sfx=[(0,'alarmcar',.35)])
ad(b(11.96), 'in_phone', ((.5,.5,1.),(.5,.5,1.1)), fx=[phone('call', b(13.28)-b(11.96))], trans='punch', fxv=.498, sfx=[(0,'phone',.6),(b(13.28)-b(11.96),'notify',.6)])
ad(b(14.38), 'bg_room', ((.5,.45,1.1),(.5,.42,1.3)), sp=[Sp('hero_med_1',.5,1.02,.84,shadow=False,tint='#d4dcf0',enter='up')], fxv=.5, trans='punch')
ad(b(2.12,'dad')-.05, 'in_phone', ((.5,.5,1.),(.5,.5,1.12)), fx=[phone('talk')], ui=[big('Сынок, ты дома?', .05, size=119, y=.18, color='#fff3d6')], fxv=.498, sfx=[(0,'alarmcar_ph',.16)])
ad(b(17.4)-.1, 'bg_room', ((.5,.42,1.2),(.5,.38,1.6)), sp=[Sp([(0,'hero_med_1'),(.75,'hero_med_2')],.5,1.02,.84,shadow=False,tint='#d4dcf0')], fxv=.5, sfx=[(.7,'heart',.8)])
ad(b(19.5), 'in_phone', ((.5,.5,1.05),(.5,.42,1.7)), fx=[phone('talk')], fxv=.498, sfx=[(0,'alarmcar_ph',.4)])
ad(b(21.92), 'bg_room', ((.45,.45,1.05),(.45,.4,1.5)), sp=[winflash, Sp('hero_full2_7',.45,.98,.66,tint='#b0b8d4')], fxv=.45, trans='punch', sfx=[(0,'alarmcar',.4)])
ad(b(26.0), 'bg_room', ((.45,.4,1.6),(.45,.33,2.2)), sp=[winflash, Sp('hero_full2_7',.45,1.1,.95,tint='#98a0c0',move=[(0,.45,1.12),(1.5,.45,1.2)],walk=True)], fxv=.45, sfx=[(0,'heart',.8),(1,'heart',.8)])
ad(b(27.95), 'in_top', ((.6,.45,1.1),(.6,.40,2.5)), ui=[snow(60), big('ВСЯ ИСТОРИЯ', b(30.3)-b(27.95), size=130, y=.15, color='#ffcf3a'), big('на канале', b(30.3)-b(27.95)+.12, size=119, y=.205)], fxv=.6, sfx=[(0,'boom',.6)])
S2.sort(key=lambda q: q.t); S2[-1].end = D2
def film2(): return Film(S2, A, W=1080, H=1920)
if __name__ == '__main__':
    v = sys.argv
    if v[1] == '--seg': film2().render(v[4], float(v[2]), float(v[3]), crf=18)
    elif v[1] == '--sheet':
        f = film2(); ts = [s.t+min((s.end-s.t)*.6, 1.3) for s in S2]; im = Image.new('RGB', (9*210, ((len(ts)+8)//9)*373))
        for i, t in enumerate(ts): im.paste(f.still(t, w=210), (i%9*210, i//9*373))
        im.save(v[2]); print(D2)
    elif v[1] == '--all':
        F0.CL, F0.TL, F0.S, F0.DUR = CL2, TL2, S2, D2; F0.film = film2; F0.MU = [('m_reveal',4.5,0,D2,1.0,.05,.3)]; F0.PHONE_ALL = True
        F0.mix(v[2]+'.m4a'); render_parallel(os.path.abspath(__file__), D2, v[2]+'.v.mp4', n=1); subprocess.check_call(['ffmpeg','-y','-v','error','-i',v[2]+'.v.mp4','-i',v[2]+'.m4a','-c','copy','-shortest','-movflags','+faststart',v[2]])
