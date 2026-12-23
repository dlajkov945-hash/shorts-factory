"""Листы 2x2 (рот закрыт, приоткрыт, широко, глаза закрыты) -> bg/<имя>0..3.jpg: меняются только губы и глаза, остальное из первого кадра"""
import cv2, numpy as np, sys, os
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE+'/../../engine'); import film3d as F
W, H = F.W, F.H
def sheet(n, face, eye=.55):
    im = cv2.imread(f'{HERE}/raw/{n}.jpg'); h, w = im.shape[0]//2, im.shape[1]//2; q = 10
    C = [cv2.resize(im[y*h+q:(y+1)*h-q, x*w+q:(x+1)*w-q], (W, H), interpolation=cv2.INTER_CUBIC) for y in (0, 1) for x in (0, 1)]; C = [C[0]]+[F.align(C[0], c) for c in C[1:]]
    x0, y0, x1, y1 = [int(v*s) for v, s in zip(face, (W, H, W, H))]; cv2.imwrite(f'{HERE}/bg/{n}0.jpg', C[0], [1, 93])
    for i in (1, 2, 3):
        m = F.dmask(C[0], C[i]); f = np.zeros_like(m); ym = int(y0+(y1-y0)*eye); f[(y0 if i == 3 else ym):(ym if i == 3 else y1), x0:x1] = 1; m = cv2.dilate(m*f, cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (45, 45)))
        m = cv2.GaussianBlur(m.astype(np.float32), (0, 0), 13)[..., None]; print(n, i, float(m.mean())); cv2.imwrite(f'{HERE}/bg/{n}{i}.jpg', (C[0]*(1-m)+C[i]*m).astype(np.uint8), [1, 93])
def single(n): cv2.imwrite(f'{HERE}/bg/{n}.jpg', cv2.resize(cv2.imread(f'{HERE}/raw/{n}.jpg'), (1296, 2304), interpolation=cv2.INTER_LANCZOS4), [1, 93])
if __name__ == '__main__':
    a = sys.argv[1:]
    if not a or 'op' in a: sheet('op', (.22, .12, .78, .52), .50)
    if not a or 'ba' in a: sheet('ba', (.30, .16, .72, .42), .52)
    if not a or 'li' in a: sheet('li', (.28, .12, .60, .36), .58)
    for n in ('wide', 'roof', 'yard', 'hands', 'exit'): single(n)
    # дом отдельно, для второго дома в финале; лицо крановщика в окошко кабины
    im = cv2.imread(f'{HERE}/bg/wide.jpg'); k = 1296/500; P = (np.array([[172,366],[330,366],[341,398],[338,692],[160,692],[160,398]])*k).astype(np.int32); m = np.zeros(im.shape[:2], np.uint8); cv2.fillPoly(m, [P], 255); m = cv2.GaussianBlur(m, (0, 0), 1.2)
    x, y, w, h = cv2.boundingRect(P); cv2.imwrite(f'{HERE}/cut/house.webp', np.dstack([im, m])[y:y+h, x:x+w])
    o = cv2.imread(f'{HERE}/bg/op0.jpg')[60:920, 250:900]; cv2.imwrite(f'{HERE}/cut/face.webp', np.dstack([o, np.full(o.shape[:2], 255, np.uint8)]))
