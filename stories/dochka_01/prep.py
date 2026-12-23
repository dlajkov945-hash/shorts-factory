"""Готовит листы: EP=/home/claude/ep01 python3 prep.py [имена] (скачает модель глубины 99 МБ). Потом EP=... python3 film.py --all out.mp4. В EP скопировать vo и snd."""
import sys; sys.path.insert(0,__import__('os').path.join(__import__('os').path.dirname(__import__('os').path.abspath(__file__)),'..','..','engine')); from film3d import *
HERE=os.path.dirname(os.path.abspath(__file__)); EP=os.environ['EP']; os.makedirs(EP+'/sh',exist_ok=True); ON=EP+'/depth.onnx'
if not os.path.exists(ON): subprocess.check_call(['curl','-sfL','-o',ON,'https://huggingface.co/onnx-community/depth-anything-v2-small/resolve/main/onnx/model.onnx'])
T={'d_happy':(.22,.16,.8,.5),'d_shock':(.25,.2,.85,.58),'d_dream':(.3,.1,.72,.32),'z_close':(.3,.13,.8,.37),'f_close':(.25,.2,.8,.5),'f_paper':(.25,.14,.7,.38),'m_close':(.33,.12,.82,.37),'m_laugh':(.26,.2,.9,.57),'i_close':(.35,.14,.8,.43),'j_close':(.32,.12,.72,.35),'d_enter':(.32,.12,.76,.4),'d_final':(.26,.16,.82,.53),'m_say':(.2,.18,.76,.54)}
P=('tray','m_dream','run','d_hurt','turn','m_shock','m_hide','m_cover')
for n in sys.argv[1:] or [f[:-4] for f in sorted(os.listdir(HERE+'/raw')) if f!='cast.jpg']:
    if not os.path.exists(f'{HERE}/raw/{n}.jpg'): print('нет',n); continue
    prep(f'{HERE}/raw/{n}.jpg',f'{EP}/sh/{n}.npz','talk' if n in T else 'pose' if n in P else 'single',ON,T.get(n)); print(n,end=' ',flush=True)
