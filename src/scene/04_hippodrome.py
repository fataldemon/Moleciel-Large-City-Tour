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
with np.load('build/scene/Garthra-v71-projection.npz') as zf:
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
 loft([(x,y+h*sin(t),z,a*cos(t),d*cos(t)) for t in np.linspace(-pi*.5,pi*.5,7 if N>=10 else 5)],m,b,N)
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
# remove large conifers impinging on entrance and adjust garden setback
def clear(x,y,z,q):
 if -577<z<-194 and abs(x-18*sin((z+189.)*.009))<13.45 and y>=6:return True
 if 405<z<451 and 109<x<362 and y<34:return True
 return False
for nm in ['leaves','roof','c','b','o','t','panel']:
 change(nm,clear)

# continuous stone causeway to the bridge
old=mark()
def lane(z):return 18*sin((z+189.)*.009)*sm(202,305,-z)
def ramp(z):return 9.082+5.123*sm(-297.,-210.,z)
for iz in range(84):
 z=-194-iz*4.;dz=z-4
 x,x1=lane(z),lane(dz);h,h1=ramp(z),ramp(dz)
 a=atan2(-4,x1-x);w=math.hypot(4,x1-x);g=(h1-h)/w
 slopebox((x+x1)*.5,(h+h1)*.5-6,z-2,w+.03,6,24.82,iv,201,a,g)
 for side in [-1,1]:
  for u,b,hh,ma,co in [(12.27,1.2,.45,0,wa),(11.33,.29,.052,2,go),(10.72,.78,.043,0,0x534535)]:
   slopebox((x+x1)*.5-side*u*sin(a),(h+h1)*.5-.315,z-2+side*u*cos(a),w+.13,.32+hh,b,co,ma,a,g)
  if iz%4==0 and iz<28:
   cy(x+side*12.13,h+.37,z,1.25,1.43,iv)
   ball(x+side*12.13,h+2.1,z,.83,.87,.83,go)
# stone abutments 
box(0,1,-192,25.04,13.17,6.3,iv)
# extended riverside wards
vmesh=objs['valley'][0].reshape(328,328,6,8)
def farheight(x,z):
 river=485.+165.*sin((-x-1570)/351)+110*sin((-x-1570)/256)
 i=max(0,min(327,round((x+4750)*328/3410)));j=max(0,min(327,round((z-river+2850)*328/5160)))
 g=vmesh[j,i,0,1]
 if x>-1579 and z>bend(x):g=max(g,14+grade(x,z))
 return max(8.,g)
def west(x):
 r=485.+165*sin((-x-1570)/351)+110*sin((-x-1570)/256)
 u=sm(1385.,1825.,-x)
 return (1-u)*(bend(x)+14)+u*(r+176.)
for s in [-1,1]:
 for j in range(26 if s==-1 else 14):
  x=s*(1130+j*53);u=x+53*s;z=west(x) if s==-1 else bend(x)+14;p=west(u) if s==-1 else bend(u)+14
  y=max(farheight(x,z),farheight(u,p)) if s==-1 else 14
  h=40.-min(11,j*.6);a=atan2(p-z,u-x)
  segment((x,z),(u,p),y-69,h+69,14,iv,0)
  segment((x,z),(u,p),y+h,2,16.42,wa)
  segment((x,z),(u,p),y+h+2,.42,16.63,go,2)
  if j%2==0:beacon(x,y,z,15.7,h+13,j//2)
  if s==-1:
   put('panel',(x+u)*.5-7.2*sin(a),y+2,(z+p)*.5+7.2*cos(a),32,h-3,1,wh,13+j%4,a+pi)
for k in range(19):
 x=-2508+k*8.5;z0=west(-2508)+k*37
 y=farheight(x,z0)
 segment((x,z0),(x+8.5,z0+37),y-37,65,12,iv,0)
 if k%3==0:beacon(x,y,z0,14,37,k)
for i in range(44):
 x=-2520+rand(0,36)
 while x<-1200:
  x+=rand(17,33)
  z=west(x)+rand(36,54)+i*21+32*cos(x*.011+i*.13)
  if z>1560 or (x>-1365 and z<1250) or (x<-2330 and z>west(x)+512) or rand(0,1)<.15:continue
  y=farheight(x,z)
  if y>261:continue
  if rand(0,1)<.059:beacon(x,y,z,rand(11,19),rand(31,53),i)
  else:home(x,y,z,rand(12,22),rand(9,16),rand(11,24),rand(-.58,.63))
  if i%2==0:tree(x+9,y-2,z+7,rand(16,28),pick([0,1,2]))
for j in range(38):
 x=rand(-3020,-2475);z=rand(764,1430)
 for k in range(10):
  u=x+rand(-66,69);p=z+rand(-46,44)
  if farheight(u,p)<8.9:continue
  home(u,farheight(u,p),p,rand(10,17),14,rand(10,18),rand(-.7,.7))
world(old)

# passage from the upper town to the imperial tribune
old=mark()
pts=np.array([[72,169,500],[72,164,465],[84,157,438],[105,152,426],[132,147,425],[164,141,425],[196,135,425],[228,129,425],[260,123,425],[292,117,425],[324,111,425],[343,105,421],[353,100.6,406]],float)
for i,(b,d) in enumerate(zip(pts,pts[1:])):
 x,y,z=b;dx,dy,dz=d-b;w=math.hypot(dx,dz);a=atan2(dz,dx);g=dy/w
 def at(t,h=0,u=0):return x+t*cos(a)-u*sin(a),y+g*t+h,z+t*sin(a)+u*cos(a)
 def slab(t,v,u,W,H,B,c,m):slopebox(*at(t,v,u),W,H,B,c,m,a,g)
 H=min(w*.43,13)
 for key,k,r,dep,c,m in [('arch',1,1,16.6,iv,0),('band',1,1,17.05,wh,0),('band',.949,.952,17.36,wa,0),('band',.914,.92,17.58,go,2)]:
  put(key,*at(w*.5,-H-4.1),k*(w-5.27),H*r,dep,c,m,a)
  q=list(objs[key][1][-1]);q[1]=g*k*(w-5.27);objs[key][1][-1]=tuple(q)
 box(x,28,z,6.36,y-31,17.1,iv,0,a)
 for v,ht,b1,m in [(-H-6,1.82,19,0),(-H-4.38,.53,19.4,2)]:
  slab(0,v,0,7.41,ht,b1,iv if m==0 else go,m)
 ext=5.1 if i<4 or i>=9 else .16
 slab(w/2,-4.2,0,w+ext,3.96,17.34,iv,0)
 slab(w/2,-2.4,0,w+ext+.09,.62,17.76,go,2)
 slab(w/2,-.28,0,w+ext,.28,17.5,wh,201)
 for s in [-1,1]:
  slab(w/2,-.66,s*8.07,w+ext,1.09,1.82,iv,0)
  slab(w/2,1.63,s*8.07,w+ext,.42,1.28,wa,0)
  slab(w/2,2.02,s*8.07,w+ext,.16,1.34,go,2)
  slab(w/2,.001,s*6.42,w+.05,.037,.52,go,2)
  for j in range(round(w/.974)):
   cy(*at((j+.5)*w/round(w/.974),.4,8.07*s),.39,1.32,iv)
  xx,yy,zz=at(0,0,8.07*s)
  box(xx,y-6,zz,2.8,9.31,2.8,iv,0,a)
  cy(xx,y+3.31,zz,3.51,.58,go,2)
  ball(xx,y+4.91,zz,1.96,2.12,1.96,0xFFC759,65)
  if i in (1,4,8,11):
   beacon(xx,60,zz,7.92,y-52.,i+1)
   if i==8:
    objs['p'][1].pop()
    for u,h1,w,col,m in [(8,2.5,7.43,wh,0),(10.5,.56,8.15,go,2),(11.06,2.94,8.34,iv,0)]:box(xx,y+u,zz,w,h1,w,col,m)
    horse(xx,y+14.,zz,4.8,a-.45)
# paired portals and pearl atrium
for x,y,z in [(72,169,499),(353,100.6,407)]:
 box(x,30,z,42,y-30,21,iv)
 for j in [-1,1]:
  beacon(x+15.6*j,y-11,z,10.4,32,0)
  for k in [-1,1]:column(x+j*9.7,y,z+6*k,1.02,12.1)
 for k in [-1,1]:arch(x,y+12,z+k*6,18.2,8.1,3)
 box(x,y+20,z,28,1.62,16,wh)
 box(x,y+21.62,z,29,.41,17,go,2)
 for j in [-1,1]:
  for t in range(4):
   xx=x+2.93*(t+.5)*j
   put('o',xx,y+21.9,z+7.4,1.71,2.21,1.41,go,2,0,-j*.47)
 dome(x,y+22,z,6.94)
for x,z in [(72,517),(72,541)]:
 box(x,18,z,23,150.94,28,iv)
 box(x,168.84,z,23.2,.21,28.14,wh,201)
# racing faction colors
for i,q in enumerate(objs['cart'][1]):
 if q[9]>317:objs['cart'][1][i]=(*q[:12],*color(0xF3EFDD),q[-1])
# carriage processions
for i in range(3):
 x=280-i*24
 for j in [-1,1]:
  put('courser',x,0,425+j*.922,2.33,2.33,2.33,pick([0x61402C,0xD7C6A3,0x543124]),202)
 put('cart',x,0,425,1.235,1.235,1.235,[0x8B1D27,0x142E54,0x3D123B][i],203)
 for j in [-1,1]:
  put('b',x-3.93,2,425+j*1.05,3.3,.095,.098,go,206)
  put('b',x-3.93,2.92,425+j*1.05,3.32,.149,.12,go,206)
  for u in [2.41,3.46,4.5,5.5]:put('c',x-u,1.25,425+j*1.005,.098,1.855,.098,go,206)
  put('b',x-4.36,1.03,425+j,2.4,1,.14,[0x972134,0x143668,0x441D43][i],205)
  put('panel',x-4.36,1.16,425+j*1.08,1.92,.73,1,bl,207)
  for u in [2.4,5.48]:put('o',x-u,2.96,425+j,.19,.35,.19,glt,206)
 put('b',x-3.968,2.83,425,3.45,.48,2.37,[0x972134,0x173664,0x441D43][i],205)
 put('b',x-3.968,3.285,425,3.55,.105,2.41,glt,206)
 put('d',x-3.968,3.38,425,3.26,.68,2.34,bl,208)
 put('o',x-3.968,4.,425,.34,.37,.33,glt,206)
 for sx in [1,-1]:
  put('c',x-4.44,1.23,425+sx*.42,.4,1.04,.4,0x4D2C42,205)
  put('o',x-4.44,2.2,425+sx*.42,.384,.45,.38,0xCB8056,205)
for j in range(25):
 x=rand(126,321);z=425+pick([1,-1])*rand(4.3,5.72)
 h=rand(1.,1.19)
 put(pick(['cloak','court','tunic']),x,147-(x-132)*.1875,z,h,h,h,pick([0x5D2438,0xB19A66,0xEFF4EE,0x1E5788]),1,rand(-2.5,2.5))
# gardens below arena
for i in range(244):
 x,z=rand(47,126),rand(172,365)
 if x>72 and z>231:continue
 if x>94 and z>180:continue
 tree(x,12.8,z,rand(7,19),pick([0,0,3,1,2]))
world(old)
# gardens reset grades for irregular ground
for qidx in range(old['leaves'],len(objs['leaves'][1])):
 q=objs['leaves'][1][qidx];objs['leaves'][1][qidx]=(*q[:15],q[-1]-500)
for x,z in [(54,184),(82,193),(52,220),(58,255),(49,290),(60,339),(55,385)]:
 cy(x,8,z,16.7,7.04,iv)
 cy(x,15,z,17.31,1.19,wa)
 cy(x,16.19,z,16.23,.34,te,20)
 cy(x,16.39,z,2,4.2,wh)
 cy(x,20.49,z,5.26,1.18,glt,2)
 ball(x,22.92,z,2.58,3.34,2.58,go)
 for j in range(13):
  t=tau*j/13
  tree(x+9.53*cos(t),13,z+9.53*sin(t),rand(3.29,8.43),pick([0,3]))
# balcony planters, drooping flowers, completed return walls
for s in [-1,1]:
 for x in [15,21,27,33]:
  box(x*s,6.1,25,6,8.024,16,iv,46)
  box(x*s,14.1,25,6,.11,16,iv,46)
  box(x*s,9,26,5.96,18.34,3,wh)
  put('panel',x*s,14.19,24.39,5.84,9.15,1,wh,43)
  column((x-2.95)*s,14.15,24.21,.39,9.21)
  for j in range(4):
   put('leaves',(x+rand(-2.3,2.3))*s,20.7,23.4,2.1,rand(3.8,6.91),1,wh,pick([79,80]),rand(-.4,.4))
  box(x*s,23.47,24,6.04,.82,2.96,iv)
  tree(x*s,14.13,23.41,4.14,3)
 x=s*12.33
 box(x,13.56,26.41,1.5,15.1,6.53,iv)
 put('panel',x-s*.82,14.44,26.36,5.91,7.83,1,wh,44,-s*pi/2)
 put('panel',x-s*.825,22.79,26.37,5.9,5.72,1,wh,218 if s<0 else 215,-s*pi/2)
 column(x-1.05*s,14.2,23.41,.49,13.45)
 for zz in [23,25.2,28.7]:
  tree(x-s*1.31,14.22,zz,rand(2.9,4.4),pick([1,3]))
  put('leaves',x-s*1.35,20.4,zz,2.61,3.6,1,wh,79,s*pi/2)
# mural rotation
for j,q in enumerate(objs['panel'][1]):
 x,y,z=q[9:12]
 if q[15]==42 and z<306 and abs(x)<21:
  n=round((z-34)/9.5)
  mid=[4,2,1,7,0,3,6,5,8][(n//3*2+(x>0))%9]
  m=42 if 74<z<91 else 210+mid
  objs['panel'][1][j]=(*q[:15],m)

# rebuilt marble plinth
change('o',lambda x,y,z,q:q[15]%500==2 and abs(np.linalg.norm(q[3:6])*46-np.linalg.norm(q[6:9])*300)<.012 and abs(np.linalg.norm(q[:3])*46-np.linalg.norm(q[6:9])*74)<.012)
change('b',lambda x,y,z,q:q[15]%500==2 and abs(np.linalg.norm(q[:3])*.024-q[4]*.224)<.00012 and abs(np.linalg.norm(q[6:9])*.024-q[4]*.027)<.00012)
change('p',lambda x,y,z,q:q[15]==2 and z>1000 and q[4]==13 and q[0]==3)
for h,w,d,t,c,m in [(267.83,138,21,4.21,iv,0),(272,141,23,.69,go,2),(272.67,143,24,1.95,wh,201),(274.61,144,25,.36,glt,2),(274.96,146,26,1.09,wh,0)]:
 box(0,h,1044,w,t,d,c,m)
for i in range(-33,34):
 box(i*2.071,270.86,1033.36,1.05,1.18,1.61,wh,0)
for s in [-1,1]:
 box(s*68,263,1100,17,13.03,102,iv)
 for k in [22,36,50,64]:
  x=s*k
  box(x,211,1041,6.81,57.3,11,iv)
  for z in [1034.6,1044.1]:column(x,217.82,z,1.42,50.17)
  box(x,275.93,1040,9.11,.73,9.2,wa)
  if k<64:
   arch(x+s*7,261.45,1040.2,10,6.48,11.97)
   put('panel',x+s*7,226,1043.22,8.74,34.95,1,bl,10)
  else:
   for z in [1062,1088,1114,1140]:box(x,215,z,10,51,9,iv)
arch(0,248.06,1041,38.2,20,12.55)
for s in [-1,1]:
 for v in [276.6,280.,366.2,369.1]:
  for x in [22,36,50]:
   cy(s*x,v,1040,5.82,.48,glt,2)
def fountain(x,y,z,r):
 for m,w,h,a,c in [(0,2,0,.17,wh),(2,2.03,.17,.04,glt),(20,1.92,.21,.048,te),(0,.31,.21,.58,iv),(2,.78,.79,.106,go),(20,.72,.897,.049,bl),(0,.18,.95,.38,iv),(2,.45,1.32,.12,glt)]:cy(x,y+h*r,z,w*r,r*a,c,m)
 ball(x,y+1.58*r,z,.33*r,.36*r,.33*r,glt,65)
 for j in range(12):
  t=tau*j/12
  cy(x+r*.344*cos(t),y+r*.22,z+r*.344*sin(t),.057*r,.653*r,te,82)
def rail(x,y,z,w,a):
 def pt(v):return x+v*cos(a),z+v*sin(a)
 for h,ht,d,c,m in [(0,1.,1.5,iv,0),(2.91,.51,1.23,wh,0),(3.41,.18,1.39,go,2)]:
  box(x,y+h,z,w,ht,d,c,m,a)
 for j in range(round(w/1.83)):
  xx,zz=pt(((j+.5)/round(w/1.83)-.5)*w)
  cy(xx,y+1,zz,.48,1.93,wh)
  if j%7==0:
   cy(xx,y,zz,1.72,3.79,iv);ball(xx,y+4.52,zz,1.51,1.51,1.51,glt)
def parterre(x,y,z,k=0):
 cy(x,y,z,10.1,1.53,wh)
 cy(x,y+1.5,z,10.31,.24,go,2)
 cy(x,y+1.7,z,9.71,.22,0x3E5327,1)
 tree(x,y+1.78,z,rand(12,23),k)
 for i in range(6):
  t=i*pi/3
  tree(x+3.6*cos(t),y+1.68,z+3.6*sin(t),rand(2.85,5.14),3)
for s in [1,-1]:
 for j in range(4):
  x=s*(85+j*170);h=731.66-j*54
  box(x,193,1857,169,h-306,86,wh,54)
  for k in range(4):
   u=h-114-81*k
   box(x,u,1860,170,4.19,90,iv)
   box(x,u+4.19,1860,170,1.43,90.88,glt,2)
   for v in range(-3,4):
    xx=x+v*24
    column(xx,u-76,1904,2.43,76)
    if v<3:arch(xx+12,u-11.9,1903,20,12,5)
  for v in [-1,1]:
   xx=x+v*61
   cy(xx,132,1902,36,h-244,wh,54)
   for k in range(12):
    a=k*pi/6
    cy(xx+18.3*cos(a),h-195,1902+18.3*sin(a),2.26,84,wh)
   dome(xx,h-111,1902,19.5)
  box(x,h-108.51,1860,168.24,1.37,89.2,bl,55)
  box(x,h-107.15,1860,144,.34,7.16,wh,201)
  box(x,h-107.15,1860,9.4,.35,80,wh,201)
  fountain(x,h-106.78,1860,12.83)
  for v in [-1,1]:
   for k in range(5):
    parterre(x+v*(20+12.2*k),h-107.11,1837,pick([0,1,2]))
    if k<3:parterre(x+v*(19+11.6*k),h-107.11,1882,pick([0,2]))
   rail(x+v*81,h-107,1859,83,pi/2)
   for k in range(3):
    u=x+v*(19.4+20*k)
    column(u,h-107,1895.3,2.12,29.61)
    if k<2:arch(u+10*v,h-77.39,1895.3,17,8.93,3.96)
   box(x+v*39.5,h-68.49,1895.3,45,2.35,5.14,iv)
   box(x+v*39.5,h-66.24,1895.3,46.8,1.54,5.51,glt,2)
  rail(x,h-107,1902,166,0)
  box(x,202,1933,169,74,65,wh,54)
  for v in [-1,1]:
   box(x,275.98,1934,169,1.4,66,iv)
   for z in [1926,1946,1960]:tree(x+v*rand(9,76),277.41,z,rand(18,47),rand(0,1)>.5)
  for v in range(-3,4):box(x+v*24,5,1964,7,271,9,iv)
  for k in range(3):
   xx=x+(k-1)*52.
   parterre(xx,h,1784,2 if k!=1 else 0)
  rail(x,h,1814,167,0)
 for j in range(3):
  u=289+84*j
  w=64-j*16
  box((684+w/2)*s,112,1688,w,u-112,347,wh,54)
  box((684+w/2)*s,u,1688,w+5.91,3.1,346,iv)
  box((684+w/2)*s,u+3.1,1688,w+6.32,1.31,347,go,2)
  for k in range(17):
   z=1528+20*k
   column(s*(684+w),u-81,z,2.5,81)
   if k<16:arch((684+w)*s,u-9.98,z+10,16,10,4,pi/2)
   tree(s*(678+w),u+4.43,z,rand(13,34),pick([0,0,1,2]))
  rail((685+w)*s,u+4.34,1688,336,pi/2)
 for z in [1551,1678,1810]:
  x=720*s
  cy(x,128,z,68,346,wh,54)
  for i in range(14):
   t=i*pi/7;cy(x+34*cos(t),277,z+34*sin(t),3.28,197,iv)
  dome(x,474,z,35)
 # sky gardens
 for x,z,y,w,d in [(486,1164,311.68,184,149),(313,1113,315.68,231,194),(681,1348,337.68,282,196),(505,1181,385.68,130,117),(275,1150,416.68,158,112)]:
  f=z-d/2+2.22
  rail(s*x,y,f,w-3.02,0)
  rail(s*(x-w/2+2.4),y,z,d-4.36,pi/2)
  for t in range(5):
   xx=x+(t-2)*w*.18
   if t%2==0:parterre(s*xx,y,f+8.61,0 if t else 2)
   else:fountain(s*xx,y,f+8.79,5.1)
  for t in range(5):
   zz=f+25+t*(d-35)/5.
   parterre(s*(x-w/2+10),y,zz,pick([0,1,2]))
  if x==486:
   for zz in [1132,1165,1198]:
    fountain(s*424,y,zz,8.75)
    for i in range(14):
     t=i*tau/14
     box(s*424+10.67*cos(t),y+.05,zz+10.67*sin(t),.71,.13,4.82,go,2,t)
   for j in range(7):
    xx=s*(443+j*18)
    column(xx,y,1108,1.02,14.9)
    if j<6:arch(xx+9*s,y+14.9,1108,16.53,8.61,2.3)
   box(497*s,y+23.5,1108,112,1.18,3,wh)
   box(497*s,y+24.64,1108,113,.5,3.8,go,2)

# Imperial loggia, seating and suspended awnings
old=mark()
for s in [-1,1]:
 x=353+24*s
 box(x,124.69,392.2,18,.21,30.8,bl,55)
 box(x,124.875,392.2,18.36,.24,3.62,iv,201)
 box(353+26*s,124.85,385,7.33,.37,8.14,wh,201)
 for k in range(11):
  xx=353+s*(17+1.5*k)
  box(xx,124.74,377.26,.21,.33,30/48,glt,2)
 for z in [378,395,405]:
  for i in range(3):
   xx=353+(17+7*i)*s
   cy(xx,124.87,z,1.65,.63,wh)
   ball(xx,126.12,z,1.21,1.33,1.21,glt)
  rail(x,124.91,z,18,0)
for i in range(13):
 x=353+3.88*(i-6)
 if 348<x<358:continue
 put(pick(['court','cloak','tunic']),x,97,379+rand(-1.7,1.7),1.33,1.33,1.33,pick([0x772331,bl,0xF1CD71,iv]),1,pi)
# covered walk at city end
for j in range(4):
 z=500+j*12.45
 for s in [-1,1]:
  x=72+10.11*s
  column(x,169,z,.73,10.54)
  if j<3:arch(x,179.54,z+6.23,11.8,6.07,1.45,pi/2)
box(72,185.56,519,22.85,1.54,37.26,iv)
box(72,187.09,519,23.08,.51,37.6,go,2)
box(72,187.59,519,22.86,.36,37.1,bl,55)
# lower botanical layer
world(old)
for i in range(258):
 x=rand(87,398)
 z=rand(439,468)
 tree(x,12.6,z,rand(6.5,17.59),pick([0,0,1,2]))
for i in range(168):
 x=rand(45,209);z=rand(146,222)
 if 78<x<136 and z<186:continue
 tree(x,12.61,z,rand(5.2,14),pick([0,0,1,2]))

# tribune
for nm in ['b','panel']:
 change(nm,lambda x,y,z,q:315<x<397 and z>367 and z<395 and q[15]==73 and y>50)
change('c',lambda x,y,z,q:315<x<397 and z>376 and z<379 and q[0]<.27 and y<32.6)
old=mark()
for i in range(7):
 x=353+8*(i-3)
 put('panel',x,96.73,376.84,6.74,1.41,1,bl,71)
 box(x,96.83,376.72,6.84,.43,.74,go,2)
 box(x,98.08,376.72,6.91,.37,.79,go,2)
 for u in [-1,1]:
  cy(x+u*3.4,96.57,376.7,.25,1.93,go,2)
  cy(x+u*3.74,96.24,377.44,1.81,1.13,iv)
  tree(x+u*3.74,97.33,377.44,rand(3.61,6.8),0)
 for k in range(3):
  put('court',x+1.69*(k-1),96.81,378.85,1.4,1.4,1.4,pick([0xF1D2AD,0x6C2742,bl,iv]),1,pi)
for s in [-1,1]:
 x=353+s*29.4
 for j in range(3):
  xx=x-s*8.*j
  put('panel',xx+4.*s,102.83,379.62,3.57,14.98,1,bl,10)
 for yy in [99.01,113.34]:
  cy(x,yy,379,2.5,.57,glt,2)
for j in range(8):
 x=323.6+8.4*j
 cy(x,112.85,379,2.51,.54,go,2)
 cy(x,113.39,379,2.41,.88,wh)
for j in range(2):
 for k in range(15):
  x=353+(34.23+2.9*k)*(-1 if j else 1)
  if abs(x-420.66)<4.64 or abs(x-237.17)<4:continue
  box(x,113.46,398,2.95,1.02,3.79,iv,201)
  cy(x,114.44,398,1.23,1.26,wh)
  ball(x,116.16,398,1.21,1.24,1.21,go)
# decorative flutes on bridge piers
for s in [-1,1]:
 x,z=260.,425+8.07*s
 for a in [0,pi/2,pi,pi*1.5]:
  for u in [-1,1]:
   xx=x+sin(a)*3.93+cos(a)*3.01*u;zz=z-cos(a)*3.93+sin(a)*3.01*u
   column(xx,87.2,zz,.47,42.61)
  put('panel',x+sin(a)*4.03,123.35,z-cos(a)*4.03,4.75,6.07,1,wh,71,a)
 box(x,134.2,z,8.45,.42,8.45,wa)
 cy(x,136.86,z,6.13,.18,glt,2)
world(old)
for j in range(127):
 x=rand(99,340);z=rand(405,416)
 tree(x,12.73,z,rand(5.86,18.98),pick([0,0,2,1]))
old=mark()
for x in range(323,391,6):
 box(x,93.8,387,6,19.9,3.4,iv,0)
 put('panel',x,96.6,385.17,5.96,15.84,1,iv,32)
 column(x-3,96.49,384.68,.52,16.6)
box(353,112.63,386,70,1.88,5.22,iv)
box(353,114.5,386,70,.42,5.3,glt,2)
for j in range(5):
 z=443+j*5
 for i in range(8):
  x=235+12.41*i
  tree(x,10.+grade(x,z),z,rand(9.21,16.67),pick([0,2,1]))
world(old)
# relief
v=objs['peak'][0].reshape(-1,3,8)
a,b,c0=v[:,0],v[:,1],v[:,2]
m1,m2,m3=(a+b)*.5,(b+c0)*.5,(c0+a)*.5
v=np.stack([a,m1,m3,m1,b,m2,m3,m2,c0,m1,m2,m3],1).reshape(-1,8)
objs['peak']=(v,objs['peak'][1])
disp=cv2.imdecode(np.fromfile("人设图/新版油画_第一轮/Garthra-三维游览-v8-rock_face_03_disp-材质候选.jpg",np.uint8),0)
x,y,z=v[:,:3].T
def rock(t):
 h,w=disp.shape
 return disp[((z*.89+y*.25)*t*h).astype(int)%h,((x+.25*z)*w*t).astype(int)%w].astype('f')/255.-.5
h=rock(.0037)*29+rock(.0129)*14+rock(.023)*8+rock(.056)*3.3
v[:,1]+=h+1.5
triangles=v.reshape(-1,3,8)
f=np.cross(triangles[:,1,:3]-triangles[:,0,:3],triangles[:,2,:3]-triangles[:,0,:3])
f*=np.sign(f[:,1:2]);f/=np.linalg.norm(f,axis=1,keepdims=True)+1e-7
triangles[:,:,3:6]=triangles[:,:,3:6]*.84+f[:,None,:]*.16
with np.load('build/scene/Garthra-v8-statues.npz') as dat:
 for k in dat.files:objs[k[1:]]=(dat[k].reshape(-1,8),[])
qv=objs['victor'][1];keep=[]
for j,q in enumerate(qv):
 x,y,z=q[9:12]
 if abs(x)<161 or abs(x-359)<189 and 169<z<430 or (x<-950 and z>1500):
  k='horseA' if (j+(x>0))%3==0 or (x>0 and z<0) else 'horseB'
  if x<0 and z<0:k='horseB'
  objs[k][1].append((*q[:12],*color(pick([0xD59136,0xFFC767,0xCE9159,0xB68D5C])),q[-1]))
 else:keep.append(q)
qv[:]=keep
print('statues',len(objs['horseA'][1]),len(objs['horseB'][1]))

plants={}
with np.load('build/scene/Garthra-v8-trees.npz') as dat:
 for k in dat.files:
  kind,level,m=k.split('_')
  plants.setdefault((kind,level),[]).append((k,int(m)))
  objs[k]=(dat[k].reshape(-1,8),[])
seen=set();counts={'M':0,'H':0}
def plant(x,y,z,q):
 if q[15]%500 not in (50,51,52,53):return False
 key=(x,y,z)
 if key in seen:return True
 close=(140<x<566 and abs(z-303)<5) or (abs(x)<21 and 13<z<214) or (abs(x)<36 and -240<z<5) or (389<x<556 and 1050<z<1235 and y>280) or (169<x<350 and 400<z<450)
 mid=close or (abs(x)<147 and -500<z<1043) or (0<x<642 and 146<z<543) or (y>205 and x>-149 and z>885)
 if not mid:return False
 kind=['cypress','olive','pine','bloom'][int(q[15]%500)-50]
 level='H' if close else 'M';counts[level]+=1
 seen.add(key)
 h=q[4]
 ang=atan2(q[2],q[0])
 bot=y+.048*h
 for k,m in plants[kind,level]:
  tint=0x795237 if m==1 else wh if m>=79 else pick([0xE1E5C4,0xF9F5CE,0xFFFFED,0xD8E2BF])
  put(k,x,bot,z,h,h,h,tint,m+500*(q[15]>=500),ang)
 return True
change('leaves',plant)
print(counts)
print(sum(len(a)*len(b)//3 for a,b in objs.values()))
np.savez('build/scene/Garthra-v8-projection.npz',**{key+k:np.asarray(v[i],dtype='f') for k,v in objs.items() for i,key in enumerate(['v','i']) if len(v[1])})