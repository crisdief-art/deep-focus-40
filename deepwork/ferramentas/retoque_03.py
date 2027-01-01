import cv2,numpy as np
A=cv2.imread('base.jpg').astype(np.float32); O=A.copy()
def clona(P,dx,dy,b):
    m=np.zeros(A.shape[:2],np.uint8); cv2.fillPoly(m,[np.int32(P)],255,cv2.LINE_AA); m=cv2.GaussianBlur(m,(0,0),b).astype(np.float32)[...,None]/255
    A[:]=A*(1-m)+np.roll(O,(-dy,-dx),(0,1))*m
# quinta pata do cavalo: devolve o tecido do sofa
clona([(1604,806),(1625,806),(1640,824),(1644,832),(1645,852),(1625,856),(1604,840)],-46,-2,1.2)
# folhas 2 e 3: devolvem o predio atras (copia da mesma janela, mais a direita)
clona([(1863,528),(1854,560),(1849,590),(1844,625),(1843,654),(1847,660),(1854,679),(1860,692),(1866,707),(1869,724),(1876,724),(1877,706),(1882,690),(1890,665),(1899,634),(1901,628),(1899,600),(1896,576),(1890,576),(1880,612),(1879,600),(1874,570),(1868,540)],122,0,.8)
a=np.clip(A,0,255).astype(np.uint8); m=np.zeros(a.shape[:2],np.uint8); cv2.circle(m,(1226,930),6,255,-1); a=cv2.inpaint(a,m,3,cv2.INPAINT_TELEA)
cv2.imwrite('base2.png',a)
