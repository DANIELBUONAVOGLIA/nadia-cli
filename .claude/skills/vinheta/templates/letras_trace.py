from PIL import Image
import numpy as np, cv2, json
im=np.array(Image.open('dnai-global-logo-OFICIAL.png').convert('RGBA')).astype(int)
a=im[...,3]; r,g,b=im[...,0],im[...,1],im[...,2]
mx=np.maximum(np.maximum(r,g),b); mn=np.minimum(np.minimum(r,g),b)
gold=((a>128)&(mx>120)&((mx-mn)>80)).astype(np.uint8)*255
black=((a>128)&(mx<70)).astype(np.uint8)*255
def comps(mask,minarea,close=0):
    m=mask.copy()
    if close: m=cv2.morphologyEx(m,cv2.MORPH_CLOSE,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(close,close)))
    m=cv2.morphologyEx(m,cv2.MORPH_OPEN,cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(5,5)))
    n,lab,st,_=cv2.connectedComponentsWithStats(m)
    return [(st[i].tolist(),(lab==i).astype(np.uint8)*255) for i in range(1,n) if st[i,4]>=minarea]
def trace(m,eps=1.0):
    cs,h=cv2.findContours(m,cv2.RETR_CCOMP,cv2.CHAIN_APPROX_NONE)
    res=[]
    for c,hh in zip(cs,h[0]):
        if cv2.contourArea(c)<30: continue
        c=cv2.approxPolyDP(c,eps,True)[:,0,:].tolist()
        res.append({'hole':bool(hh[3]>=0),'pts':c})
    return res
big=gold.copy(); big[799:]=0
A_out=[(1140,792),(1360,226),(1525,226),(1715,792),(1569,792),(1525,660),(1345,660),(1295,792)]
A_hole=[(1438,382),(1378,555),(1495,555)]
I_out=[(1757,226),(1903,226),(1903,792),(1757,792)]
G=[]
for polys in ([A_out,A_hole],[I_out]):
    m=np.zeros(gold.shape,np.uint8)
    cv2.fillPoly(m,[np.array(polys[0],np.int32)],255)
    for h in polys[1:]: cv2.fillPoly(m,[np.array(h,np.int32)],0)
    xs=[p[0] for p in polys[0]]; ys=[p[1] for p in polys[0]]
    G.append(([min(xs),min(ys),max(xs)-min(xs),max(ys)-min(ys),int(m.sum()//255)],m))
B=comps(black[:830],20000,close=9)
txtb=black.copy(); txtb[:830]=0
txtg=gold.copy(); txtg[:830]=0
TB=comps(txtb,300,close=3); TG=comps(txtg,300,close=3)
def entry(st,m,inset=0):
    ep=1.0
    e={'bbox':st,'outer':trace(m,ep)}
    if inset:
        k=lambda n: cv2.getStructuringElement(cv2.MORPH_ELLIPSE,(2*n+1,2*n+1))
        e['inner']=trace(cv2.erode(m,k(inset)),ep)
        cv2.imwrite(f'work/liq_{st[0]}.png',cv2.erode(m,k(inset//2)))
        e['liqmask']=f'work/liq_{st[0]}.png'
    return e
data={'gold':[entry(st,m,16) for st,m in G],'black':[entry(st,m) for st,m in B],
 'text':[dict(entry(st,m),gold=False) for st,m in TB]+[dict(entry(st,m),gold=True) for st,m in TG]}
json.dump(data,open('work/shapes.json','w'))
for k in data: print(k,[e['bbox'] for e in data[k]])
