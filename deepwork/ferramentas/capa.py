import cv2,numpy as np
from PIL import Image,ImageDraw,ImageFont,ImageFilter
f=cv2.imread('q1.png').astype(np.float32)/255; f=np.clip(f**.72*1.16,0,1)
im=Image.fromarray((f[...,::-1]*255).astype(np.uint8)).convert('RGBA'); q=ImageFont.truetype('/usr/share/fonts/truetype/google-fonts/Poppins-Light.ttf',92)
t='DEEP WORK'; sp=34; w=sum(q.getlength(c)+sp for c in t)-sp; x0=950-w/2
def d(im,c,s=0):
    g=ImageDraw.Draw(im);x=x0
    for ch in t: g.text((x,165),ch,font=q,fill=c,anchor='lm',stroke_width=s,stroke_fill=c); x+=q.getlength(ch)+sp
g=Image.new('RGBA',im.size); d(g,(3,10,24,210),7); im.alpha_composite(g.filter(ImageFilter.GaussianBlur(13))); d(im,(255,255,255,255),1)
im.convert('RGB').resize((1280,720),Image.LANCZOS).save('Deep_Focus_40_Rainy_City_capa.jpg',quality=93)
