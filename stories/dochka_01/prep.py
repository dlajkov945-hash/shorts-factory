"""Готовит листы: EP=/home/claude/ep01 python3 prep.py (скачает модель глубины 99 МБ). Потом EP=... python3 film.py --all out.mp4. В EP скопировать vo и snd."""
import sys; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','engine')); from film3d import *
HERE=os.path.dirname(os.path.abspath(__file__)); EP=os.environ['EP']; os.makedirs(EP+'/sh',exist_ok=True); ON=EP+'/depth.onnx'
if not os.path.exists(ON): subprocess.check_call(['curl','-sfL','-o',ON,'https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx'])
T={'d_happy':(.18,.12,.88,.48),'d_shock':(.15,.18,.92,.68),'z_close':(.2,.18,.9,.52),'d_dream':(.3,.12,.8,.45),'f_close':(.18,.12,.85,.5),'m_close':(.25,.2,.8,.55),'i_close':(.1,.15,.8,.6),'j_close':(.25,.12,.75,.42),'m_laugh':(.2,.12,.8,.52),'d_enter':(.25,.12,.8,.45),'f_paper':(.25,.08,.72,.33),'d_final':(.12,.1,.88,.58),'m_shock':(.15,.18,.85,.55)}
for n in ['d_happy','d_shock','z_close','d_dream','f_close','m_close','i_close','j_close','m_laugh','d_enter','f_paper','d_final','m_shock','tray','m_dream','run','d_hurt','turn','gap','ticket','hug','boat','hands','stairs','fist']:
    if not os.path.exists(f'{HERE}/raw/{n}.jpg'): print('нет',n); continue
    k='talk' if n in T else 'pose' if n in('tray','m_dream','run','d_hurt','turn') else 'single'
    prep(f'{HERE}/raw/{n}.jpg',f'{EP}/sh/{n}.npz',k,ON,T.get(n)); print(n,end=' ',flush=True)

prep(f'{HERE}/raw/m_shock.jpg',f'{EP}/sh/m_palm.npz','pose',ON)
