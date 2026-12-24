"""Нарезка: листы -> cut/*.webp. Рука: ладонь и 4 пальца отдельными слоями одного размера (пальцы двигает код), плюс размытые тени."""
import numpy as np, cv2, json
from PIL import Image
def cells(n, c, r, names):
    im = np.array(Image.open(f'raw/{n}.png').convert('RGBA')); im[im[..., 3] < 90] = 0
    H, W = im.shape[:2]
    a = (im[..., 3] > 60).astype(np.uint8); k = cv2.dilate(a, np.ones((9, 9))); N, L, st, ce = cv2.connectedComponentsWithStats(k); g = {}
    for i in range(1, N):
        if st[i][4] > 400: g.setdefault((min(r-1, int(ce[i][1]/H*r)), min(c-1, int(ce[i][0]/W*c))), []).append(i)
    for (y, x), ids in sorted(g.items()):
        nm = names[y*c+x]; m = np.isin(L, ids)&(a > 0); ys, xs = np.where(m); o = im.copy(); o[~m] = 0; o = o[ys.min():ys.max()+1, xs.min():xs.max()+1]
        if nm == 'tea':
            cy, cx = 262-ys.min(), 239-xs.min(); mk = np.zeros(o.shape[:2], np.uint8); cv2.circle(mk, (cx, cy), 31, 255, -1)
            q = cv2.inpaint(o[..., :3].copy(), mk, 5, cv2.INPAINT_TELEA); o[..., :3] = q; cv2.circle(o, (cx, cy), 22, (150, 146, 140, 255), -1, cv2.LINE_AA); cv2.circle(o, (cx, cy), 22, (70, 66, 62, 255), 2, cv2.LINE_AA); cv2.circle(o, (cx-6, cy-7), 6, (205, 202, 196, 255), -1, cv2.LINE_AA)
        Image.fromarray(o).save(f'cut/{nm}.webp', quality=95); print(nm, o.shape[1], o.shape[0])
cells('granny', 3, 2, ['g_side', 'g_down', 'g_shout', 'g_smug', 'g_wait', 'g_point'])
cells('props', 3, 2, ['tea', 'cat_sleep', 'cat_eye', 'cat_shock', 'cat_paw', 'jam'])
# пальцы: основание слева, справа, кончик справа, кончик слева (координаты листа)
F = {'h': (40, [[(206,478),(253,490),(150,712),(62,690)], [(253,490),(334,487),(246,768),(166,752)], [(334,487),(428,487),(390,785),(300,785)], [(428,487),(521,520),(562,752),(474,768)]]),
     'b': (825, [[(962,492),(1006,494),(935,705),(845,682)], [(1010,500),(1092,512),(1052,765),(955,748)], [(1092,512),(1188,515),(1172,782),(1080,782)], [(1202,512),(1302,548),(1330,755),(1236,772)]])}
SH = np.array(Image.open('raw/hands.png').convert('RGBA')); SH[SH[..., 3] < 40] = 0; W = 680; meta = {}
for k, (x0, fs) in F.items():
    im = SH[:, x0:x0+W].copy()
    if im.shape[1] < W: im = np.pad(im, ((0, 0), (0, W-im.shape[1]), (0, 0)))
    palm = np.ones(im.shape[:2], np.uint8)*255; meta[k] = []
    for i, q in enumerate(fs):
        q = [(x-x0, y) for x, y in q]; bl, br, tr, tl = [np.array(p, float) for p in q]; d = ((tl+tr)-(bl+br))/2; d /= np.linalg.norm(d)
        # внешний контур пальца пошире, чтобы вошла обводка
        side = np.array([br-bl, tr-tl]); sb, st_ = side[0]/np.linalg.norm(side[0]), side[1]/np.linalg.norm(side[1])
        poly = np.array([bl-sb*(4 if i else 14)-d*10, br+sb*(4 if i < 3 else 6)-d*10, tr+st_*8+d*22, tl-st_*8+d*22])
        m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [np.round(poly*16).astype(np.int32)], 255, cv2.LINE_AA, 4)
        o = im.copy(); yy, xx = np.mgrid[0:im.shape[0], 0:im.shape[1]]; b0 = (bl+br)/2; nb = np.array([-(br-bl)[1], (br-bl)[0]])/np.linalg.norm(br-bl)
        ramp = np.clip(((xx-b0[0])*nb[0]+(yy-b0[1])*nb[1]+9)/16, 0, 1)  # плавный шов у костяшки
        o[..., 3] = (o[..., 3].astype(np.float32)*m/255*ramp).astype(np.uint8)
        N, L, st, _ = cv2.connectedComponentsWithStats((o[..., 3] > 30).astype(np.uint8)); b = 1+np.argmax(st[1:, 4]); o[(L != b)] = 0
        Image.fromarray(o).save(f'cut/{k}_f{i}.webp', quality=95); s = Image.fromarray(np.dstack([np.zeros_like(im[..., :3]), cv2.GaussianBlur(o[..., 3], (0, 0), 9)])); s.save(f'cut/{k}_s{i}.webp', quality=80)
        inner = (o[..., 3] > 8).astype(np.uint8); keep = np.zeros_like(m); kp = np.array([bl-sb*20-d*30, br+sb*20-d*30, br+sb*20+d*16, bl-sb*20+d*16]); cv2.fillPoly(keep, [np.round(kp).astype(np.int32)], 255)
        palm[(cv2.dilate(inner, np.ones((3, 3))) > 0)&(keep == 0)] = 0
        meta[k].append([list(map(float, p)) for p in (bl, br, tr, tl)])
    o = im.copy(); o[..., 3] = np.minimum(o[..., 3], palm); N, L, st, _ = cv2.connectedComponentsWithStats((o[..., 3] > 30).astype(np.uint8)); o[L != 1+np.argmax(st[1:, 4])] = 0
    Image.fromarray(o).save(f'cut/{k}_palm.webp', quality=95); Image.fromarray(np.dstack([np.zeros_like(im[..., :3]), cv2.GaussianBlur(o[..., 3], (0, 0), 9)])).save(f'cut/{k}_spalm.webp', quality=80)
json.dump(meta, open('cut/hand.json', 'w'))
for n in ('kitchen', 'typist'): Image.open(f'raw/{n}.png').convert('RGB').save(f'bg/{n}.jpg', quality=93)
