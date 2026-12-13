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
with np.load('build/scene/Garthra-v9-projection.npz') as zf:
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


for start in (23848,23883):
 for q in objs['c'][1][start:start+7]:
  j=q.copy();j[9]=52.5;objs['c'][1].append(j)
for z in (141,236):
 box(52.5,6,z,3.4,7.86,4.56,wa)
 box(52.5,23.17,z,2.32,6.8,3.39,iv)
 box(52.5,23.2,z,2.72,.47,3.81,wh)
 box(52.5,29.52,z,2.94,.51,3.85,wa)
 if z==236:
  box(55.08,6,z,3.69,25.6,4.9,iv)
  for y,w,h,c,m in [(13.2,4.1,1.02,wa,0),(22.8,4.08,.42,go,2),(29.53,4.19,.5,wh,0),(30.,4.22,1.21,bl,47),(31.18,4.44,.69,wh,0),(31.85,4.32,.21,glt,2),(32.,4.04,.69,iv,0)]:
   box(55.,y,z,w,h,w+1.14,c,m)
  dome(55.,32.68,z,2.15)
  for s in [-1,1]:column(55.12+s*1.4,13.9,z-2.385,.31,15.8)
# One world elevation per spillway, including the pool and the lip.
A=objs['b'][1];old=mark()
falls=[]
for i,f in enumerate(A[:old['b']]):
 if f[15]!=17:continue
 x,y,z=map(float,f[9:12]);g=grade(x,z)
 if abs(f[0]-13.7)<.02:
  for j in range(i,i+5):
   row=list(A[j]);row[10]+=g;row[15]+=500;A[j]=tuple(row)
  top=g+y+f[4];low=g+y+.96
  falls.append((x,low,top,z,13.89,1.))
  # full stone bed, basin & grooved cap
  box(x,g+y-8,z+24.1,14.24,top-g-y+6.65,49.26,wa)
  box(x,low-16,z-3,25.4,15.24,24.,wa)
  for s in [-1,1]:
   box(x+s*8,top+.52,z+9.,2.49,.41,22.76,wh)
   box(x+s*8,top+.9,z+9.,2.42,.102,22.7,glt,2)
   box(x+s*8,top-1.12,z+35,2.05,1.76,31.19,wh)
   box(x+s*12.,low-.48,z-3,.77,.92,23.94,iv)
  box(x,low-.53,z-14.37,24.77,.93,.95,iv)
  box(x,low-1.23,z-14.71,25.17,.36,.44,glt,2)
  print('step',i,round(grade(x,z+25)-g,2),round(top-A[i+1][10]-A[i+1][4],5))
  row=list(A[i+1]);row[11]+=.46;row[8]-=.92;A[i+1]=tuple(row)
 elif f[0]==23.:
  up=A[i-1];bas=A[i+1];top=up[10]+up[4]+grade(up[9],up[11]);low=bas[10]+bas[4]+grade(bas[9],bas[11])
  falls.append((x,low,top,z,23.,1.51))
world(old)
change('b',lambda x,y,z,q:q[15]%500==17 and (q[0]==23. or abs(q[0]-13.7)<.02))
for k in ['b','roof','c']:
 change(k,lambda x,y,z,q:(q[15]<500 and y>9 and y<45 and abs(x-103)<15 and 456<z<480 and abs(q[0])<24 and q[4]<45))
obj('cascades')
for x,low,top,z,w,D in falls:
 mid=top-low
 zs=[(1.,-.05),(.18,.034),(-.76,.0),(-1.17,-.084),(-1.54,-.37),(-1.81,-.84),(-2.01,-1.42),(-2.3,-3.04)]+[(-2.28-2.74*sqrt(j/25.),-3.08-(mid-2.6)*j/25.) for j in range(1,26)]
 rows=[]
 for dz,dy in zs:
  t=max(0.,-dy/mid)
  r=[]
  for j in range(37):
   u=j/36.
   q=.091*sin(94*u+x)+.093*cos(38*u+x)+.036*sin(274*u)
   r.append((x+(u-.5)*w*(1.+t*.054),top+dy,z+dz-(D-1.)+q*min(1.,-dy*.34+.03)*(1.+t*1.36)))
  rows.append(r)
 for j in range(1,len(rows)):
  a,b=rows[j-1:j+1];u=zs[j-1][1]/mid+1;v=zs[j][1]/mid+1
  for n in range(36):
   tri(a[n],a[n+1],b[n],(n/36,u),((n+1)/36,u),(n/36,v))
   tri(b[n],a[n+1],b[n+1],(n/36,v),((n+1)/36,u),((n+1)/36,v))
  for n in [0,-1]:
   A1,B1=a[n],b[n];quad(A1,B1,(*B1[:2],z+.54),(*A1[:2],z+.54))
 for i in range(42):
  ball(x+rand(-.504,.504)*w,low+.012,z-5+rand(-1.36,1.08),rand(.75,2.88),rand(.29,1.47),rand(.84,2.1),wh,598)
put('cascades',0,0,0,1,1,1,wh,517)
print(len(falls))


del objs['o'][1][3538:3564]
# a carved colonnaded parapet with shell and lotus finials
lathe('turned10',18,[(.0,.0),(.93,.0),(.93,.07),(.74,.11),(.72,.16),(.48,.2),(.49,.32),(.79,.48),(.93,.54),(.94,.60),(.75,.68),(.59,.75),(.56,.83),(.88,.87),(.99,.93),(.99,1.),(.0,1.)])
for x in range(-70,71,14):
 box(x,276.03,1032.58,2.5,3.44,2.46,wh,201)
 box(x,279.41,1032.58,2.86,.36,2.88,iv)
 box(x,279.74,1032.58,2.59,.23,2.56,glt,2)
 box(x,279.96,1032.58,2.32,.25,2.31,wh)
 cy(x,280.21,1032.58,1.62,.31,go,2)
 ball(x,281.11,1032.58,1.23,1.61,1.23,0x11689F,8)
 for j in range(8):
  a=j*pi/4;put('o',x+.27*cos(a),280.34,1032.58+.27*sin(a),.366,1.35,.41,glt,2,a,-.36)
 if abs(x)>53:put('turned10',x,281.79,1032.58,.59,.87,.59,go,2)
 box(x,276.35,1031.332,1.75,2.69,.095,bl,8)
 for j in range(8):
  a=j*pi/4;put('o',x,277.73,1031.19,.198,.714,.237,glt,2,0,a)
 ball(x,277.73,1031.08,.46,.48,.36,go)
for j in range(10):
 x=-63+14*j
 box(x,276.04,1032.58,11.64,.44,1.54,wa)
 box(x,278.61,1032.58,11.64,.42,1.74,wh)
 box(x,279.,1032.58,11.67,.153,1.68,glt,2)
 for k in range(-4,5):
  put('turned10',x+k*1.258,276.42,1032.58,.95,2.2,.95,wh)
  cy(x+k*1.258,277.62,1032.58,.93,.14,glt,2)
box(0,272.88,1031.92,142.,1.51,.25,bl,47)
box(0,272.72,1031.79,142.39,.149,.28,glt,2)
box(0,274.38,1031.79,142.39,.15,.28,glt,2)
for x in range(-69,70,6):
 box(x,268.51,1033.18,1.93,3.41,2.57,iv,201)
 ball(x,270.04,1031.96,1.22,1.48,.63,go,2)


vbird=np.load("build/scene/Garthra-v10-aves.npz")["vaves"]
for k in ['swift','gull']:
 ins=objs[k][1];objs[k]=(vbird,ins)
 if k=='gull':
  for j,q in enumerate(ins):
   # give each flock its own local time
   v=j//16
   q[15]=310+v
   q[:9]*=.85 if v!=7 else .898
   if v==7:
    q[9:12]=[rand(-32,34),rand(509,539),rand(985,1012)]
   if v==6:q[9:12]=[rand(0,56),rand(340,375),rand(701,721)]
   if v==8:q[9:12]=[rand(289,329),rand(601,624),rand(1019,1062)]
   if v==9:q[9:12]=[rand(529,590),rand(776,799),rand(1220,1270)]
   if v==4:q[10]+=25
 else:
  for q in ins:q[:9]*=.78;q[10]+=.072


def plant10(x,y,z,h,t):
 a=rand(0,6.28);w=h*rand(.76,1.16)
 for k in objs:
  if k.startswith(t+'_M_'):
   m=int(k.rsplit('_',1)[1])
   col=0x6B4932 if m==1 else wh if m>=79 else pick([0xDEDDB5,0xD0D7A8,0xA6C29D,0xE3D89F])
   put(k,x,y,z,w,h,w,col,m,a)
for i in range(48):
 x=rand(26,64);z=rand(186,219)
 plant10(x,13.3,z,rand(3.3,10.4),pick(['olive','olive','cypress','bloom']))
for i in range(6):
 x=rand(31,57);z=rand(195,217)
 plant10(x,13.,z,rand(10.,17.4),pick(['olive','bloom']))
for s in (-1,1):
 for j in range(10):
  x=s*16.18;z=287+j*8.
  box(x,11.8,z,2.68,3.4,3.03,iv,201)
  box(x,15.2,z,2.98,.34,3.31,wa)
  plant10(x,15.47,z,rand(4.87,7.2),'cypress' if j%3==1 else 'bloom')
  if j%3==1:
   cy(x-s*1.9,14,z,1.07,.74,wh)
   cy(x-s*1.9,14.72,z,.49,3.7,wa)
   cy(x-s*1.9,18.35,z,1.01,.33,go,2)
   ball(x-s*1.9,19.27,z,1.03,1.35,1.03,wh,98)

print(sum(len(a)*len(b)//3 for a,b in objs.values()))
np.savez('build/scene/Garthra-v10-projection.npz',**{key+k:np.asarray(v[i],dtype='f') for k,v in objs.items() for i,key in enumerate(['v','i']) if len(v[1])})