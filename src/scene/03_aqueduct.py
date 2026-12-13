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
with np.load('build/scene/Garthra-v7-projection.npz') as zf:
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

random.seed(993)
# entrance avenue
for s in [-1,1]:
 for i in range(34):
  z=-208-11*i;xc=18*sin((z+189)*.009)
  x=xc+s*(15.5+rand(0,2.2))
  if i%4==1:
   cy(x,9,z,1.51,.87,iv)
   cy(x,9.87,z,.8,4.4,wa,0)
   cy(x,14.27,z,1.03,.58,go,2)
   ball(x,15.39,z,1.51,1.59,1.51,0xffdfa5,65)
  if i%4==2 or i%4==0:
   tree(x+s*rand(2,6),8.9,z,rand(10,20),0)
  for j in range(4):
   tree(x+s*rand(-.52,1.78),8.66,z+rand(-5,5),rand(.92,2.72),pick([1,2,3]))
for j in range(660):
 x=rand(-420,320);z=rand(-555,-213)
 if abs(x-18*sin((z+189)*.009))<24:continue
 if j<125:tree(x,8.63,z,rand(8,22),pick([0,3,1]))
 else:
  for i in range(4):tree(x+rand(-5,5),8.58,z+rand(-5,5),rand(1.8,6.),pick([0,1,2,3]))
# scenes at the bridge, the road and the fruit market
garb=[0x214F83,0x873B32,0x204951,0x335433,0xB37828,0xEBCA87,0x823C54,0x17486B,0x914027,0xE7D1A6,0x416357,0x6A2953]
def person(x,z,heading,mode=88,style=None,y=None,col=None,h=None):
 style=pick(['tunic','robe','court','cloak']) if style is None else style
 h=h or rand(.944,1.103)
 y=y if y is not None else 14.238 if z>21 else 14.204
 put(style,x,y,z,h,h,h,col or pick(garb),mode,heading)
def pair(x,z,theta,extra=0,y=None):
 f=(sin(theta),-cos(theta))
 person(x+f[0]*.8,z+f[1]*.8,theta,88,y=y)
 person(x-f[0]*.8,z-f[1]*.8,theta+pi+rand(-.25,.25),89,y=y)
 if extra:person(x+1.04*cos(theta),z+1.04*sin(theta),theta+pi/2,91,y=y)
for x,z,t in [(-8,-152,.25),(7,-132,-.71),(-7,-96,.4),(8,-63,1.13),(-7,-34,.87),(7,-17,.053),(-7,6,.17)]:
 pair(x,z,t,pick([0,1]))
for x,z in [(-10.88,-162),(-10.73,-74),(10.93,-102),(10.9,-40)]:
 person(x,z,pi*.5 if x<0 else -pi*.5,92)
for z in range(-280,-206,18):
 pair(rand(-6,6),z,rand(0,pi),0,9.03)
for s in (-1,1):
 for j in range(15):
  z=34+j*9.5
  if j%4==1:continue
  stall=[q for q in objs['b'][1] if q[9]*s>7 and abs(q[11]-z)<.1 and abs(q[10]-14.01)<.01 and abs(q[0]-1.85)<.04]
  if not stall:continue
  xx=stall[0][9]
  person(xx+s*1.46,z+rand(-.4,.4),s*pi/2,90,pick(['tunic','robe']),h=1.064)
  person(xx-1.54*s,z-.48,-s*pi/2+.21,91)
  if j%3!=1:person(xx-s*1.61,z+.59,-s*pi/2-.26,89)
  if j%3==0:person(xx-s*2.46,z+.18,-s*pi/2-.41,88)
for i,(x,z) in enumerate([(-6.3,26.4),(6.6,29.),(6.45,42.8),(-6.93,47.5),(-6.29,59.3),(6.6,61.6),(-6.75,73.7),(6.57,78.6),(6.91,92.4),(-6.66,101.),(6.78,109.8),(-6.84,119.6),(-6.73,134.),(6.9,147.),(-6.95,153.)]):
 pair(x,z,(-1 if x>0 else 1)*rand(.37,1.24),i%2)
for j in range(19):
 z=169+j*6.4
 pair(pick([-1,1])*rand(6.4,8.4),z,rand(-1,1),j%3==0)
for s in [-1,1]:
 for j in range(7):
  x=s*rand(7,10)
  person(x,-180+j*23,s*.27,93,pick(['court','robe','cloak','tunic']))
print('stationary actors',sum(1 for k,(_,b) in objs.items() for q in b if 88<=q[-1]<=93))

# court
def flower(x,y,z,r,k=8):
 for j in range(k):
  t=j*tau/k
  put('o',x-.61*r*sin(t),y+.61*r*cos(t),z,r*.31,r*.974,r*.273,glt,2,0,t)
 ball(x,y,z-.12*r,r*.84,r*.84,r*.51,go)
 ball(x,y,z-.32*r,r*.58,r*.58,r*.34,0x136080,94)
def lotus(x,y,z,r,h):
 for f in [0,.09,.855,.97]:
  cy(x,y+f*h,z,r*2.23,.383*r,go,2)
  cy(x,y+f*h+.383*r,z,r*2.42,.246*r,iv)
  cy(x,y+f*h+.63*r,z,r*2.34,.211*r,glt,2)
 for t in np.arange(0,tau,tau/18):
  xx=x+1.07*r*cos(t);zz=z+1.07*r*sin(t)
  put('o',xx,y+.895*h,zz,r*.296,r*(2.31+.81*cos(t*9)),r*.43,go,2,t,.044)
  ball(xx,y+.895*h,zz,.253*r,.389*r,.291*r,glt)
  put('o',xx,y+.113*h,zz,r*.285,r*1.78,r*.34,glt,2,t,.112)
# Goldsmith relief on the central tablet, feather fans on the colonnade
for s in [-1,1]:
 for x in (22,36,50):lotus(s*x,276,1040,2.7,99)
 for j in range(27):
  ball(16.39*s,295.09+j*2.32,1043.71,.87,.87,.88,glt)
 for j in range(10):
  x=s*(18.74+j*1.25)
  y=316.6+j*.9
  a=-s*(.117+.057*j)
  length=19+j*1.16
  put('o',x,y,1036.-.086*j,1.75,length,.92,go,2,0,a)
  put('o',x,y+.37,1035.58-.086*j,.37,length*.93,.32,glt,2,0,a)
 for j in range(12):
  t=j*pi/11
  ball((21.7+4.35*cos(t))*s,310.-4.2*sin(t),1035.6,1.41,1.46,1.37,glt)
 flower(21.83*s,310.,1034.41,4.24,12)
 for j in range(4):
  x=s*(23.24+11.8*j)
  flower(x,374.71,1037.25,1.68,8)
 for j in range(8):
  z=916+j*16
  cy(s*71.93,278.7,z,2.14,1.25,go,2)
  ball(s*71.93,280.33,z,1.76,1.96,1.76,0xFFD77B,65)
 for j in range(5):
  x=s*(18.9+12*j)
  box(x,272.7,1042.74,11.99,2.43,1.1,bl,62)
 for x in [1]:
  for p in range(16):
   xx=16.1*s
   box(xx,295.24+3.84*p,1043.97,1.06,.156,.46,go,2)
for m in [295.48,354.61]:
 for x in range(-14,15,4):flower(x,m,1043.7,1.46)
for s in [-1,1]:
 for i in range(7):
  z=906.+21*i
  xx=23.5*s
  cy(xx,218,z,3.21,.83,iv)
  cy(xx,218.83,z,3.41,.41,go,2)
  put('vase',xx,219.24,z,3.6,4.08,3.6,bl,8)
  for h,w in ((.075,1.98),(.46,3.44),(.89,2.11),(.949,2.11)):cy(xx,219.24+h*4.08,z,w,.19,go,2)
  tree(xx,222.77,z,rand(7.2,10.3),0)
  for j in range(5):
   t=j*1.257
   put('leaves',xx+1.16*cos(t),221.36,z+1.16*sin(t),2.32,2.8,1,wh,pick([79,80]),t)
# crown terraces
for q in list(objs['d'][1]):
 x,y,z=q[9:12];r=float(q[4])
 if r<13 or z<864 or z>1730 or abs(x)>842 or q[15]!=8:continue
 for pos in (.194,.398,.742):
  rad=r*sqrt(1-pos*pos)
  cy(x,y+pos*r,z,rad*2.037,.023*r,go,2)
 for j in range(32):
  t=j*tau/32
  rad=r*.961
  v=.283 if j%2 else .351
  put('o',x+rad*cos(t),y+v*r,z+rad*sin(t),.081*r,r*(.178 if j%2 else .37),.078*r,glt,2,t,.307)
  ball(x+rad*1.044*cos(t),y+.244*r,z+rad*1.044*sin(t),.056*r,.07*r,.056*r,0x66CBD9,94)
# gilded roofline along the wings
for s in [-1,1]:
 for j in range(11):
  x=s*(110+54*j)
  cy(x,205.6,823.,5.68,3,iv)
  cy(x,208.6,823,6.41,.6,go,2)
  if j%3==1:horse(x,209.2,823,5.89,-pi*.5+.44*s)
  else:
   put('vase',x,209.2,823,4.74,6.03,4.71,wa,0)
   ball(x,214.9,823,4.,4.9,4.,go)
  for k in range(1,14):
   cy(x+3.906*k*s,205.45,820,1.024,2.89,iv)
  box(x+27*s,208,820,54,.73,1.6,go,2)
for s in [-1,1]:
 for x,z,w,y in [(313,1019,225,308),(275,1097,152,409),(486,1092.5,178,304),(505,1125.5,124,378),(681,1253,276,330),(681,1285.5,220,445)]:
  for j in range(0,round(w/31)+1):
   xx=(x-w*.5+j*w/round(w/31))*s
   cy(xx,y+7,z,4.12,2.08,iv)
   cy(xx,y+8.93,z,4.44,.61,go,2)
   put('p',xx,y+9.5,z,3.71,11,3.71,go,2)
  box(x*s,y-2.49,z-1,w,2.17,2.36,bl,62)
# gateway (absolute height)
old={k:len(b) for k,(_,b) in objs.items()}
for x in [-43.5,-14.5,14.5,43.5]:
 lotus(x,408.8,851.48,2.17,51.2)
 cy(x,462.33,854,6.88,2.74,iv)
 cy(x,465.07,854,7.46,.65,go,2)
 put('vase',x,465.72,854,4.88,5.42,4.87,iv)
 cy(x,470.94,854,3.35,.71,go,2)
 ball(x,472.8,854,3.35,4.38,3.35,go)
for x in [-29,0,29]:
 for s in [-1,1]:
  for k in range(5):
   flower(x+8.26*s,412.7+5.92*k,867.07,.81)
  for z in [854.1,861.14]:
   cy(x+s*11.11,434.24,z,1.77,.31,go,2)
   cy(x+s*11.11,419.07,z,1.77,.31,go,2)
 for j in range(33):
  t=pi*(.5+j)/33
  xx=x+11.78*cos(t);y=443.3+14.8*sin(t)
  ball(xx,y,851.53,.82,.92,.52,0x176184 if j%2 else go,94 if j%2 else 2)
 for j in range(9):
  t=pi*(j+.5)/9
  xx=x+11.12*cos(t);y=443.3+13.88*sin(t)
  flower(xx,y,852.02,.626)
 flower(x,458.33,851.08,2.24,12)
 for s in [-1,1]:
  box(x+s*7.,460.03,850.91,11.7,.62,.7,go,2)
for k,(_,ins) in objs.items():
 for j in range(old.get(k,0),len(ins)):
  q=ins[j];ins[j]=(*q[:15],q[15]+500)

obj('fruit')
orb(-.24,.703,.153,.069,.068,.068,9,3,10)
orb(-.24,.775,.159,.028,.022,.014,5,3,6)
for nm in ('tunic','robe','court','cloak'):
 for q in objs[nm][1]:
  if q[-1]==91 and abs(q[9])>7.9 and 30<q[11]<190:
   objs['fruit'][1].append((*q[:12],*color(pick([0xCC4012,0xFF9524,0xDB2815])),q[15]))
# the street ensemble
def player(x,z,a):
 person(x,z,a,95,'tunic',col=pick([0x7C2923,0x0D6574,0x153D82]),h=1.076)
 xx=x-.366*sin(a);zz=z+.366*cos(a)
 cy(xx,14.81,zz,.635,.463,0x943823,1)
 cy(xx,15.278,zz,.64,.024,0xEDCE91,1)
 for y in (14.81,15.227):cy(xx,y,zz,.671,.062,go,2)
 for j in range(12):
  t=j*tau/12
  cy(xx+cos(t)*.314,14.87,zz+sin(t)*.314,.026,.383,0xD99F54,1)
for s,z0 in [(-1,54.98),(1,88.56)]:
 for j in range(2):
  z=z0+1.18*j
  player(s*7.46,z,pi*.5*s+.28-.12*j)
 for k in range(4):
  u=s*(5.64+.72*abs(1.5-k));z=z0-1.43+1.09*k
  person(u,z,-s*pi*.5+s*(k-1.5)*.53,96 if k%3!=2 else 89,pick(['tunic','robe','cloak']),h=(.879 if k==1 else 1.024))
# pigeons
obj("swift")
orb(.0,.104,0,.112,.085,.192,0,0,8)
orb(0,.181,.104,.069,.086,.068,0,0,7)
orb(0,.192,.176,.022,.018,.038,0,0,6)
for k in [-1,1]:
 for j in range(6):
  xx=k*(.3-.015*j);z=.01-.037*j
  tube([(k*.036,.14,.08,.034),(k*.201,.138,.097-.025*j,.049),(xx,.141,z,.042),(xx+k*.115,.15,z-.085,.005)],0,0,4)
 tube([(0,.126,-.144,.057),(k*.067,.132,-.316,.021)],0,0,5)
for j in range(17):
 q=rand(.81,1.22)
 put('swift',-7.49+rand(-2.5,1.5),14.267,-47+rand(-5.,4.),q,q,q,pick([wh,iv,0xAEC2D3,0x83909B]),97,rand(.21,1.42))
for j in range(9):
 q=rand(.77,1.1)
 put('swift',6.61+rand(-.62,.69),14.26,100+rand(-4.,5.),q,q,q,pick([wh,iv,0xAEC2D3]),97,rand(-1.09,-.51))

lathe('orchard',14,[(0,.024),(.465,.061),(.793,.167),(.96,.33),(1.,.507),(.98,.67),(.844,.871),(.583,.96),(.25,.981),(0,.892)])
old=objs['o'][1]
for q in old:
 x,y,z=q[9:12]
 if 8<abs(x)<14 and 15.<y<15.6 and 30<z<180 and q[15]==1 and q[4]<.42:
  objs['orchard'][1].append((*q[:15],98))
  if rand(0,1)<.24:
   cy(x,y+q[4]*.902,z,.018,.062,0x523618,1)
   put('o',x,y+q[4]*.993,z,.049,.116,.094,0x5D8022,1,rand(0,pi),1.184)
old[:]=[q for q in old if not (8<abs(q[9])<14 and 15.<q[10]<15.6 and 30<q[11]<180 and q[15]==1 and q[4]<.42)]
for j,q in enumerate(objs['vase'][1]):
 if 30<q[11]<225:
  objs['vase'][1][j]=(*q[:15],99)

np.savez('build/scene/Garthra-v71-projection.npz',**{key+k:np.asarray(v[i],dtype='f') for k,v in objs.items() for i,key in enumerate(['v','i']) if len(v[1])})