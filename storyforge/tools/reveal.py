import cv2, numpy as np, sys
im=cv2.imread('rules.png'); s=im.shape[1]/1280
def band(y0,y1,x0=640,x1=1175): return [int(v*s) for v in (x0,y0,x1,y1)]
hsv=cv2.cvtColor(im,cv2.COLOR_BGR2HSV); g=cv2.cvtColor(im,cv2.COLOR_BGR2GRAY)
bg=cv2.medianBlur(g,151)
dark=((bg.astype(int)-g)>35).astype(np.uint8)
red=(((hsv[...,0]<10)|(hsv[...,0]>165))&(hsv[...,1]>120)&(hsv[...,2]>60)&(hsv[...,0]!=-1)).astype(np.uint8)
B={'r1':band(242,357,640,1185),'ul':band(292,360,670,1150),'r2':band(358,420),'r3':band(448,508)}
def mask(keys):
    m=np.zeros(g.shape,np.uint8)
    for k in keys:
        x0,y0,x1,y1=B[k]; src=np.maximum(dark,red)
        t=np.zeros_like(m); t[y0:y1,x0:x1]=src[y0:y1,x0:x1]
        m|=cv2.dilate(t,np.ones((23,23) if k=='ul' else (11,11),np.uint8))
    return m*255
states={'0':['r1','ul','r2','r3'],'1':['r2','r3'],'2':['r3'],'3':[]}
for n,k in states.items():
    out=cv2.inpaint(im,mask(k),9,cv2.INPAINT_TELEA) if k else im
    cv2.imwrite(f'rules_{n}.png',out)
    cv2.imwrite(f'rules_{n}_v.jpg',cv2.resize(out,(960,540)))
