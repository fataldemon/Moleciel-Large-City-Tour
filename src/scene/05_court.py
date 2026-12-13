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
with np.load('build/scene/Garthra-v8-projection.npz') as zf:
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
# remove large conifers impinging on entrance and adjust garden setback
def clear(x,y,z,q):
 if -577<z<-194 and abs(x-18*sin((z+189.)*.009))<13.45 and y>=6:return True
 if 405<z<451 and 109<x<362 and y<34:return True
 return False
for nm in ['leaves','roof','c','b','o','t','panel']:
 change(nm,clear)

# gate central triangle and paired griffins
change('panel',lambda x,y,z,q:abs(abs(x)-27)<.3 and -3<z<-1 and q[15] in (10,24,25))
change('b',lambda x,y,z,q:abs(x)<.1 and abs(z+2.04)<.1 and q[15]==10)
box(0,50.47,-2.04,10,11,.61,bl,8)
obj('processional')
for i in range(46):
 for j in range(34):
  def pt(i,j):
   u=i/46;v=j/34
   k=.089*abs(u-.5)*2
   a=u*10*pi+.78*sin(v*4.)*sin(pi*v)
   w=.0102*sin(a)+.0022*sin(2*a)
   f=-(.07-.048*v)-w
   return (u-.5,k+(1-k)*v,f),(u,v)
  ps=[pt(i,j),pt(i,j+1),pt(i+1,j+1),pt(i+1,j)]
  for take in [(0,1,2),(0,2,3)]:
   pv,uv=zip(*(ps[k] for k in take))
   tri(*pv,*uv)
for s in [-1,1]:
 x=27*s
 put('processional',x,19.36,-2.11,10.54,37.94,11.31,bl,225)
 line((x-5.91,57.44,-2.62),(x+5.91,57.44,-2.62),.34,2,glt)
 for t in [-1,1]:
  ball(x+5.98*t,57.44,-2.62,.73,.73,.74,glt)
  box(x+t*5.79,56.73,-2.21,.54,1.31,1.24,wa)
 for i in range(9):
  box(x-4.82+1.205*i,57.06,-2.51,.288,.68,.39,glt,2)
# remove old fans
for nm in ['o','c','p','b']:
 change(nm,lambda x,y,z,q:15.1<abs(x)<40 and 301<y<346 and 1031.7<z<1036.52 and q[15] in (2,94))
def mount(fn,tag,rows):
 with np.load(fn) as data:
  for k in data.files:
   m=k[1:];v=data[k].reshape(-1,8)
   colorMat={'feather':(0xEBAC4D,226),'chase':(0xFFD378,226),'patina':(0x935323,226),'sapphire':(0x154D7B,227),'electrum':(0xFEE1B0,226),'gold':(0xE6AE53,226),'glaze':(0x0C3987,228)}
   c,mt=colorMat.get(m,(0xDAA047,226))
   print(k,'unknown') if m not in colorMat else None
   objs[tag+m]=(v,[])
   for x,y,z,w,h,d in rows:put(tag+m,x,y,z,w,h,d,c,mt)
mount('build/scene/Garthra-v9-regalia.npz','victory',[(16.76*s,303.71,1037.04,s*1.535,1.61,1.21) for s in [-1,1]])
for s in [-1,1]:
 for h in [308.,310.,312.]:
  box(19.1*s,h,1038.27,6.19,1.2,7.28,go,226)
# coupled pendent lamps
 for j in range(7):
  t=j*pi/3.;x=21.97*s
  cy(x,298.58,1036.64,.24,6.4,glt,226)
  ball(x,298.+.33*j,1036.58,.459,.51,.45,glt,226)
 cy(x,297.46,1036.62,2.76,.48,go,226)
 put('p',x,297.94,1036.62,2.8,1.54,2.8,glt,226)
 ball(x,296.28,1036.62,1.68,2.43,1.68,0xFDD492,65)
 for j in range(8):
  t=j*pi/4.
  cy(x+.939*cos(t),295.16,1036.62+.939*sin(t),.114,2.48,go,226)
 cy(x,294.87,1036.62,2.175,.37,glt,226)
 ball(x,294.3,1036.62,.71,1.,.71,0x0A3457,227)

if os.path.isfile('build/scene/Garthra-v9-dome.npz'):
 rows=[]
 for s in [1,-1]:
  for X,z,r in [(69,1063,18.447),(119,1130,44.),(504,1182,49.98),(582,1082,23.0112),(367,1223,18.2172),(753,1272,14.382)]:
   x=X*s
   y={69:334.22,119:337.92,504:459.9964,582:502.14203,367:576.2791,753:577.58875}[X]-r*.18
   def trim(dx,v,dz,q):
    t=math.hypot(dx-x,dz-z)/r
    if t>1.065 or v<y-.45 or v>y+1.57*r:return False
    return q[15] in [8,62,2,94] or (t<.001 and abs(v-y+.38)<.025)
   for k in ['o','d','c','p']:change(k,trim)
   for u,w,h,c,mt in [(-1.35,2.02,1.03,iv,0),(-.35,2.091,.32,glt,226),(-.07,2.039,.19,wh,0)]:
    cy(x,y+u,z,w*r,h,c,mt)
   rows.append((x,y,z,r,r,r))
 mount('build/scene/Garthra-v9-dome.npz','diadem',rows)
# Better low view into the pasture
random.seed(19)
for k in ['roof','b']:
 change(k,lambda x,y,z,q:365<x<451 and 415<z<465 and q[15] in (3,35,5,66,0) and y<49 and (q[15]!=0 or q[4]<.69 or (q[4]<5 and q[0]<2)))
 for j,q in enumerate(objs[k][1]):
  x,y,z=q[9:12]
  if abs(x+1175.8)<3 and abs(z+165.2)<3:
   q=list(q);q[10]+=2.31;objs[k][1][j]=q
for j in range(4):
 for i in range(2):
  x=373+21*j+3*i;z=423+21*i+1.5*sin(2*j)
  home(x,14.7,z,rand(12,15.2),rand(11,14),rand(14,24),rand(-.105,.105))
  for k in range(4):tree(x+rand(-7,7),13.38,z-8.27,rand(4,9),pick([1,0,0,3]))
# fixed shepherd and grass clumps
change('leaves',lambda x,y,z,q:-1266<x<-1238 and -214<z<-170 and q[4]>1)
old=mark()
for x,z,a in [(-1226,-186,-2.23),(-1207,-203,1.61)]:
 put("cloak",x,9,z,1.15,1.15,1.15,pick([0xBA7641,0x617081]),1,a)
 cy(x-.29,8.94,z-.3,.069,2.31,0x654635,1)
 ball(x-.29,11.24,z-.3,.115,.156,.115,0xA38251,1)
for j in range(18):
 x=-1236+j*2.65;z=-165.3+.32*(x+1236)
 cy(x,8.91,z,.163,1.34,0x806346,1)
 if j<17:
  for ty in [9.58,9.98]:segment((x,z),(x+2.65,z+.848),ty,.102,.081,0xAD8965,1)
obj('grassfield')
for j in range(11):
 t=rand(0,tau);w=rand(.012,.036);h=rand(.092,.34);x=rand(-.18,.18);z=rand(-.19,.19)
 tri((x-w*cos(t),0,z-w*sin(t)),(x+w*cos(t),0,z+w*sin(t)),(x+.45*h*sin(t),h,z-.45*h*cos(t)))
for j in range(6400):
 x=rand(-1268,-1179);z=rand(-222,-154)
 s=rand(.39,1.15)
 put('grassfield',x,8.966,z,s,s,s,pick([0x8B9342,0x89933D,0x99984C,0x999C4A,0x767E36]),1,rand(0,6.27))
 if j%11==0:ball(x,9+.146*s,z,.063,.097,.067,pick([0xEEE7A1,0xC84836,0xFFDC84]),1)
world(old)
# merino
herd=objs['ewes'][1]
obj('ewes')
orb(-.12,.753,0,.66,.437,.373,0,0,16)
for j in range(48):
 a=tau*j/48;u=math.acos(rand(-.91,.91))
 orb(-.12+.555*cos(u),.764+.343*sin(u)*cos(a),.296*sin(u)*sin(a),.131,.128,.127,0,0,6)
orb(-.736,.742,0,.131,.227,.102,0,0,8)
for j in [-1,1]:
 for k in [-1,1]:
  x=.409*j-.093;z=.216*k;t=1+(j>0)*2+(k>0)
  loft([(x,.016,z,.081,.062),(x-.014,.32,z,.05,.057),(x,.56,z,.097,.085),(x,.735,z,.141,.136)],1,t,7)
  orb(x+.023,.057,z,.087,.057,.071,2,t,7)
  orb(x,.611,z,.198,.218,.146,0,t,7)
orb(.46,.855,0,.32,.313,.279,0,5,10)
orb(.678,.921,0,.231,.245,.206,1,5,10)
orb(.866,.837,0,.181,.137,.132,1,5,10)
orb(1.008,.802,0,.066,.064,.093,2,5,8)
orb(.627,1.082,0,.215,.148,.209,0,5,9)
for s in [-1,1]:
 orb(.614,1.029,.24*s,.076,.056,.18,1,5,8)
 orb(.821,.962,.148*s,.048,.041,.023,2,5,8)
objs['ewes'][1].extend(herd)
for i in range(9):
 x=-1246.3+rand(-1.38,1.38)+i*1.65;z=-201+i*1.9
 h=rand(.77,1.26)
 put('ewes',x,8.995,z,h,h,h,pick([0xE9DEBF,0xCDBB9D,0xEFE7D8]),587,rand(-1.49,1.48))
v=objs['swift'][0].copy();v[:,:3]*=1.93
objs['gull']=(v,objs['gull'][1])
# round drum overhangs must stop above the square capitals
for i,q in enumerate(objs['c'][1]):
 x,y,z=q[9:12]
 if q[15]==56 and y>210 and abs(q[4]-16.1)<.01:
  q=list(q);q[4]=3.8;q[10]+=12.3;objs['c'][1][i]=q
# planted beds
for s in [1,-1]:
 for j in range(3):
  x=(425+j*67)*s
  box(x,311.58,1099.6,35,1.84,12.4,wh,201)
  box(x,313.36,1099.6,35.14,.35,12.65,glt,226)
  box(x,313.69,1099.6,33.26,.15,11.4,0x474D2E,1)
  for k in range(6):tree(x+5.41*(k-2.5),313.72,1099.7,rand(3,6.92),3)

# close, middle, and far closed volumes
plants={}
for fn in ['trees','groves']:
 with np.load('build/scene/Garthra-v'+('8' if fn=='trees' else '9')+'-'+fn+'.npz') as dat:
  for k in dat.files:
   kind,level,m=k.split('_')
   plants.setdefault((kind,level),[]).append((k,int(m)))
   if k not in objs:objs[k]=(dat[k].reshape(-1,8),[])
seen=set();counts={'L':0,'M':0,'H':0}
def renew(x,y,z,q):
 if q[15]%500 not in (50,51,52,53) or q[4]<.8:return False
 key=(x,y,z)
 if key in seen:return True
 seen.add(key)
 h=q[4]
 t=(-x-320)*.64557+(714-z)*.7637
 d=(x+320)*.7637+(714-z)*.64557
 near=1140<t<1450 and -266<d<20 or abs(d-102)<92 and 554<t<1004
 mid=abs(d)<406 and 251<t<1470 or abs(x)<321 and -690<z<1032 or 410<x<685 and 690<z<1300 and y>110
 level='H' if near and h>6 and rand(0,1)<.39 else 'M' if mid or near else 'L'
 counts[level]+=1
 kind=['cypress','olive','pine','bloom'][int(q[15]%500)-50]
 ang=atan2(q[2],q[0])
 bot=y+(.135 if q[15]>500 and math.hypot(q[0],q[2])>1.18*h else .048)*h
 wide=h*rand(.851,1.065)
 for k,m in plants[kind,level]:
  tint=0x725133 if m==1 else wh if m>=79 else pick([0xE1E5CD,0xECE5C6,0xFFF9DC,0xD0DDBB])
  if level=='L' and m>1:m=m+170
  put(k,x,bot,z,wide,h,wide,tint,m+500*(q[15]>=500),ang)
 return True
change('leaves',renew)
print(counts, 'old canopies',sum(q[4]>=.8 and q[15]%500 in [50,51,52,53] for q in objs['leaves'][1]))
for k,(v,arr) in objs.items():
 if k.split('_')[0] not in ['bloom','olive','pine','cypress']:continue
 for i,q in enumerate(arr):
  x,y,z=q[9:12];t=z-bend(x)
  if -188<t<-9 and abs(x)<1500 and y<12:
   q=list(q);q[11]=bend(x)+(18.+abs(t)*.137 if t>-78 else -214-abs(t)*.119);q[10]=12.1 if t>-78 else 8.5;arr[i]=q

print(sum(len(a)*len(b)//3 for a,b in objs.values()))
np.savez('build/scene/Garthra-v9-projection.npz',**{key+k:np.asarray(v[i],dtype='f') for k,v in objs.items() for i,key in enumerate(['v','i']) if len(v[1])})