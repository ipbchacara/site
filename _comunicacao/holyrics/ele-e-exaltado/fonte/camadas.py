import numpy as np
from PIL import Image
W,H=1920,1080
y,x=np.mgrid[0:H,0:W].astype(np.float32)
# brilho dourado (glória) no canto superior direito + raios suaves
d=np.hypot(x-(W+60),y+120)
glow=np.exp(-(d/620)**2)*0.55+np.exp(-(d/260)**2)*0.35
ang=np.arctan2(y+120,x-(W+60))
rays=(0.5+0.5*np.sin(ang*23+1.3))*(0.5+0.5*np.sin(ang*9+0.4))
rays=rays**2*np.exp(-(d/1100)**2)*0.22*np.clip((d-80)/300,0,1)
a=np.clip(glow+rays,0,0.75)
img=np.zeros((H,W,4),np.uint8);img[...,0]=255;img[...,1]=196;img[...,2]=120;img[...,3]=(a*255).astype(np.uint8)
Image.fromarray(img).save('glow.png')
# sombra para legibilidade: esquerda/centro, deixando a cruz livre
s=np.clip((1380-x)/700,0,1)**1.2*0.38
s=s*(0.75+0.25*np.clip(y/H,0,1))
sh=np.zeros((H,W,4),np.uint8);sh[...,0]=6;sh[...,1]=10;sh[...,2]=34;sh[...,3]=(s*255).astype(np.uint8)
Image.fromarray(sh).save('shade.png')
# logo pequeno, 60% opacidade
L=Image.open('logo.png').crop((22,22,1139,307));w=230;L=L.resize((w,round(L.height*w/L.width)),Image.LANCZOS)
la=np.array(L);la[...,3]=(la[...,3]*0.6).astype(np.uint8);Image.fromarray(la).save('logo_s.png');print(L.size)
