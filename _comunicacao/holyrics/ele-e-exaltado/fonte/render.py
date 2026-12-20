# Quadros de entrada (src.rgb), gerados antes com:
# ffmpeg -i flow-original.mp4 -an -vf "minterpolate=fps=72:mi_mode=mci:mc_mode=aobmc:me_mode=bidir:vsbmc=1,scale=1920:1080:flags=lanczos,eq=contrast=1.04:saturation=1.06:gamma=1.02,colorbalance=bs=0.04:bm=0.02:rh=0.03" -f rawvideo -pix_fmt rgb24 src.rgb
# Uso: python3 render.py saida.mp4
import numpy as np, subprocess, sys
from PIL import Image
W,H=1920,1080; N=283; FPS=30; T=24; M=FPS*T
src=np.memmap('src.rgb',np.uint8,'r',shape=(N,H,W,3))
def rgba(p):
    a=np.asarray(Image.open(p).convert('RGBA'),np.float32); return a[...,:3],a[...,3:]/255
shc,sha=rgba('shade.png'); glc,gla=rgba('glow.png')
L=np.asarray(Image.open('logo_s.png').convert('RGBA'),np.float32); lh,lw=L.shape[:2]; ly,lx=H-lh-40,W-lw-48
out=sys.argv[1]
p=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','rgb24','-s',f'{W}x{H}','-r',str(FPS),'-i','-',
 '-vf','vignette=PI/5,noise=alls=3:allf=t','-c:v','libx264','-preset','slow','-crf','19','-pix_fmt','yuv420p','-movflags','+faststart',out],stdin=subprocess.PIPE)
for i in range(M):
    ph=i/M
    t=(1-np.cos(2*np.pi*ph))/2*(N-1)
    a=int(t); b=min(a+1,N-1); f=t-a
    fr=src[a].astype(np.float32)*(1-f)+src[b].astype(np.float32)*f
    fr=fr*(1-sha)+shc*sha
    br=0.82+0.18*np.sin(2*np.pi*ph*2)  # respira 2x por loop (12 s)
    ga=gla*br; fr=fr*(1-ga)+glc*ga
    reg=fr[ly:ly+lh,lx:lx+lw]; la=L[...,3:]/255; fr[ly:ly+lh,lx:lx+lw]=reg*(1-la)+L[...,:3]*la
    p.stdin.write(np.clip(fr,0,255).astype(np.uint8).tobytes())
    if i%120==0: print(i,flush=True)
p.stdin.close(); p.wait()
