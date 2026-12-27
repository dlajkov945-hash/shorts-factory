"""Нарезка листов raw/*.png -> cut/*.webp, фоны -> bg/*.jpg. Запускать из stories/lampa."""
import numpy as np, cv2
from PIL import Image
def cells(n, c, r, names):
    im = np.array(Image.open(f'raw/{n}.png').convert('RGBA')); print(n, im.shape, 'alpha0', (im[..., 3] == 0).mean().round(2)); im[im[..., 3] < 40] = 0
    H, W = im.shape[:2]; a = (im[..., 3] > 60).astype(np.uint8); N, L, st, ce = cv2.connectedComponentsWithStats(cv2.dilate(a, np.ones((7, 7)))); g = {}
    for i in range(1, N):
        if st[i][4] > 150: g.setdefault((min(r-1, int(ce[i][1]/H*r)), min(c-1, int(ce[i][0]/W*c))), []).append(i)
    for (y, x), ids in sorted(g.items()):
        nm = names[y*c+x]; m = np.isin(L, ids); ys, xs = np.where(m&(a > 0)); o = im.copy(); o[~m] = 0; o = o[ys.min():ys.max()+1, xs.min():xs.max()+1]
        Image.fromarray(o).save(f'cut/{nm}.webp', quality=95); print(' ', nm, o.shape[1], o.shape[0], len(ids))
cells('mom', 4, 2, ['m_bags', 'm_boot', 'm_back', 'm_stretch', 'M_tired', 'M_eyes', 'M_say', 'M_joy'])
cells('boy', 4, 2, ['b_up', 'b_stool', 'b_stand', 'b_wash', 'b_plate', 'B_up', 'B_sad', 'B_point'])
cells('folk', 2, 2, ['seller', 'sofa', 'fish_wide', 'fish_blind'])
cells('bed', 2, 1, ['bed_read', 'bed_sleep'])
for n in ('yard', 'hall', 'kitchen', 'room'): Image.open(f'raw/{n}.png').convert('RGB').save(f'bg/{n}.jpg', quality=94)
# продавщица и рыбак слиплись: режем по строке
im = np.array(Image.open('raw/folk.png').convert('RGBA')); im[im[..., 3] < 40] = 0
def box(o, nm):
    ys, xs = np.where(o[..., 3] > 60); Image.fromarray(o[ys.min():ys.max()+1, xs.min():xs.max()+1]).save(f'cut/{nm}.webp', quality=95)
s = Image.open('cut/seller.webp').convert('RGBA'); s = np.array(s)
box(s[:397].copy(), 'seller'); box(s[399:].copy(), 'fish_wide')
# мальчик у раковины: убираем нарисованную тумбу, раковина есть на фоне
b = np.array(Image.open('cut/b_wash.webp').convert('RGBA')); k = 4; m = np.zeros((b.shape[0]*k, b.shape[1]*k), np.uint8); q = k/2.5
P = lambda pts, v: cv2.fillPoly(m, [np.int32(np.array(pts)*q)], v)
P([(60,0),(420,0),(420,325),(462,340),(462,480),(430,500),(306,506),(304,560),(306,800),(314,842),(358,842),(358,1035),(60,1035),(64,842),(128,836),(126,800),(120,770),(130,560),(130,452),(76,440),(60,300)], 255)
P([(122,903),(278,903),(286,958),(114,958)], 0); P([(128,976),(288,976),(290,1000),(152,1006)], 0); P([(210,600),(212,600),(208,790),(212,840),(206,840)], 255)
m = cv2.resize(m, (b.shape[1], b.shape[0]), interpolation=cv2.INTER_AREA); b[..., 3] = (b[..., 3].astype(int)*m//255).astype(np.uint8); box(b, 'b_wash')
