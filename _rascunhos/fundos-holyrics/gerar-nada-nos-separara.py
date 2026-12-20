import numpy as np, subprocess, sys
W,H=640,360; FPS=30; T=20; N=FPS*T
out=sys.argv[1]; cruz=sys.argv[2]=="1"
y,x=np.mgrid[0:H,0:W].astype(np.float32)
u=x/W; v=y/H
X=(u-0.5)*(W/H); Y=v-0.5; r=np.sqrt(X*X+Y*Y)
rng=np.random.default_rng(5); P=rng.random((70,4))
def ss(e0,e1,t): t=np.clip((t-e0)/(e1-e0),0,1); return t*t*(3-2*t)
top=np.array([0.10,0.20,0.45]); mid=np.array([0.42,0.30,0.55]); bot=np.array([0.80,0.48,0.42])
g=v[...,None]
base=np.where(g<0.55, top+(mid-top)*(g/0.55), mid+(bot-mid)*((g-0.55)/0.45))
ribbons=[(0.42,0.10,2,1,0.0,(0.55,0.75,1.0)),(0.58,0.09,3,-1,1.3,(1.0,0.75,0.85)),
         (0.50,0.13,1,1,2.6,(1.0,0.85,0.55)),(0.35,0.07,2,-2,4.0,(0.7,0.9,1.0)),(0.66,0.08,1,2,5.1,(1.0,0.8,0.7))]
def frame(i):
    a=2*np.pi*i/N
    img=base.copy()
    for cy,amp,k,m,ph,col in ribbons:
        curve=cy+amp*np.sin(k*np.pi*u+m*a+ph)+0.03*np.sin(3*np.pi*u-a+ph)
        d=Y+0.5-curve
        wdt=0.035+0.02*np.sin(2*np.pi*u+a+ph)
        band=np.exp(-(d/wdt)**2)*0.22+np.exp(-(d/(wdt*4))**2)*0.08
        img+=band[...,None]*np.array(col)
    pulse=0.93+0.07*np.sin(2*a)**2
    glow=np.exp(-(r/0.25)**2)*0.30*pulse+np.exp(-(r/0.6)**2)*0.15
    img+=glow[...,None]*np.array([1.0,0.85,0.6])
    if cruz:
        c=np.exp(-(X/0.012)**2)*ss(0.34,0.0,np.abs(Y+0.04))+np.exp(-((Y+0.08)/0.012)**2)*ss(0.2,0.0,np.abs(X))
        img+=(c*0.20*pulse)[...,None]*np.array([1.0,0.95,0.8])
    for p in P:
        k=1+int(p[2]*2); f=(a/(2*np.pi)*k+p[0])%1.0
        px=(p[1]-0.5)*(W/H)+0.04*np.sin(a*k+p[3]*6); py=0.6-1.2*f
        d2=(X-px)**2+(Y-py)**2; br=np.sin(np.pi*f)*(0.4+0.6*p[3])
        img+=(np.exp(-d2/0.00005)*0.8*br)[...,None]*np.array([1.0,0.95,0.85])
    img*= (1-0.25*ss(0.5,1.0,r))[...,None]
    img*=0.82
    return (np.clip(img,0,1)*255).astype(np.uint8)
p=subprocess.Popen(["ffmpeg","-y","-loglevel","error","-f","rawvideo","-pix_fmt","rgb24","-s",f"{W}x{H}","-r",str(FPS),"-i","-",
 "-vf","scale=1920:1080:flags=bicubic,gblur=sigma=1.5,noise=alls=3:allf=t","-c:v","libx264","-pix_fmt","yuv420p","-crf","20","-preset","medium",out],stdin=subprocess.PIPE)
for i in range(N): p.stdin.write(frame(i).tobytes())
p.stdin.close(); p.wait()
