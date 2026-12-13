import ctypes as c, numpy as np, math, os, time, random, subprocess as sp, glob, sys, base64
from math import sin,cos,pi,sqrt,atan2
from PIL import Image
import cv2
random.seed(132)
rand=random.uniform
pick=random.choice
tau=pi*2
iv=0xFFF1D9; wa=0xE6CEAA; wh=0xFFF8EF; go=0xEFA936; glt=0xFFD777; bl=0x114099; dk=0x192438;te=0x628084
mats={}
def color(col):
 if col not in mats:mats[col]=[(col>>i&255)/255 for i in (16,8,0)]
 return mats[col]
objs={}
def obj(name):
 global verts
 verts=[];objs[name]=(verts,[])
def tri(a,b,d,u=(0,0),v=(0,1),w=(1,1),norm=None):
 if norm==None:
  n=np.cross(np.subtract(b,a),np.subtract(d,a))
  n=n/max(np.linalg.norm(n),1e-8);norm=[n]*3
 for p,q,r in zip((a,b,d),norm,(u,v,w)):verts.append([*p,*q,*r])
def quad(a,b,d,e):
 tri(a,b,d);tri(a,d,e,(0,0),(1,1),(1,0))
with np.load('build/scene/Garthra-v10-projection.npz') as zf:
 objs={k[1:]:(zf[k],list(zf["i"+k[1:]])) for k in zf.files if k[0]=="v"}
def lathe(nm,N,profile):
 obj(nm)
 for j in range(N):
  for k,((r,h),(s,l)) in enumerate(zip(profile,profile[1:])):
   def pt(t,r,h):return (.5*r*cos(t*tau/N),h,.5*r*sin(t*tau/N))
   a,b,d,e=pt(j,r,h),pt(j,s,l),pt(j+1,s,l),pt(j+1,r,h)
   u=j/N;v=(j+1)/N
   if s>0:tri(a,b,d,(u,h),(u,l),(v,l))
   if r>0:tri(a,d,e,(u,h),(v,l),(v,h))
def put(shape,x,y,z,w,h,d,col,mat=0,a=0,tilt=0):
 ca,sa=cos(a),sin(a);ct,st=cos(tilt),sin(tilt)
 objs[shape][1].append((w*ca*ct,w*st,w*sa*ct,-h*st*ca,h*ct,-h*st*sa,-d*sa,0,d*ca,x,y,z,*color(col),mat))
def box(x,y,z,w,h,d,col=iv,m=0,a=0):put('b',x,y,z,w,h,d,col,m,a)
def cy(x,y,z,w,h,col=iv,m=0):put('c',x,y,z,w,h,w,col,m)
def ball(x,y,z,w,h,d,col=go,m=2,a=0):put('o',x,y-h/2,z,w,h,d,col,m,a)
def shaft(x,y,z,w,h,r,tilt,a=0,col=go,mat=2):
 put('c',x,y,z,w,h,w,col,mat,a,tilt)
def tree(x,y,z,h,k=0):
 a=rand(0,pi)
 co=pick([0xFEF8DD,0xFFEDD8,0xE7FFED,0xD3E2B9,0xE1EBCA])
 for r in [a,a+pi/2]:
  put('leaves',x,y-h*.06,z,h*rand(.68,.88) if k==0 else h*1.11,h,1,co,k+50,r)
def grove(x,y,z,s):
 tree(x,y,z,s,pick([1,1,1,2,3]))
def rings(rows,B=0,M=0):
 f=np.array(rows,float)
 a=np.roll(f,-1,axis=1)-np.roll(f,1,axis=1)
 b=np.gradient(f,axis=0)
 n=np.cross(b,a)
 n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9
 k=np.arange(f.size//3).reshape(f.shape[:2])
 t=np.roll(k,-1,axis=1)
 j=np.stack([k[:-1],k[1:],t[1:],k[:-1],t[1:],t[:-1]],axis=2).ravel()
 verts.extend(np.column_stack((f.reshape(-1,3),n.reshape(-1,3),np.full((k.size,2),[B,M])))[j].tolist())
def tube(points,m=0,b=0,N=8):
 F=np.array(points)
 D=np.gradient(F[:,:3],axis=0)
 D/=np.linalg.norm(D,axis=1,keepdims=True)+1e-9
 v=np.eye(3)[np.argmin(abs(D).max(axis=0))]
 rows=[]
 for p,t in zip(F,D):
  v=v-t*np.dot(v,t);v/=np.linalg.norm(v)+1e-9
  w=np.cross(t,v)
  rows.append([p[:3]+p[3]*(v*cos(j*tau/N)-w*sin(j*tau/N)) for j in range(N)])
 rings(rows,b,m)
def loft(rows,m=0,b=0,N=14,freq=0):
 grid=[]
 for row in rows:
  x,y,z,a,d,*p=row
  grid.append([(x+a*cos(t)*r,y,z+d*sin(t)*r) for j in range(N) for t in [tau*j/N] for r in [1+(p[0] if p else 0)*cos(t*freq+.51*y)]])
 rings(grid,b,m)
def orb(x,y,z,a,h,d,m=0,b=0,N=10):
 start=len(verts)
 loft([(x,y+h*sin(t),z,a*cos(t),d*cos(t)) for t in np.linspace(-pi*.5,pi*.5,7 if N>=10 else 5)],m,b,N)
 for v in verts[start:]:
  nm=[(v[0]-x)/a**2,(v[1]-y)/h**2,(v[2]-z)/d**2];v[3:6]=nm/np.linalg.norm(nm)
def horse(x,y,z,s,a):
 put('victor',x,y,z,s,s,s,0xD39B41,61,a)
 box(x,y-.031*s,z,1.06*s,.038*s,.49*s,go,2,a)
def column(x,y,z,r,h):
 cy(x,y,z,2*r,h,wh)
 for l,w,q in [(0,1.62,.55),(.55,1.4,.32),(.87,1.18,.16),(h/r-1,1.19,.24),(h/r-.76,1.38,.49),(h/r-.27,1.6,.27)]:
  cy(x,y+l*r,z,w*r*2,q*r,glt if q in (.32,.49) else iv,2 if q in (.32,.49) else 0)
def dome(x,y,z,r):
 if r>10:
  cy(x,y-.38,z,r*2.118,.51,iv)
  cy(x,y+.14,z,r*2.076,.69,glt,2)
  cy(x,y+.81,z,r*2.05,max(r*.19-1.34,.52),bl,62)
  cy(x,y+r*.19-.42,z,r*2.066,.545,glt,2)
  for j in range(32):
   a=j*pi/16
   ball(x+r*1.026*cos(a),y+r*.099+.1,z+r*1.026*sin(a),r*.053,r*.087,r*.053,glt)
 cy(x,y,z,r*2.04,r*.19,go,2)
 put('d',x,y+.18*r,z,2*r,r,2*r,bl,8)
 for i in range(16):
  a=tau*i/16
  for j in range(6):
   t=j*pi/12
   shaft(x+r*cos(t)*cos(a),y+r*(.18+sin(t)),z+r*cos(t)*sin(a),r*.045,r*.27,0,t+pi/24,a,glt)
 cy(x,y+r*1.14,z,r*.21,r*.22,go,2)
 ball(x,y+r*1.4,z,r*.25,r*.26,r*.25,glt);put('p',x,y+r*1.49,z,r*.11,r*.38,r*.11,go,2)
def arch(x,y,z,w,h,depth,a=0):
 put('arch',x,y,z,w,h,depth,iv,0,a)
 put('band',x,y,z,w,h,depth+.56,wa,0,a)
 put('band',x,y,z,w*.982,h*.982,depth+.67,wa,0,a)
 put('band',x,y,z,w*.99,h*.99,depth+.72,iv,0,a)

rand=random.uniform
random.seed(88)
def bend(x):return .00025*x*x+34*sin(x*.008)**3
def sm(a,b,x):
 x=max(0,min(1,(x-a)/(b-a)));return x*x*(3-2*x)
def grade(x,z):
 g=max(z-24.,0.)*.185+max(z-340.,0.)*.155
 g=min(g,248.86)+(248.86-min(g,248.86))*sm(810,885,z)
 g*=sm(0,92,z-.00025*x*x-34*abs(sin(x*.008))**3+22+75*(1-sm(56,195,abs(x))))
 g*=1.-sm(913.,1540.,z)*(1.-sm(-894.,-509.,x))
 g*=sm(-1585,-1142,x)
 g=52.355+(g-52.355)*sm(43,93,math.hypot(max(0,abs(x-361)-265),max(0,abs(z-303)-64)))
 return g
def mark():return {k:len(v[1]) for k,v in objs.items()}
def world(old):
 for k,(_,ins) in objs.items():
  for j in range(old.get(k,0),len(ins)):
   q=ins[j];ins[j]=(*q[:15],q[15]+500)
def change(n,fn):
 b=objs[n][1]
 b[:]=[q for q in b if not fn(*q[9:12],q)]
def line(A,B,w,m=0,co=wh):
 x,y,z=A;X,Y,Z=B
 aa=atan2(Z-z,X-x);d=math.hypot(X-x,Z-z)
 shaft(x,y,z,w,math.hypot(d,Y-y),w,atan2(-d,Y-y),aa,co,m)
def segment(A,B,Y,H,D,co=iv,m=0):
 x,z=A;X,Z=B
 box((x+X)*.5,Y,(z+Z)*.5,math.hypot(X-x,Z-z)+.12,H,D,co,m,atan2(Z-z,X-x))
def slopebox(x,y,z,w,h,d,c,m,a,g):
 box(x,y,z,w,h,d,c,m,a)
 Q=list(objs['b'][1][-1]);Q[1]=w*g;objs['b'][1][-1]=tuple(Q)
def home(x,y,z,w,d,h,a):
 co=pick([0xE6C295,0xF1D7AF,0xFFE4C1,iv,0xC1987C,wh])
 box(x,y-28,z,w+.23,28.16,d+.23,wa,66,a)
 box(x,y,z,w,h,d,co,pick([3,35,35,35]),a)
 box(x,y+h-.48,z,w+.36,.55,d+.6,iv,0,a)
 put('roof',x,y+h,z,w+1.25,w*rand(.19,.298),d+1.26,pick([0x954933,0xD48B58,0x9D5433,0xAC5D3D,0x8F4530,0x546579]),5,a)
 if rand(0,1)<.41:box(x+w*.23,y+h,z,1.48,w*.312,1.42,iv)
def beacon(x,y,z,s,h,mode):
 box(x,y-18,z,s,h+18,s,iv)
 for v,w,hh,c,m in [(h*.48,1.08,.57,wa,0),(h-3,1.12,1.22,wh,0),(h-1.77,1.15,.62,go,2),(h-1.15,1.17,1.17,wh,0)]:box(x,y+v,z,s*w,hh,s*w,c,m)
 for a in [0,pi/2,pi,3*pi/2]:
  put('panel',x+sin(a)*s*.504,y+h*.23,z-cos(a)*s*.504,s*.49,h*.625,1,bl,10,a)
 if mode%4==0:dome(x,y+h,z,s*.518)
 elif mode%4==1:put('p',x,y+h,z,s*.98,s*1.45,s*.98,bl,8)
 else:
  cy(x,y+h,z,s*.64,s*.25,iv)
  ball(x,y+h+s*.43,z,.39*s,.49*s,.39*s,glt)

# the bell drum seats on the gold stone moulding
B=objs['b'][1]
B[31357][10]=441.89
B[31357][4]=.095
# hollow lobed flame cage and carved top leaves 
def leaf(a,radii,base,dY,width,flute=0):
 rows=[]
 for j,(d,w) in enumerate(radii):
  t=j/(len(radii)-1)
  ring=[]
  for k in range(10):
   phi=tau*k/10;v=w*width
   tang=cos(phi)*v
   radial=d+sin(phi)*v*.26+v*.215*(1.-abs(cos(phi)))+.027*flute*cos(6*phi)*w
   ring.append([radial*cos(a)-tang*sin(a),base+dY*t,radial*sin(a)+tang*cos(a)])
  rows.append(ring)
 rings(rows)
obj('acanth11')
for i in range(12):
 a=tau*i/12
 leaf(a,[(.993,.17),(1.058,.67),(1.09,1.),(1.13,.82),(1.2,.93),(1.27,.54),(1.405,.39),(1.47,.015)],.18,1.44,.244,1)
 leaf(a+pi/12,[(.97,.05),(1.025,.65),(1.08,.88),(1.12,.7),(1.24,.84),(1.33,.54),(1.41,.32),(1.414,.02)],.03,.86,.241,1)
for i in range(4):
 a=tau*(i+.5)/4
 for s in [-1,1]:
  pts=[]
  for j in range(21):
   t=j/20;angle=t*pi*2.07-2.68
   tang=(.402+.32*(1.-t)*cos(angle))*s
   ht=1.74+.295*(1.-t)*sin(angle)
   pts.append((cos(a)*1.307-sin(a)*tang,ht,1.307*sin(a)+tang*cos(a),.083-.049*t))
  tube(pts,N=6)
obj("fleur11")
for i in range(8):
 a=tau*i/8
 leaf(a,[(.04,.01),(.14,.9),(.245,1),(.294,.94),(.23,.68),(.09,.53),(.043,.23),(.0,.01)],.03,.96,.101)
 leaf(a+pi/8,[(.083,.21),(.178,.96),(.237,.92),(.256,.65),(.331,.27),(.335,.02)],.041,.444,.097)
 tube([(cos(a)*r,y,sin(a)*r,b) for r,y,b in [(.103,.08,.023),(.242,.26,.023),(.286,.374,.019),(.261,.53,.016),(.148,.664,.011),(.063,.835,.009)]],N=6)
lathe('cuff11',40,[(.99,.0),(1.07,.05),(1.085,.127),(1.06,.19),(1.02,.21),(1.035,.36),(1.085,.39),(1.1,.427),(1.09,.48),(1.008,.54)])
C=objs['c'][1]
caps=0
for q in C.copy():
 x,y,z=q[9:12];diam=q[0];h=q[4];r=diam*.5
 if not(135<x<640 and 985<z<1240 and h>21 and 1.5<diam<11 and y+h>304 and q[15]==0):continue
 caps+=1;py=y+h-2.22*r
 put('acanth11',x,py,z,r,r,r,0xEDBF69,2)
 put('cuff11',x,py-.19*r,z,diam,r,diam,go,2)
 put('cuff11',x,y+1.62*r,z,diam,r,diam,0xD6AB54,2)
 cy(x,py+.35*r,z,2.058*r,1.232*r,0x144D83,8)
 cy(x,py+.084*r,z,2.112*r,.179*r,0x18578D,8)
 cy(x,y+1.48*r,z,2.146*r,.165*r,0x1B4187,8)
num=0
def jewel(x,y,z,q):
 global num
 if not (q[4]==11 and z>956 and q[15]==2 and 3.6<q[0]<3.8):return False
 num+=1
 H=7.61 if num%2==1 else 6.52
 if num%4==0:
  cy(x,y-.3,z,3.79,1.62,wh)
  cy(x,y+1.29,z,4.05,.364,go,2)
  cy(x,y+1.64,z,3.92,.37,0x115193,8)
  ball(x,y+3.29,z,2.98,3.05,2.98,0x116C9C,8)
  for j in range(8):
   a=j*tau/8
   put('o',x+.61*cos(a),y+1.27,z+.61*sin(a),.81,2.75,.72,glt,2,a,-.44)
  ball(x,y+4.769,z,.895,.894,.895,go,2)
  return True
 cy(x,y-.35,z,4.12,.78,wh)
 cy(x,y+.39,z,3.83,.37,go,2)
 cy(x,y+.75,z,3.52,.52,0x114792,8)
 put('fleur11',x,y+1.13,z,H*.745,H,H*.745,glt,2)
 ball(x,y+H*.48,z,2.69,H*.536,2.69,0x12519C,8)
 ball(x,y+H+1.12,z,.744,.931,.744,glt,2)
 return True
change('p',jewel)
print(caps,num,sum(len(a)*len(b)//3 for a,b in objs.values()))
np.savez('build/scene/Garthra-v11-projection.npz',**{key+k:np.asarray(v[i],dtype='f') for k,v in objs.items() for i,key in enumerate(['v','i']) if len(v[1])})