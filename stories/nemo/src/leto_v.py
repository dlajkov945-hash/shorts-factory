import numpy as np,struct,subprocess,sys,cv2
sys.path.insert(0,'lib');from txt import layer
layer('lt_1','Смотри только на точку 15 секунд\nи увидишь лето',50,650,shadow=255)
layer('lt_2','Не отводи глаз',50,650,shadow=255);layer('lt_3','Держись, ещё чуть-чуть',50,650,shadow=255)
layer('lt_4','Картинка чёрно-белая\nЦвет дорисовал твой мозг',50,650,shadow=255)
layer('lt_5','А вот настоящие цвета\nСовпало?',50,650,shadow=255)
def L(n):
    b=open(f'txt/{n}.l','rb').read();w,h=struct.unpack('ii',b[:8]);return np.frombuffer(b[8:],np.uint8).reshape(h,w,4).astype(np.float32)
Y={n:L(n) for n in('lt_1','lt_2','lt_3','lt_4','lt_5','wm')}
def put(f,l,cx,cy,a):
    if a<=.002:return
    h,w=l.shape[:2];x,y=int(cx-w/2),int(cy-h/2);x0=max(0,-x);x1=min(w,1080-x);r=f[y:y+h,x+x0:x+x1].astype(np.float32);k=l[:,x0:x1,3:]/255*a;f[y:y+h,x+x0:x+x1]=(r+(l[:,x0:x1,:3]-r)*k+.5).astype(np.uint8)
N=np.load('txt/leto_n.npy');G=np.load('txt/leto_g.npy');K=np.load('txt/leto_c.npy')
D=26;FPS=30;DX,DY=640,850
sm=lambda a,b,x:(lambda t:t*t*(3-2*t))(np.clip((x-a)/(b-a),0,1))
def frame(t):
    if t<15:f=N.copy()
    elif t<22.3:f=G.copy()
    else:
        k=float(sm(22.3,23.0,t));f=cv2.addWeighted(G,1-k,K,k,0)
    if t<22.3:
        S=8;c=(DX*S,DY*S)
        if t<15:
            cv2.circle(f,c,46*S,(0,0,0),9,cv2.LINE_AA,3);cv2.ellipse(f,c,(46*S,46*S),-90,0,360*(1-t/15),(255,255,255),7,cv2.LINE_AA,3)
        cv2.circle(f,c,15*S,(0,0,0),-1,cv2.LINE_AA,3);cv2.circle(f,c,10*S,(255,255,255),-1,cv2.LINE_AA,3)
    put(f,Y['lt_1'],540,190,1-sm(4.6,5.0,t));put(f,Y['lt_2'],540,190,sm(5.6,6,t)*(1-sm(8.4,8.8,t)));put(f,Y['lt_3'],540,190,sm(10.2,10.6,t)*(1-sm(13.6,14,t)))
    put(f,Y['lt_4'],540,190,sm(18.4,18.8,t)*(1-sm(22.1,22.4,t)));put(f,Y['lt_5'],540,190,sm(23,23.4,t));put(f,Y['wm'],950,1864,1);return f
if len(sys.argv)>1:
    cv2.imwrite('prev/lt.jpg',cv2.resize(np.hstack([frame(t) for t in(0,7,14.9,16,20,25)])[...,::-1],None,fx=.35,fy=.35,interpolation=cv2.INTER_AREA));sys.exit()
p=subprocess.Popen('ffmpeg -y -loglevel error -f rawvideo -pix_fmt rgb24 -s 1080x1920 -r 30 -i - -i snd/leto.wav -c:v libx264 -preset medium -crf 14 -pix_fmt yuv420p -vf scale=out_color_matrix=bt709:out_range=tv -color_primaries bt709 -color_trc bt709 -colorspace bt709 -c:a aac -b:a 256k -shortest -movflags +faststart out/leto.mp4'.split(),stdin=subprocess.PIPE)
for i in range(D*FPS):p.stdin.write(frame(i/FPS).tobytes())
p.stdin.close();p.wait()
