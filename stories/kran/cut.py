"""Нарезка листов деталей по связным областям прозрачности -> cut/*.webp"""
import numpy as np, cv2, sys
from PIL import Image
def parts(n, names, key, amin=600):
    im = np.array(Image.open(f'raw/{n}.png').convert('RGBA')); a = im[..., 3]
    k = cv2.dilate((a > 60).astype(np.uint8), np.ones((7, 7))); c, L, st, ce = cv2.connectedComponentsWithStats(k)
    b = sorted([i for i in range(1, c) if st[i][4] > amin], key=lambda i: key(st[i])); print(n, [tuple(st[i]) for i in b])
    for i, nm in zip(b, names):
        x, y, w, h, _ = st[i]; q = im[y:y+h, x:x+w].copy(); q[L[y:y+h, x:x+w] != i] = 0
        yy, xx = np.where(q[..., 3] > 60); q = q[yy.min():yy.max()+1, xx.min():xx.max()+1]; Image.fromarray(q).save(f'cut/{nm}.webp', quality=95); print(nm, q.shape)
if __name__ == '__main__':
    parts('crane', ['mast', 'jib', 'cjib', 'cab', 'hook'], lambda s: (0 if s[0] < 100 else 1, s[1]//40, s[0]))
    parts('derr', ['r_base', 'b_base', 'w_base', 'r_boom', 'b_boom', 'w_boom'], lambda s: (s[1]//400, s[0]))
    parts('heli', ['heli', 'hand'], lambda s: s[0])
