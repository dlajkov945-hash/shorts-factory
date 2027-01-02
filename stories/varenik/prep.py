"""Нарезка: стол, тесто (ровная яркость), кот 4 позы, стакан, лапа, рука с ножом, конверт, бабушка в фартуке 4 позы; дед из sahar, кухня из pirog."""
import numpy as np, cv2, os, shutil
from PIL import Image
os.chdir(os.path.dirname(os.path.abspath(__file__)))
t = np.array(Image.open('raw/table.png').convert('RGB').resize((1080, 1920), Image.LANCZOS)).astype(np.float32); yy = np.arange(1920)[:, None, None]; t = t*1.25+6; t *= 1-.62*np.exp(-((yy-415)/120)**4); Image.fromarray(t.clip(0, 255).astype(np.uint8)).save('bg/table.jpg', quality=93)
shutil.copy('../pirog/bg/kitchen.jpg', 'bg/kitchen.jpg')
d = np.array(Image.open('raw/dough.png').convert('RGB')).astype(np.float32); lo = cv2.GaussianBlur(d, (0, 0), 90); d = (d-lo)*1.1+np.array([238, 212, 164]); Image.fromarray(d.clip(0, 255).astype(np.uint8)).save('bg/dough.jpg', quality=94)
def key(f):
    im = Image.open(f'raw/{f}.png').convert('RGBA'); a = np.array(im).astype(np.float32)
    if (a[..., 3] < 20).mean() > .2: a[a[..., 3] < 90] = 0; return a
    r, g, b = a[..., 0], a[..., 1], a[..., 2]; k = g-np.maximum(r, b); al = np.clip(1-(k-50)/90, 0, 1); a[..., 1] = np.where(k > 0, np.maximum(r, b)+np.minimum(k, 0)+np.where(al > .97, k*.9, 0), g); a[..., 3] = al*255; return a
def cells(f, names):
    a = key(f); H, W = a.shape[:2]; m = (a[..., 3] > 60).astype(np.uint8); M, L, st, ce = cv2.connectedComponentsWithStats(cv2.dilate(m, np.ones((7, 7))))
    for i in range(1, M):
        if st[i][4] < 4000: continue
        nm = names[min(1, int(ce[i][1]/H*2))*2+min(1, int(ce[i][0]/W*2))]; q = a.copy(); q[L != i] = 0; ys, xs = np.where((L == i)&(m > 0)); q = q[ys.min():ys.max()+1, xs.min():xs.max()+1]; Image.fromarray(q.clip(0, 255).astype(np.uint8)).save(f'cut/{nm}.webp', quality=95); print(nm, q.shape)
cells('cat', ['c_inno', 'c_smug', 'c_paw', 'c_laugh']); cells('props', ['glass', 'paw', 'knife', 'env']); cells('granny', ['g_env', 'g_point', 'g_glass', 'g_shock'])
for k in ('p_laugh', 'p_sly', 'p_inno'): shutil.copy(f'../sahar/cut/{k}.webp', f'cut/{k}.webp')
