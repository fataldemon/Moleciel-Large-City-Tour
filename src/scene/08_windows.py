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
with np.load('build/scene/Garthra-v11-projection.npz') as zf:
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

old=mark()
a=objs['b'][1]
trash=set()
levels=[(385.8,grade(0,371)+15.22)]
for ij in [22499,23333,24040]:
 q=a[ij]; z=float(q[11]); y=float(q[10]+q[4])+grade(0,z)
 levels.append((z,y))
 box(0,y-115,z,35.6,113,16.98,iv)
 for s in [-1,1]:
  box(s*16.4,y-.17,z,1.47,1.58,17.1,iv)
  box(s*16.4,y+1.39,z,1.64,.16,17.1,glt,2)
  for f in (-7.7,6.5):
   box(s*16.4,y,z+f,1.85,2.29,1.82,wh)
   box(s*16.4,y+2.25,z+f,2.01,.16,1.99,glt,2)
   ball(s*16.4,y+3.035,z+f,1.42,1.42,1.42)
for j,(aa,bb) in enumerate(((22329,22146),(23163,22987),(23870,23716))):
 for k in range(80):trash.update((aa+k*2,bb+k,aa+k*2+1))
 z0,y0=levels[j];z1,y1=levels[j+1]; z0+=(8.5 if j else 0.);z1-=8.5
 N=(172,204,163)[j];D=(z1-z0)/N;H=(y1-y0)/(N+1)
 print('steps',z0,y0,z1,y1,D,H)
 for k in range(N):
  z=z0+D*(k+.5); y=y0+(k+1)*H; btm=grade(0,z)-2.27
  box(0,btm,z,33.76,y-btm,D+.006,iv)
  for s in (-1,1):
   x=s*16.4
   box(x,btm-.165,z,1.45,y-btm+1.47,D+.011,0xFCEBD2)
   box(x,y+1.23,z,1.59,.21,D+.024,glt,2)
   if k%22==3 or k==N-2:
    box(x,y-.7,z,1.89,3.04,1.89,wh)
    box(x,y+1.77,z,1.99,.16,1.99,glt,2)
    box(x,y+2.26,z,2.04,.225,2.04,wa)
    cy(x,y+2.43,z,1.37,.27,go,2)
    ball(x,y+3.17,z,1.125,1.125,1.125,glt)
 for s in (-1,1):
  for offset in [11.36,11.67]:
   for k in range(N):
    z=z0+D*(k+.5); y=y0+(k+1)*H
    box(s*offset,y-.047,z,.182,.068,D,go if offset<11.5 else bl,2 if offset<11.5 else 8)
 if j==0:box(0,y0-32,368.0,35,32,35.63,iv)
z0,y0=levels[-1];z0+=8.5;z1=760.59
box(0,y0-103,(z0+z1)/2,43.6,103.,z1-z0+.01,iv)
for s in (-1,1):
 box(s*21.,y0-.45,(z0+z1)/2,1.46,2.13,z1-z0,iv)
 box(s*21.,y0+1.66,(z0+z1)/2,1.69,.25,z1-z0,glt,2)
for i in range(21790,23520):
 q=a[i]; x,y,z=q[9:12]
 if (abs(x)<14 and abs(q[0]-10.5)<.18 and q[8]>15. and min(abs(z-p[0]) for p in levels[1:])<18):trash.add(i)

a[60662][15]=8;a[60662][12:15]=color(0x072564)
a[60662][8]=1.06;a[60662][11]=-2.24
def rail(x,y,X,Y,z,w,d,col=go,m=2):
 put('b',(x+X)/2,(y+Y)/2,z,math.hypot(Y-y,X-x),w,d,col,m,0,atan2(Y-y,X-x))
 q=list(a[-1]);q[9]-=q[3]*.5;q[10]-=q[4]*.5;a[-1]=tuple(q)
for s in [-1,1]:
 box(s*4.98,50.35,-2.62,.39,11.23,.62,wa)
 box(s*4.93,50.35,-3,.16,11.21,.32,glt,2)
 box(s*4.53,50.85,-2.84,.074,10.47,.17,go,2)
 for x in np.arange(-4.38,4.45,.37):ball(x,55.95+s*5.22,-2.93,.166,.19,.15,glt)
 box(0,55.80+s*5.49,-2.75,10.5,.30,.73,go,2)
 for yy in (51.45,60.57):
  ball(s*4.12,yy,-2.92,.51,.51,.24,glt);ball(s*4.12,yy,-3.04,.32,.32,.18,bl,8)
  for t in np.arange(8)*pi/4:ball(s*4.12+.341*sin(t),yy+.341*cos(t),-2.94,.11,.117,.1,glt)
for i,(x,y,X,Y) in enumerate([(-3.36,51.84,0,58.10),(0,58.10,3.36,51.84),(-3.58,51.84,3.58,51.84),(-4.20,56.36,4.20,56.36)]):
 depth=.016*i+(.145 if i==3 else 0)
 for z,w,d,c in [(-2.92,.54,.37,0xAA6826),(-3.11,.401,.345,0xE9AB37),(-3.27,.25,.129,glt)]:
  rail(x,y,X,Y,z-depth,w,d,c)
 line((x,y,-3.307-depth),(X,Y,-3.307-depth),.112,2,0xFFF2AC)
for r,z,col in [(2.12,-2.87,0xA25D1E),(1.93,-3.03,glt),(1.72,-3.16,go)]:
 ball(0,59.52,z,r,r,.69,col)
for j in range(32):
 t=j*pi/16
 r=1.27+(j%2)*.17
 line((.95*cos(t),59.52+.95*sin(t),-2.909),(r*cos(t),59.52+r*sin(t),-2.943),.076,2,glt)
 ball(.88*cos(t),59.52+.88*sin(t),-3.167,.116,.116,.134,glt)
obj('enamel12')
for s in [-1,1]:
 for i in range(2):
  pts=[]
  for t in np.linspace(0,1,37):
   ang=t*7.7; r=(1.-t)*(.64-.086*i)+.032
   pts.append((s*(2.63+.57*i+r*cos(ang)),53.91+1.14*(i%2)+r*sin(ang),-2.905,.056-.021*t))
  tube(pts)
 for p0,p1,p2,p3 in [((3.27,53.91),(3.16,53.18),(4.17,52.86),(4.23,52.11)),((3.754,55.05),(3.84,54.11),(4.34,53.38),(4.23,52.11)),((3.99,53.85),(4.1,54.61),(4.21,55.74),(4.05,55.9))]:
  pts=[]
  for f in np.linspace(0,1,22):
   x,y=(1-f)**3*np.array(p0)+3*f*(1-f)**2*np.array(p1)+3*f**2*(1-f)*np.array(p2)+f**3*np.array(p3)
   pts.append((s*x,y,-2.9,.044+.014*f))
  tube(pts)
 for x,y,d in [(3.78,53.03,-1),(3.92,53.64,-1),(4.08,54.73,1),(4.01,55.35,-1),(4.10,52.63,-1),(3.5,53.43,-1),(3.85,54.12,-1)]:
  tube([(s*(x+d*(t*.27+.031*sin(t*5))),y+t*.35,-2.911-.038*sin(pi*t),.005+.096*sin(t*pi)**1.24) for t in np.linspace(0,1,10)])
 for j in range(12):
  ball(s*4.699,51.1+.875*j,-2.888,.094,.184,.135,glt)
 for x,y in [(2.64,53.89),(3.2,55.05),(4.23,52.11)]:
  ball(s*x,y,-2.93,.22,.206,.142,glt)
put('enamel12',0,0,0,1,1,1,0xEEBB57,2)

def arcseg(nm,profile,K=16):
 obj(nm)
 for j in range(K):
  for (r,z),(R,Z) in zip(profile,profile[1:]):
   def P(k,r,z):return (r*cos(pi*k/K),r*sin(pi*k/K),z)
   quad(P(j+1,r,z),P(j,r,z),P(j,R,Z),P(j+1,R,Z))
arcseg("archstone12",[(.385,.0),(.385,-.130),(.394,-.158),(.407,-.161),(.417,-.204),(.438,-.208),(.454,-.188),(.49,-.18),(.50,-.19),(.50,.02)])
arcseg("archbrass12",[(.376,-.062),(.377,-.139),(.385,-.151),(.391,-.135),(.391,-.09)])
arcseg("archrond12",[(.336,-.069),(.336,-.086),(.347,-.097),(.35,-.07)])
arcseg("archwin12",[(.0,-.031),(.39,-.031)])
for I,q in enumerate(a[:old['b']]):
 x,y,z=q[9:12];w,h,d=q[0],q[4],q[8]
 if q[15]!=4 or z<1020 or z>1140 or abs(x)>185 or w<66:continue
 q[15]=0;q[12:15]=color(0xE9D6BB);y+=grade(x,z)
 for ax in ([0,1,-1] if x==0 else [0,int(np.sign(x))]):
  span=d if ax else w;N=int(round(span/7.05));D=span/N;ang=ax*pi/2
  def at(u,Y,v):
   return (x+u*cos(ang)+(v+(w if ax else d)*.5)*sin(ang),y+Y,z+u*sin(ang)-(v+(w if ax else d)*.5)*cos(ang))
  def blk(u,Y,v,W,H,T,c=iv,m=0):box(*at(u,Y,v),W,H,T,c,m,ang)
  yh=h-2.20-D*.505;H=yh-2.61
  blk(0,1.69,.6,span+.1,.74,2.2,wh);blk(0,2.37,.67,span+.12,.19,2.36,go,2)
  blk(0,h-2.49,.77,span+.1,.35,2.58,wa)
  blk(0,h-2.16,.75,span+.2,.28,2.72,go,2)
  blk(0,h-1.89,.66,span+.11,1.35,1.69,iv)
  for j in range(N+1):
   u=-span/2+j*D
   blk(u,2.54,.46,.239*D,H+.17,1.22,wa)
   X,Y,Z=at(u,2.59,.978)
   column(X,Y,Z,.084*D,H+.08)
   blk(u,yh-.16,1.01,.245*D,.393,1.69,wh);blk(u,yh+.23,1.01,.258*D,.164,1.78,glt,2)
   if j==N:break
   u+=.5*D
   for key,col,m in [('archstone12',iv,0),('archbrass12',glt,2),('archrond12',go,2),('archwin12',bl,55)]:
    put(key,*at(u,yh,0),D,D,D,col,m,ang)
   blk(u,2.56,.108,.767*D,H+.067,.212,bl,55)
   for k in range(7):
    t=(k+.5)*pi/7
    ball(*at(u+D*.449*cos(t),yh+D*.449*sin(t),1.441),.258,.258,.17,glt)
   for s in [-1,1]:
    blk(u+s*.373*D,2.59,.613,.118,H,.829,glt,2)
    blk(u+s*.338*D,2.59,.408,.09,H,.33,go,2)
    blk(u+s*.164*D,2.59,.308,.072,H,.155,0xCC9851,2)
   for f in [0.,.159,.535,.823,.996]:
    blk(u,2.56+H*f,.332,.74*D,.117,.197,go,2)
   for t in np.arange(1,6)*pi/6:
    line(at(u,yh+.04,.424),at(u+D*.345*cos(t),yh+.345*D*sin(t),.43),.092,2,glt)
   ball(*at(u,yh,.538),.64,.626,.64,glt)
   blk(u,yh+D*.416,1.27,.145*D,.118*D,.73,iv)
   ball(*at(u,yh+D*.472,1.63),.499,.574,.414,go)
   for k in range(4):
    blk(u+(k-1.5)*D/4,h-1.782,1.659,D*.126,.9,.524,wa)

world(old)
objs["panel"][1].pop(890)
a[:]=[q for i,q in enumerate(a) if i not in trash]
np.savez('build/scene/Garthra-v12-projection.npz',**{key+k:np.asarray(v[i],dtype='f') for k,v in objs.items() for i,key in enumerate(['v','i']) if len(v[1])})