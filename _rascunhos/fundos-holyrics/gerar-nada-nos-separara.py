import numpy as np, subprocess, sys
W,H=640,360; FPS=30; T=20; N=FPS*T
out=sys.argv[1]; cruz=sys.argv[2]=="1"
y,x=np.mgrid[0:H,0:W].astype(np.float32)
X=(x/W-0.5)*(W/H); Y=y/H-0.5
r=np.sqrt(X*X+Y*Y); ang=np.arctan2(Y,X)
rng=np.random.default_rng(3)
P=rng.random((90,4))
def ss(e0,e1,v): t=np.clip((v-e0)/(e1-e0),0,1); return t*t*(3-2*t)
def frame(i):
    a=2*np.pi*i/N
    # tempestade: ondas em espiral, deformadas, girando (frequências inteiras => loop perfeito)
    w=ang+0.6*np.sin(3*ang+r*7-a)+0.4*np.sin(5*ang-r*11+2*a)
    s=(np.sin(4*w+r*9-a)*0.5+np.sin(7*w-r*15+2*a+1)*0.3+np.sin(11*w+r*23-3*a+2)*0.2)
    s=0.5+0.5*s
    storm=s**2*ss(0.18,0.62,r)
    img=np.zeros((H,W,3),np.float32)+[0.015,0.015,0.03]
    img+=storm[...,None]*np.array([0.16,0.17,0.26])
    img+=(storm**3)[...,None]*np.array([0.10,0.10,0.16])
    # luz central firme, pulsando como um coração
    pulse=0.92+0.08*np.sin(4*a)**2
    glow=np.exp(-(r/0.22)**2)*0.55*pulse+np.exp(-(r/0.45)**2)*0.18
    img+=glow[...,None]*np.array([1.0,0.72,0.38])
    if cruz:
        c=(np.exp(-(X/0.012)**2)*ss(0.34,0.0,np.abs(Y+0.04))*0.9+np.exp(-((Y+0.08)/0.012)**2)*ss(0.2,0.0,np.abs(X))*0.9)
        img+=(c*0.22*pulse)[...,None]*np.array([1.0,0.85,0.6])
    # pontos de luz atraídos ao centro
    for p in P:
        k=1+int(p[2]*2)
        f=(a/(2*np.pi)*k+p[0])%1.0
        rr=0.9*(1-f); th=p[1]*2*np.pi+1.8*(1-f)
        px,py=rr*np.cos(th),rr*np.sin(th)
        d2=(X-px)**2+(Y-py)**2
        br=np.sin(np.pi*f)*(0.5+0.5*p[3])
        img+=(np.exp(-d2/0.00004)*0.9*br)[...,None]*np.array([1.0,0.82,0.5])
    vig=1-0.55*ss(0.4,0.95,r)
    img*=vig[...,None]
    return (np.clip(img,0,1)*255).astype(np.uint8)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
 "-vf","scale=1920:1080:flags=bicubic,gblur=sigma=1.5,noise=alls=3:allf=t","-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","medium",out],stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
