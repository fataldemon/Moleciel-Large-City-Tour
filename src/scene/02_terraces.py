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
with np.load('build/scene/Garthra-v7-core.npz') as zf:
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

random.seed(5421)
Z=303;L=176;E=543;R=94
# position around a hairpin, two straights and start boxes
def outline(i,r):
 a=R+r
 if i<36:return L+(E-L)*i/36,Z-a
 if i<43:
  t=(i-36)*pi/14
  return E+a*cos(pi*.5-t),Z-a+(39+r*.38)*(1-cos(t))
 if i<54:return E+a,Z+(-1+2*(i-43)/11)*(a-(39+r*.38))
 if i<61:
  t=(i-54)*pi/14
  return E+a*cos(t),Z+a-(39+r*.38)*(1-sin(t))
 if i<97:return E-(E-L)*(i-61)/36,Z+a
 t=(i-97)*pi/28
 return L-a*sin(t),Z+a*cos(t)
cols=[0x164C93,0x8F2929,0x156059,0xEEE2BD]
# miniature 3D figures in terraces
obj('crowd')
for q in range(5):
 def pa(i,h,r):return (r*cos(i*1.25664),h,r*sin(i*1.25664))
 a,b=q,q+1
 for p,q0,d in [(pa(a,.02,.33),pa(b,1.04,.248),pa(b,.02,.33)),(pa(a,.02,.33),pa(a,1.04,.248),pa(b,1.04,.248))]:
  tri(p,q0,d)
 tri(pa(a,1.04,.248),(0,1.18,0),pa(b,1.04,.248))
 tri(pa(a,1.07,.168),(0,1.435,0),pa(b,1.07,.168),(1,0),(1,0),(1,0))
 tri(pa(a,1.07,.168),pa(a,1.37,.14),pa(b,1.07,.168),(1,0),(1,0),(1,0))
# layered banks
for i in range(125):
 def row(r):
  x,z=outline(i,r);u,v=outline(i+1,r)
  return (x+u)*.5,(z+v)*.5,math.hypot(x-u,z-v),atan2(v-z,u-x)
 def seg(r,y,h,d,c=iv,m=0):
  x,z,w,a=row(r)
  box(x,y,z,w+.36,h,d,c,m,a)
 x,z,w,a=row(0)
 u,v=outline(i,0)
 seg(0,-42,89,5.1,iv,66)
 seg(0,44.5,1.6,6.31,go,2);seg(0,46,2.2,7.04)
 seg(0,22.4,1.6,6.03)
 for b in [0,1]:
  y=1.8+b*22
  put('panel',x+sin(a)*2.81,y,z-cos(a)*2.81,w*.967,20.7,1,wh,32 if b==0 else 71,a)
  column(u+sin(a)*2.68,y,v-cos(a)*2.68,.876,20.8)
 seg(-40,11,8.64,2.3,iv);seg(-40,19.42,.49,2.72,go,2)
 gate=43<=i<54
 if gate:
  x1=E+53
  box(x1,14,z,4,21,w+1,wa)
  put('panel',x1-2.17,14.6,z,w*.989,19.3,1,iv,32,-pi/2)
  column(x1-2.5,14,v,.726,20.6)
  box(x1+21,34,z,48,2.1,w+.27,iv)
  box(x1+21,36,z,49,.74,w+.36,go,2)
  if i%2:horse(x1+3,36.74,z,5,pi)
 else:
  for j in range(35):
   rad=-39+j*1.046
   y=20.15+j*.756
   seg(rad,12,y-12,1.4,iv if j in (11,23,34) else 0xBBA587,0)
   xx,zz,wd,ang=row(rad)
   if j in (11,23,34):continue
   for l in range(int(wd/.707)):
    if rand(0,1)<.061 or (i%4==0 and l<3):continue
    t=l*.707-wd*.5+.34
    color1=pick([0xBBB3A2,0xDAA460,0x51412E,0x8A5439,0x758087,0xE0D2B3,0x3D3844,cols[(i//5)%4],cols[(i//5)%4]])
    put('crowd',xx+t*cos(ang),y,zz+t*sin(ang),.94,rand(.78,1.09),.92,color1,72,ang)
  if i%4==0:
   x2,z2,wd,ang=row(-26)
   put('panel',x2,29,z2,wd*.71,3.3,1,cols[(i//5)%4],10,ang+pi)
 column(u,48,v,.786,9.31)
 if w>4.4:arch(x,57.3,z,w-1.12,3.19,2.3,a)
 seg(0,60.33,1.12,4.14,iv);seg(0,61.44,.48,4.63,go,2)
 if i%5!=4 and not gate:
  x2,z2,wd,ang=row(-10.4)
  put('b',x2,55.41,z2,wd+.01,.36,18.8,cols[(i//5)%4],73,ang)
  x3,z3,wd,ang=row(-19.7)
  put('panel',x3,53.48,z3,wd+.02,2.04,1,cols[(i//5)%4],73,ang+pi)
  if i%5 in [0,3]:cy(x3,31.36,z3,.221,24.12,go,2)
 if i%9==1 or i in [35,42,54,60]:
  box(u,43,v,8,18,8,iv,71);box(u,60,v,9,1.39,9,wh)
  box(u,61.4,v,9.37,.54,9.37,go,2)
  if i%2:horse(u,62,v,5.73,a-pi*.5)
  else:dome(u,62,v,4.21)
# track and marble spina
box(359,-35,Z,563,48.85,192,iv,66)
put('c',L,14.02,Z,123,.72,122,0xF0CCA1,36)
box(388,14.03,Z,425,.75,111,0xF0CCA1,36)
for x in [178,302,426]:
 box(x+58,14.8,Z,116.4,2.56,10.3,iv,66)
 box(x+58,17.3,Z,116.45,.47,10.83,go,2)
 box(x+58,17.76,Z,116.39,.64,9.93,iv)
 box(x+58,18.41,Z,116.17,.06,8.6,te,20)
for i in range(31):
 x=182+11.78*i
 if i%5==0:
  for j in range(3):box(x,18.5+j*1.42,Z,10-j,1.47,10-j,wa if j!=1 else go,0 if j!=1 else 2)
  if i%10==0:
   put('p',x,22.9,Z,6.2,25+7*(i==10),6.2,0xDDB888,66)
   ball(x,48.1+7*(i==10),Z,2.2,2.5,2.2,glt)
  else:horse(x,22.9,Z,8.7,0)
 else:
  cy(x,18.5,Z,5,.91,iv)
  tree(x,19.38,Z,rand(7,14),1 if i%2 else 3)
for s in [-1,1]:
 for j in range(31):
  x=181+j*11.84
  box(x,14.91,Z+s*5.36,.82,3.88,.8,iv)
  if j%2==0:ball(x,19.26,Z+s*5.36,1.36,1.38,1.36,glt)
for x in [172,549]:
 for k in [-1,0,1]:
  cy(x,14.74,Z+k*3.4,3.11,1.9,iv)
  put('p',x,16.68,Z+k*3.4,2.37,7.3,2.37,go,2)
# imperial tribune overlooking the long side
box(353,0,394,64,44,28,iv,71)
for j in range(8):
 x=323.6+j*8.4
 column(x,44,379,1.12,21)
 if j<7:arch(x+4.2,65,379,7.4,3.8,3)
box(353,68.76,393,67,2.55,32,iv)
box(353,71.32,393,68,1.04,33,go,2)
dome(353,72.45,393,15.6)
for x in [327,379]:horse(x,72.43,385,7.3,-pi*.5)

obj('courser')
orb(-.035,.616,0,.44,.156,.155,0,0,20)
orb(-.29,.651,0,.206,.196,.176,0,0,16)
orb(.252,.647,0,.192,.205,.166,0,0,16)
loft([(.23,.54,0,.11,.124),(.23,.73,0,.19,.151),(.286,.84,0,.149,.123),(.344,.968,0,.107,.094),(.406,1.061,0,.085,.071),(.445,1.10,0,.06,.055)],0,0,18)
tube([(.403,1.038,0,.09),(.45,1.071,0,.107),(.52,1.055,0,.081),(.606,.996,0,.057),(.665,.96,0,.061),(.70,.95,0,.026)],0,0,16)
orb(.661,.956,0,.05,.045,.058,2)
for side in [-1,1]:
 z=.11*side
 def sph(x,y,k,r,h,d,m=1):orb(x,y,k*side,r,h,d,m,0,9)
 def strand(seq,m=1,N=7):
  tube([(x,y,k*side,r) for x,y,k,r in seq],m,0,N)
 strand([(.421,1.105,.045,.023),(.414,1.147,.056,.022),(.44,1.217,.08,.001)],0)
 sph(.52,1.072,.069,.019,.014,.009,3)
 sph(.524,1.078,.073,.005,.005,.003,1)
 sph(.672,.975,.047,.014,.011,.009,3)
 sph(.44,1.021,.066,.061,.059,.047,0)
 strand([(.63,.911,.01,.008),(.62,.963,.063,.009),(.61,1.025,.03,.008),(.61,1.027,0,.008)])
 strand([(.446,1.142,.01,.012),(.476,1.052,.104,.012),(.57,.984,.072,.011),(.612,.945,.064,.008)])
 sph(.606,.949,.062,.021,.019,.012)
 strand([(.606,.95,.068,.006),(.51,.914,.104,.006),(.367,.897,.132,.006),(.165,.998,.10,.006)],2)
 for i in range(12):
  a=i/12
  strand([(.362-.224*a,1.095-.285*a,.006,.021),(.315-.225*a,1.081-.29*a,.051,.021),(.283-.204*a,1.03-.258*a,.085,.014),(.25-.213*a,1.003-.234*a,.097,.001)],2)
 # pasterns and hooves
 h=-.29+side*.105
 strand([(-.294,.735,.087,.093),(-.28,.594,.113,.106),(-.251+side*.053,.48,.121,.076),(h-.093,.30,.122,.037),(h-.08,.258,.122,.031),(h-.025,.113,.123,.022),(h,.078,.123,.031),(h,.035,.123,.025)],0,10)
 sph(h+.016,.031,.123,.054,.034,.041,2)
 raised=side<0
 x1,y1=(.456,.444) if raised else (.286,.30)
 x2,y2=(.362,.248) if raised else (.321,.069)
 strand([(.244,.736,.088,.082),(.27,.581,.10,.083),(.273,.497,.105,.058),(x1,y1,.111,.041),((x1+x2)*.5,(y1+y2)*.5,.11,.025),(x2,y2,.11,.026),(x2+.011,y2-.036,.11,.033)],0,11)
 sph(x2+.03,y2-.04,.11,.052,.034,.039,2)
 sph(-.075,.728,.14,.156,.14,.037,4)
 for i in range(8):sph(-.21+i*.037,.645-.025*sin(i*pi/7),.17,.014,.042,.009)
for m in range(11):
 k=(m-5)*.011
 tube([(-.445,.754,k,.023),(-.543,.707,k,.029),(-.589,.574+k,k,.027),(-.664,.488+1.3*k,k,.021),(-.762,.494+2*k,k,.001)],2)

obj('cart')
# local coordinates in metres; rim and spokes
for s in [-1,1]:
 z=.914*s
 for a in np.arange(0,tau,.7853982):
  tube([(-2.93,.716,z,.033),(-2.93+.689*cos(a),.716+.689*sin(a),z,.031)],1,1,6)
 for dz in [-.043,.043]:
  tube([(-2.93+.675*cos(t),.716+.675*sin(t),z+dz,.049) for t in np.linspace(0,tau,33)],1,1,7)
 orb(-2.93,.716,z,.127,.127,.219,1,1)
 tube([(-3.53,.499,.67*s,.078),(-2.246,.499,.67*s,.078),(-2.229,1.29,.67*s,.071)],1)
 tube([(-3.432,.535,.657*s,.044),(-2.971,1.082,.657*s,.042),(-2.21,1.286,.657*s,.048)],1)
 tube([(-2.26,.627,.65*s,.052),(-1.51,1.14,.114*s,.05),(.51,1.4,.104*s,.054)],2)
 tube([(-3.062,.538,.185*s,.113),(-2.695,.941,.153*s,.129),(-2.909,1.343,.165*s,.146)],2)
 tube([(-2.76,1.757,.185*s,.097),(-2.54,1.58,.262*s,.082),(-2.241,1.638,.209*s,.056)],0)
 tube([(-2.21,1.64,.213*s,.016),(-1.106,1.37,.73*s,.016),(.92,1.739,.79*s,.016)],2,0,5)
orb(-2.924,.511,0,.736,.15,.794,2)
orb(-2.235,.98,0,.172,.41,.75,0)
orb(-2.81,1.555,0,.202,.411,.282,0)
orb(-2.653,1.99,0,.134,.167,.138,3)
orb(-2.687,2.106,0,.163,.126,.165,1)
for i in range(2):
 x=315+i*3
 z=270+i*8
 put('cart',x,14.785,z,1,1,1,[0xA32726,0x1354A6][i],75)
 for j in [-1,1]:
  put('courser',x,14.79,z+.76*j,1.97,1.97,1.91,[0x65321B,0x38231A,0xE1D3BD,0xAF7952][2*i+(j>0)],74)

lathe('t',7,[(0,0),(.89,.12),(1,.39),(.72,.75),(0,1)])
# western valley, split by the continued course of the river
rng=np.random.default_rng(123)
n=329
xx,vv=np.meshgrid(np.linspace(-4750,-1340,n),np.linspace(-2850,2310,n))
xx=xx.astype('f');vv=vv.astype('f')
river=485.+165.*np.sin((-xx-1570)/351)+110*np.sin((-xx-1570)/256)
zz=vv+river
npick=lambda n0:cv2.resize(rng.standard_normal((n0,n0)),(n,n),interpolation=2)
flank=np.clip((np.abs(vv)-79.)/850,0,1)
p=np.clip((-xx-1344)/640,0,1)
woods=npick(13)*16+npick(37)*6.6+npick(84)*2.8+npick(220)*1.4
height=-12+np.clip((abs(vv)-81)/48,0,1)*(23+flank**1.6*(95+44*np.cos(xx*.00281+vv*.005)+.45*woods)+woods*.32)
height+=np.clip((vv-322)/730,0,1)*(135+37*np.sin(xx*.004)+woods*1.2)
height=height*p-21*(1-p)
A=np.stack([xx,height,zz],axis=2)
V=np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,:-1],A[1:,1:],A[:-1,1:]],axis=2).reshape(-1,3,3)
norm=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);norm/=np.linalg.norm(norm,axis=1,keepdims=True)
objs['valley']=(np.concatenate([V.reshape(-1,3),np.repeat(norm,3,axis=0),np.zeros((V.size//3,2))],axis=1),[])
put('valley',0,0,0,1,1,1,wh,69)
box(-3460,-3,238,2420,2.44,1960,te,12)
rng7=np.random.default_rng(997)
for row,col in rng7.integers([28,109],[272,307],(17800,2)):
 x,y,z=A[row,col]
 if y<2. or abs(vv[row,col])<109.:continue
 f=.36+.28*cos(x*.017+z*.011)+.29*sin(z*.024-x*.007)+.18*sin(z*.064)
 if rng7.uniform()>.34+.61*f:continue
 h=rng7.uniform(9.,22.)
 x+=rng7.uniform(-7,7);z+=rng7.uniform(-7,7)
 a0=rng7.uniform(0,pi);k=int(rng7.choice([50,51,51,52,53]))
 for ang in [a0,a0+pi/2]:
  put("leaves",x,y-h*.17,z,h*1.22,h,1,0xD6E8CC,k+500,ang)
for j in range(4500):
 row=random.randint(63,243);col=random.randint(158,303)
 x,y,z=A[row,col]
 if y>2.5 and abs(vv[row,col])>111.:
  h=rand(7,26)
  v=pick([0x3C5734,0x6F7637,0x426443,0x738B4B])
# avenue approaches
for i in range(168):
 t=rand(0,pi)
 x=176-112*sin(t);z=303+112*cos(t)
 if abs(z-308)<22:continue
 tree(x,14,z,rand(10,19),pick([0,1,2]))
for i in range(18):
 a=tau*i/36
 x=176-105*sin(a);z=303+105*cos(a)
 if abs(z-308)<15:continue
 cy(x,10,z,3,7,iv);cy(x,17,z,3.55,.6,go,2)
 tree(x,17.6,z,15,1)
for i in range(82):
 x=rand(170,620)
 for s in [-1,1]:
  tree(x,14,Z+106*s+rand(-3,4),rand(12,22),pick([1,3,1,0]))

random.seed(254312)
for style,nm in enumerate(['tunic','robe','court','cloak']):
 src,ls0=objs[nm]
 obj(nm);objs[nm][1].extend(ls0)
 for tri0 in src.reshape(-1,3,8):
  x,y,z=tri0[:,:3].mean(0)
  mat=tri0[0,7]
  if y>1.435 and z>.055 and (mat in (7,8) or (mat==1 and 1.544<y<1.604 and abs(x)<.073)):continue
  for e in tri0:
   v=e.copy()
   if mat==2 and v[1]>1.428:v[7]=10+style
   verts.append(v.tolist())
 # braided hair, pins, veil and belt knot
 for s in [-1,1]:
  for i in range(5):
   a=i*.213
   tube([(s*.044,1.705,-.02,.014),(s*(.075+a*.037),1.666,.068-a*.11,.019),(s*(.087+a*.029),1.606,.053-a*.114,.013),(s*.099,1.566-.058*a,.027-a*.18,.004)],1,0,6)
  if style in [1,2]:
   tube([(s*.127,1.355,.088,.012),(s*.084,1.281,.134,.009),(0,1.192,.152,.007)],3,0,6)
   for k in range(9):
    a=k/8
    orb(s*(.128-.121*a),1.355-.161*a,.094+.055*sin(a*1.52),.009,.011,.008,4,0,6)
   for k in range(10):
    a=.031*k
    orb(s*(.087+.031*sin(k*.72)),1.49-a,-.078-.23*a,.028,.038,.029,1,0,7)
  else:
   tube([(s*.19,1.358,.016,.016),(s*.15,1.297,.102,.018),(s*.076,1.207,.139,.011),(0,1.171,.147,.009)],6,0,7)
   orb(s*.158,1.316,.096,.023,.026,.019,3,0,7)
 for k in range(2):
  tube([(.031,.993,.121,.022),(.052,.866,.142,.022),(.082-k*.05,.743,.163,.018),(.111-k*.078,.69,.176,.012)],3 if k else 6)
 # hands
 for s in [-1,1]:
  for k in range(4):
   a=.056+k*.016
   tube([(s*.242,.751,a,.009),(s*.239,.696,a+.016,.009),(s*.231,.684+.002*k,a+.024,.005)],2,3 if s<0 else 4,5)
# botanical layers
b=objs['leaves'][1]
sample=list(b)[::2]
for v in sample:
 x,y,z=v[9:12];h=v[4];kind=int(v[-1])
 if not ((abs(x)<275 and -180<z<531) or (abs(x)<520 and 484<z<1330) or (abs(x)<420 and -280<z<-180)):continue
 if kind==50:continue
 if not abs(x)<20 and rand(0,1)>.45:continue
 if h>5 and kind in (51,52):
  cy(x,y,z,h*.039,h*.58,0x604127,76)
  for j in range(4):
   t=rand(0,tau)
   shaft(x,y+.251*h,z,.021*h,.334*h,0,rand(-1.04,-.64),t,0x5C482B,76)
 for j in range(9 if h>4.9 else 6):
  t=j*2.39
  xx=x+cos(t)*h*rand(.112,.29); zz=z+sin(t)*h*rand(.112,.29)
  lo=(.54 if kind==52 else .311 if kind==51 else .18)
  size=h*rand(.282,.481)
  put('leaves',xx,y+h*rand(lo,.69),zz,size,size*.872,1,pick([0xC7BC87,0xDCDAB2,0xEEF3CC,0xD9DBAB]),pick([77,78]),rand(0,pi),rand(-.46,.46))
# remove oversized round buds and build trailing flowers over shop arcades
obs=objs['o'][1]
obs[:]=[q for q in obs if not (9<abs(q[9])<19 and 28<q[11]<220 and 16.65<q[10]<22 and abs(q[0]-.33)<.008)]
for v in list(objs['panel'][1]):
 x,y,z=v[9:12]
 if v[-1] not in [42,44] or z>209:continue
 sign=1 if x>0 else -1
 for k in range(4):
  zz=z+rand(-4.15,4.15)
  h=rand(1.26,2.46)
  put('leaves',x-sign*1.32,19.97-h,zz,rand(1.17,2.65),h,1,wh,pick([79,80]),sign*(-pi/2)+rand(-.38,.38),rand(-.155,.155))
 if v[-1]==44:
  for j in [-1,1]:
   put('leaves',x-sign*1.36,19.85,z+j*3.9,rand(1.89,3.51),rand(3.32,5.93),1,wh,pick([79,80]),sign*(-pi/2),rand(-.18,.18))
for z in [69,141,236]:
 for x in [-10,10]:
  for i in range(6):
   h=rand(2.,5.7)
   put('leaves',x+rand(-2,2),31.65-h,z-2.51,rand(2,3.44),h,1,wh,pick([77,78,79,80]),rand(-.6,.6))

for q in list(objs['b'][1]):
 x,y,z=q[9:12];m=int(q[15])
 if m not in (3,35) or not (5<y<44 and -300<x<850 and 38<z<590):continue
 w,h,d=np.linalg.norm(np.array(q[:9]).reshape(3,3),axis=1)
 if 6<w<33:box(x,-23,z,w+.21,y+23.35,d+.21,wa,66,atan2(q[2],q[0]))
for j in range(225):
 x=rand(83,589);z=rand(418,470)
 if abs(x-356)>41:tree(x,13,z,rand(10,23),pick([0,1,1,3,2]))

for k in range(2180):
 x=rand(1490,2040);z=rand(-1580,1120)
 h=rand(12,34)
 v=min(1.,max(0.,(max(x,-z+310)-1190.)/460))
 y=-26.44+v*v*(3-2*v)*(42+6*sin(x*.027)*cos(z*.015))
 if y>1:put('t',x,y-4,z,h*.63,h,h*.62,pick([0x3C5734,0x6F7637,0x426443,0x738B4B]),70)

random.seed(3701)
def bend(x):return .00025*x*x+34*sin(x*.008)**3
start=np.array([-320.,714.]);wall=np.array([-783.,bend(-783)+13])
axis=wall-start
L=np.linalg.norm(axis);D=axis/L;N=np.array([-D[1],D[0]])
def spot(t,u=0):return start+t*D+u*N
def wp(q):return float(q[9]+320)*D[0]+float(q[11]-714)*D[1],float(q[9]+320)*N[0]+float(q[11]-714)*N[1]
def keep7(q):
 x,y,z=q[9:12]
 if x>-240 or z>846 or z<-1250:return True
 t,u=wp(q)
 if abs(x+783)<12 and abs(z-wall[1])<12:return False
 if abs(u)<18 and 183<t<704 and y>2:return False
 if abs(u)<25 and -52<t<=185 and (y>=37 or t<12):return False
 if abs(u)<14 and t>L+34 and y>1.7:return False
 if x<-505 and z<bend(x)-234 and y>4 and t<1910:return False
 if x<-150 and z<-503 and y>4:return False
 if -912<x<-831 and -30<z<157 and abs(x+876)<8 and y<12 and q[15]!=12:return False
 return True
for nm,(_,ins) in objs.items():
 if nm not in ['earth','mnt','farm','valley','peak','gull','court','tunic','robe','cloak']:
  ins[:]=[q for q in ins if keep7(q)]
# world space
prior7={k:len(v[1]) for k,v in objs.items()}
a=atan2(D[1],D[0])
def run(A,B,H,E,count,w=1,main=False,post=5):
 d=B-A;l=np.linalg.norm(d);d=d/l;n=np.array([-d[1],d[0]])
 a=atan2(d[1],d[0]);span=l/count;g=(E-H)/l
 def part(k,t,v,u,b,h,deep,c,m,skew=False):
  x,z=A+t*d+u*n
  put(k,x,H+t*g+v,z,b,h,deep,c,m,a)
  if skew:
   v=list(objs[k][1][-1]);v[1]=g*b;objs[k][1][-1]=tuple(v)
 for j in range(count):
  t=span*j;s=t+.5*span;y=H+t*g
  r=8.1*w;opening=span-r
  rise=min(opening*.59,17.7*w)
  bottom=-6.2*w-rise
  x,z=A+t*d
  box(x,-24,z,r,y+24-3*w,11.4*w,iv,0,a)
  for side in [-1,1]:
   xx,zz=A+t*d+n*(5.7*side*w)
   box(xx,-15,zz,3.7*w,y+bottom+15,1.72*w,wh,0,a)
   if y>61:box(xx,y+bottom-19*w,zz,2.47*w,17*w,1.97*w,wa,66,a)
  for v,b,h,deep,c,m in [(bottom-2.1*w,10.5,1.76,13.8,iv,0),(bottom-.38*w,10.84,.48,14.15,go,2),(bottom,10,.72,13.3,wh,0)]:
   part('b',t,v,0,b*w,h*w,deep*w,c,m,True)
  if z<bend(x)-2 and z>bend(x)-214:
   box(x,-6,z,r*1.55,11,15*w,wa,66,a)
   box(x,4.9,z,r*1.6,1,15.5*w,iv,0,a)
  part('arch',s,bottom,0,opening+.15,rise+.35,10.9*w,wh,0,True)
  for f,dp,ma,co in [(1,11.27,0,wa),(.948,11.43,0,iv),(.928,11.57,0,0xEBC693)]:
   part('band',s,bottom,0,opening*f,rise*f,dp*w,co,ma,True)
  for side in [-1,1]:
   part('b',s,-8.19*w,side*5.82*w,2.18*w,4.12*w,.66*w,wh,0,True)
   part('b',s,-6.06*w,side*5.98*w,1.79*w,1.26*w,.61*w,go,2,True)
   for b1 in [-1,1]:
    part('b',t+b1*r*.401,bottom-17.68*w,side*5.6*w,.73*w,16.4*w,.96*w,iv,0,True)
  for v,b,h,c,m in [(-6.36,11.5,4.82,iv,0),(-4.61,11.74,.54,go,2),(-3.91,12.17,.69,wh,0),(-3.25,12.66,1.14,iv,0),(-2.18,12.2,1.81,bl,10)]:
   part('b',s,v*w,0,span+.021,h*w,b*w,c,m,True)
  for side in [-1,1]:
   for v,b,h,c,m in [(-1.93,1.4,2.86,wh,0),(.96,1.63,.22,go,2),(1.15,1.7,.37,iv,0)]:
    lo=0;hi=0
    if L+351<np.dot(A-start,D)<L+657 and j==0 and count in (17,31):lo=6.5
    if count==11 and j==2 and side==-1:hi=13.
    if count==11 and j==10 and side==1:hi=6.3
    if count==10 and j==0 and side==1:lo=6.3
    part('b',s+.5*(lo-hi),v*w,side*5.62*w,span+.03-lo-hi,h*w,b*w,c,m,True)
   if (j==0 and count in (17,31)) or (count==10 and j==0 and side==1):continue
   part('b',t,-6*w,side*5.68*w,r*1.26,7.91*w,2.34*w,iv,0,True)
   part('b',t,1.88*w,side*5.68*w,r*1.31,.39*w,2.52*w,go,2,True)
   if main and j%post==2 and not (abs(x+783)<82):
    u=side*8.72*w
    part('b',t,-36*w,u,10*w,40*w,7*w,iv,0)
    part('b',t,-24*w,u+side*3.53*w,4.54*w,22*w,.22*w,bl,10)
    for v,wd,h,m,col in [(1,10.6,1.8,0,iv),(2.8,11.1,.53,2,go),(3.32,11.5,.82,0,wh)]:
     part('b',t,v*w,u,wd*w,h*w,wd*w*.77,col,m)
    xx,zz=A+t*d+u*n
    cy(xx,y+4*w,zz,6*w,1.3*w,iv)
    horse(xx,y+5.26*w,zz,6.94*w,a+side*.58)
    box(xx,-6,zz,8.1*w,y+6-35*w,6.87*w,wa,66,a)
   elif j%2==0:
    part('b',t,2.19*w,side*5.68*w,1.93*w,1.04*w,1.93*w,wh,0)
    xx,zz=A+t*d+side*5.68*w*n
    ball(xx,y+3.87*w,zz,1.28*w,1.57*w,1.28*w,glt)
  part('b',s,-.72*w,0,span+.01,.729*w,10.3*w,te,81,True)
 box(B[0],-24,B[1],8.18*w,E+23.14,11.4*w,wh,0,a)
def block(t,u,y,b,h,dep,col=iv,m=0):
 x,z=spot(t,u)
 box(x,y,z,b,h,dep,col,m,a)
def pillar(t,u,y,r,h):
 x,z=spot(t,u);column(x,y,z,r,h)
run(start,spot(L-156),277,102,14,1.17,True,6)
run(spot(L-156),spot(L-78),102,86,2,1.17)
run(spot(L-78),wall,86,77,2,1.17)
run(wall,spot(L+248),77,58,6,1.17,False)
run(spot(L+248),spot(L+655),58,46,11,1.03,True,7)
run(spot(L+655),spot(L+971),46,39,10,.88,False)
run(spot(L+655),np.array([-433,-924]),46,32,31,.788)
run(spot(L+352),np.array([-1522,-17]),54.93,39,17,.85)
print('route',start,wall,spot(L+248),spot(L+655),spot(L+971))


# headworks
block(-24,0,-25,49,301.4,47,wa,66)
block(-41,0,257,22,77,49,wh)
block(-42,0,332,25,2.3,51,wa)
block(-42,0,334.16,25.5,.72,52,go,2)
block(-42,0,334.9,26,1.4,52,iv)
block(-29.7,0,303,2,21,16,dk,10)
block(-30.2,0,323,3,2,18,go,2)
block(-27.38,0,277.,2.66,33,14.87,wh,82)
block(-29,0,309.,5.62,1.28,14,te,81)
block(-13,0,275,28,2.03,30,te,81)
for side in [-1,1]:
 block(-14,side*15,253,32,25,3.5)
 block(-14,side*15,278,32,.85,4,glt,2)
 block(-14,side*15,278.85,32,.84,4)
 block(-29,side*9.2,274,4,38,3)
 block(-29,side*9.2,312,5,.5,3.33,glt,2)
 block(-13,side*20,253,26,49,11,iv)
 block(-13,side*20,301,27,1.53,12,go,2)
 block(-13,side*20,302.53,28,.76,13)
 for t in [-22,-11,-3]:
  pillar(t,side*15,279.68,1.,22.21)
 x,z=spot(-12,side*20);cy(x,303.2,z,10.6,3.2,wh);dome(x,306.35,z,6.7)
 block(-1,side*10.5,260,5,19,10)
 for t in [-24,-20,-16,-12,-8]:
  x,z=spot(t,side*4)
  for k in range(8):
   ball(x+rand(-3,3),277.08,z+rand(-3,3),rand(1.1,3.4),rand(.12,.8),rand(.98,2.7),0xDEFCFF,82)
for side in [-1,1]:
 pillar(-28.38,side*10.62,277.,1.2,47.9)
 pillar(-28.38,side*18.76,277.,1.2,47.9)
 block(-29,side*14.8,308,2.33,13,4.6,bl,10)
 block(-29,side*14.8,320,2.58,1.04,5.1,go,2)
 block(-26,side*8.6,276.1,6.,4.74,2.4)
 block(-26,side*8.6,280.7,6.2,.83,2.8,go,2)
block(-29,0,325.15,3.1,1.24,44)
block(-29,0,326.41,3.3,.39,45,go,2)
block(-29,0,326.84,3.45,1.36,45)
# traversable wall crossing, open waterway
for side in [-1,1]:
 u=side*12.4
 block(L,u,-16,19,103,10.73)
 block(L,u,84,20,3.68,11,wh)
 block(L,u,87.68,20.7,.76,11.9,glt,2)
 block(L,u,88.44,21.43,1.2,12.46,iv)
 block(L,u+side*5.5,54,7,27,.38,bl,10)
 for t in [-7,0,7]:pillar(L+t,u+side*5.64,52,.92,32)
 x,z=spot(L,u)
 cy(x,89.64,z,10,2,iv)
 horse(x,91.64,z,9.82,a+side*.37)
block(L,0,-12,17,81,18,wa,66)
for t,y in [(L+655,46),(L+352,54.93),(L+971,39)]:
 x,z=spot(t)
 cy(x,-6,z,21,y+5.6,iv)
 cy(x,y-3,z,23.6,2,wa)
 cy(x,y-1.05,z,24,.48,go,2)
 cy(x,y-.52,z,23.5,.62,te,81)
for x,z,y in [(-433,-924,32),(-1522,-17,39),(*spot(L+971),39)]:
 cy(x,6,z,18,y-7,iv)
 cy(x,y-1,z,20,1,go,2)
 cy(x,y,z,18,.4,te,81)
 cy(x,8,z,49,2,iv)
 cy(x,10,z,46.5,.65,te,81)
 for j in range(7):
  t=j*tau/7
  xx=x+8.87*cos(t);zz=z+8.87*sin(t)
  cy(xx,10,z+8.87*sin(t),2.54,y-9,wh,82)
  cy(xx,10.48,zz,4.8,.47,wh,82)
for k,v in objs.items():
 for j in range(prior7.get(k,0),len(v[1])):
  q=v[1][j];v[1][j]=(*q[:15],q[15]+500)

# valley estates
rng=random.Random(7414)
for j in range(820):
 x=rand(-1153,-433);z=rand(224,868);t,u=wp([0]*9+[x,0,z])
 if abs(u)<20 or z<bend(x)+66 or (z>570 and x>-580):continue
 y=14+min(1.,(z-bend(x)-12)/200)*(6+4*sin(x*.021)+2*cos((z-bend(x))*.05)+6*cos(x*.008+(z-bend(x))*.023))
 tree(x,y-1,z,rand(10,25),pick([0,0,1,3]))
for k in range(115):
 t=rand(51,640);b=pick([-1,1])*rand(12,27)
 x,z=spot(t,b);y=14+min(1.,(z-bend(x)-12)/200)*(6+4*sin(x*.021)+2*cos((z-bend(x))*.05)+6*cos(x*.008+(z-bend(x))*.023))
 if t<210:y=63
 tree(x,y-1,z,rand(12,26),pick([0,0,1,3]))
def field(x,z):
 return -1470<x<-211 and -1115+bend(x)<z<-245+bend(x)
def free(x,z):
 t,u=wp([0]*9+[x,0,z])
 return field(x,z) and abs(u)>23 and abs((x+1206)*.765+(z+334))>35 and abs((x+1010)*.21+z+99)>28
def row(x,z,ex,ez,stride,size,kind):
 count=int(math.hypot(x-ex,z-ez)/stride)
 for i in range(count):
  if rand(0,1)<.14:continue
  t=i/count;u=x+t*(ex-x);v=z+t*(ez-z)
  if free(u,v):tree(u+rand(-.83,.83),8.72,v+rand(-.83,.83),size*rand(.76,1.3),kind if kind<4 else pick([1,2,3]))
for j in range(-10,1):
 for i in range(-5,10):
  x=140*j*.92-110*i*.392;z=140*j*.392+110*i*.92
  if free(x,z):
   if i%3==0 or rand(0,1)<.44:row(x,z,x+128.8,z+54.88,5.6,rand(4.,7.6),4)
   if j%3==0 or rand(0,1)<.31:row(x,z,x-43.12,z+101.2,8.1,rand(5.,13.),pick([4,4,0]))
for j in range(105):
 x=rand(-1495,-200);z=rand(-980,130)
 if not free(x,z):continue
 for k in range(rng.randint(5,22)):
  u=x+rand(-44,44);v=z+rand(-47,47)
  if free(u,v):tree(u,8.66,v,rand(9,23),pick([0,0,1,1,2,3]))
for j in range(680):
 x=rand(-1580,-225);z=bend(x)-rand(207,264)
 if abs(x+946)>24:tree(x,8.5,z,rand(8,23),pick([0,1,1,3]))
def villa(x,z,w,d,h,a):
 box(x,7,z,w,h+2,d,pick([0xFFE5C4,wh,wa]),35,a)
 box(x,8.4+h,z,w+1,.69,d+1,iv,0,a)
 put('roof',x,9+h,z,w+2,3.41,d+2,pick([0x91452E,0xB5583C,0xBD764A]),5,a)
 box(x,9+h,z,2,4.7,2,wa,0,a)
for x,z in [(-1152,-151),(-952,-348),(-1307,-273),(-1070,-541),(-765,-222),(-523,-400),(-740,-827),(-539,-692),(-812,-624),(-1398,-134),(-940,-791),(-1124,-700),(-344,-626)]:
 A=rand(-.4,.48)
 if not free(x,z):continue
 def pl(f,g):return x+f*cos(A)-g*sin(A),z+f*sin(A)+g*cos(A)
 villa(x,z,45,19,14,A)
 for i in [-1,1]:
  u,v=pl(21*i,-18)
  villa(u,v,12,32,9,A)
  for j in range(8):
   u,v=pl(i*8,-35-j*8)
   if free(u,v):tree(u,8.9,v,rand(10,19),0)
 u,v=pl(17,0)
 villa(u,v,12,12,21,A)
 u,v=pl(0,-21)
 box(u,8.96,v,56,.19,33,wa,0,A)
 for j in range(20):
  u,v=pl(rand(-52,52),rand(13,40))
  tree(u,8.86,v,rand(10,20),pick([1,0,2]))
for i in range(21):
 x=rand(-1430,-375);z=rand(-880,120)
 if free(x,z):villa(x,z,rand(16,29),14,rand(7,11),rand(-1,1))

obj('ewes')
orb(0,.743,0,.777,.471,.363,0,0,12)
orb(-.27,.76,0,.478,.48,.391,0,0,8)
orb(.44,.84,0,.312,.398,.341,0,0,8)
orb(.751,.931,0,.266,.254,.219,1,0,8)
orb(.92,.82,0,.204,.194,.153,2,0,8)
for s in [-1,1]:
 orb(.669,1.029,s*.245,.124,.063,.122,1,0,7)
 orb(.855,.99,s*.177,.041,.035,.043,2,0,6)
 for t in [-1,1]:
  tube([(t*.47,.58,s*.197,.114),(t*.51,.286,s*.174,.066),(t*.505,.014,s*.185,.054)],1,0,6)
orb(-.7,.68,0,.137,.173,.093,0,0,6)
for k in range(2):
 seen=[]
 for i in range(103):
  t=1260+120*k+rand(-40,44);q=(-89 if k==0 else 112)+rand(-26,25)
  if any((t-u)**2+(q-v)**2<5.4 for u,v in seen):continue
  if t<1241 and q>-101 and k==0:continue
  seen.append((t,q))
  x,z=spot(t,q)
  a0=rand(-2.86,3.09);co=pick([0xDCCAB0,0xFAF0DA,0xEEE3CB,0xDDD1B6,0xC3B297]);size=rand(.77,1.22)
  put('ewes',x,9,z,size,size,size,co,587,a0)
for j in range(2850):
 t=rand(1203,1330);u=rand(-165,-55)
 if sin(t*.3)+cos(u*.25)+.5*sin(t*.033+u*.4)<-.31:continue
 x,z=spot(t,u)
 h=rand(.095,.274);put('leaves',x,8.95,z,h*1.86,h,1,0xffed96,551,rand(0,pi))
for i in range(26):
 t=1205+i*5;u=-48+sin(i*.24)*8
 x,z=spot(t,u)
 tree(x,8.68,z,rand(6.,11.),1)
for j in range(21):
 t=1217.+j*4.2;u=-123.
 x,z=spot(t,u)
 box(x,8.86,z,.21,1.7,.21,0xA78058,1,a)
 if j<20:
  x,z=spot(t+2.1,u)
  for y in (9.54,10.14):box(x,y,z,4.23,.15,.115,0xA48151,1,a)

# from Niante's western ridge to the mountain pass and back
knots=np.array([[-3330,2126,380],[-3420,2096,360],[-3810,1830,559],[-3930,1410,449],[-4135,1004,580],[-4040,540,462],[-4105,62,638],[-3860,-535,476],[-3570,-1040,578],[-3240,-1620,358],[-2720,-1980,504],[-2220,-2120,421],[-1640,-2450,597],[-1120,-2330,460],[-620,-2490,552],[30,-2460,420],[555,-2330,548],[1060,-2210,366],[1560,-1920,449],[2025,-1730,167],[2440,-1350,446],[2830,-880,559],[2970,-350,354],[3140,230,531],[2960,810,451],[2600,1300,607],[2170,1800,506],[1730,2110,558],[1240,2310,436],[694,2350,571],[92,2130,477],[-450,1810,492],[-540,1784,514]],float)
s=np.clip((-knots[:,1]+1500)/2000,0,1)
knots[:,1]-=1000*s*s*(3-2*s)
px,pz=knots[19,:2]
road=[]
for j in range(1,len(knots)-2):
 A,B,C,E=knots[j-1:j+3]
 count=int(np.linalg.norm(B-C)/11)
 for u in np.arange(count)/count:
  road.append(B+(C-B)*(3-2*u)*u*u+.5*u*(1-u)*((1-u)*(C-A)-u*(E-B)))
road=np.vstack([road,knots[-2]])
J=np.arange(len(road));W=np.gradient(road[:,:2],axis=0);W/=np.linalg.norm(W,axis=1,keepdims=True)
R=np.stack([-W[:,1],W[:,0]],axis=1)
taper=np.clip(np.minimum(J,len(J)-1-J)/27.,0,1)
road[:,2]+=taper*(16*np.sin(J*.115)+11*np.sin(J*.224)+7*np.sin(.045*J))
nr=97
rr=np.linspace(-1,1,nr)
dd=(.35*rr+.65*rr**3)*1230.
rays=road[:,:2]-[-542,130]
rays/=np.linalg.norm(rays,axis=1,keepdims=True)
U=road[:,0:2,None]+rays[:,:,None]*dd
rn=np.random.default_rng(4621)
rock=sum(cv2.resize(rn.normal(size=(len(J)//st,nr//st)),(nr,len(J)),interpolation=cv2.INTER_CUBIC)*co for st,co in [(13,39),(6,26),(3,15),(1,6)])
height=(road[:,2,None]-68+rock*np.clip(abs(dd)/125,0,1)-abs(dd)*.53)
height-=np.maximum(0,abs(dd)-700.)*.8
gx=U[:,0];gz=U[:,1]
val=np.hypot(gx-px,gz-pz)
height-=np.maximum(0,1-val/150)*125.
A=np.stack([gx,height,gz],axis=2).astype('f')
V=np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,:-1],A[1:,1:],A[:-1,1:]],axis=2).reshape(-1,3,3)
norm=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);norm/=np.linalg.norm(norm,axis=1,keepdims=True)+1e-8
objs['rampart']=(np.concatenate([V.reshape(-1,3),np.repeat(norm,3,axis=0),np.zeros((V.size//3,2))],axis=1),[])
put('rampart',0,0,0,1,1,1,wh,584)
def cbox(x,y,z,b,h,d,m=85,c=iv,a=0):
 box(x,y,z,b,h,d,c,m+500,a)
for j,(x,z,h) in enumerate(road[:-1]):
 dx,dz,dy=road[j+1]-road[j]
 w=math.hypot(dx,dz)
 a=atan2(dz,dx)
 xx=x+dx*.5;zz=z+dz*.5;y=h+dy*.5
 def along(l,v,H,b,c,m):
  cbox(xx,l+y,zz,w+.8,H,b,m,c,a)
  ins=objs['b'][1];q=list(ins[-1]);q[1]=dy*(w+.8)/w;ins[-1]=tuple(q)
 low=-174 if (x>1850 and x<2180 and z<-1390) else -141
 if not (math.hypot(x-px,z-pz)<51):
  along(low,0,14-low,24,iv,85)
  along(11,0,4,27.2,wa,85)
  along(15,0,2.6,28.7,wh,85)
  if j%2==0:cbox(x,h+17,z,8.3,3.8,27,85,iv,a)
 if j%10==0 and j>1 and math.hypot(x-px,z-pz)>57:
  major=(j%50==0)
  b=39 if major else 30
  H=85 if major else 54
  cbox(x,h-123,z,b,H+123,b,85,wh,a)
  cbox(x,h+H-12,z,b*1.09,7,b*1.09,85,wa,a)
  cbox(x,h+H-5,z,b*1.15,5,b*1.15,85,iv,a)
  for s in [-1,1]:
   cx=x-s*sin(a)*b*.503;cz=z+s*cos(a)*b*.503
   cbox(cx,h-15,cz,10,H-4,.66,86,bl,a)
   for b1 in [-1,1]:
    cbox(cx+b1*.415*b*cos(a),h-74,cz+b1*.415*b*sin(a),3.4,H+68,4,85,iv,a)
  if major:
   put('d',x,h+H,z,b*.96,b*.56,b*.96,bl,586)
   put('p',x,h+H+b*.48,z,4.1,21,4.1,glt,585)
  else:put('p',x,h+H,z,b*.98,18,b*.98,bl,586)
# seven portals
j=np.argmin(np.hypot(road[:,0]-px,road[:,1]-pz))
x,z,h=road[j]
a=atan2(W[j,1],W[j,0])
cbox(x,66,z,134,h-40,39,85,iv,a)
for k in range(-3,4):
 u=x+k*18*cos(a);v=z+k*18*sin(a)
 cbox(u,3,v,17,64,31,85,go,a)
 for s in [-1,1]:cbox(u+8*s*cos(a),-24,v+8*s*sin(a),3.6,99,36,85,iv,a)
for s in [-1,1]:
 cbox(x+68*s*cos(a),-40,z+68*s*sin(a),29,h+122,49,85,wh,a)
# blend the spur above the river into the tree line
v=objs['peak'][0]
xx=v[:,0];zz=v[:,2];dd=np.abs(zz-1850.-143.*np.sin(xx*.0033)-175.*np.cos(xx*.0021))
v[:,1]-=np.clip((-xx-1540)/480,0,1)*np.maximum(0.,dd-79)*.42
v[:,1]=np.minimum(v[:,1],(534+117*np.cos(xx*.0045)+57*np.sin(xx*.008)+21*np.sin(xx*.019))-48.-dd*.366)
for dx in [-33,0,33]:
 x=-3420+dx;z=2096+dx*.41
 cbox(x,210,z,36,197 if dx else 223,41,85,iv,.39)
 cbox(x,401 if dx else 428,z,38,7,44,85,wh,.39)
 put('d',x,408 if dx else 435,z,34,23,34,bl,586)
for k in ['peak','rampart','valley','mnt']:
 M=objs[k][0]; xyz=M[:,:3].copy()
 verts0,ind=np.unique(xyz,axis=0,return_inverse=True);ind=ind.ravel()
 ns=np.column_stack([np.bincount(ind,weights=M[:,3+i]) for i in range(3)])
 ns/=np.linalg.norm(ns,axis=1,keepdims=True)+1e-8
 M[:,3:6]=ns[ind]
print(len(road),'ridge stations')
print(sum(len(b) for a,b in objs.values()),sum(len(a)*len(b)//3 for a,b in objs.values()))
np.savez('build/scene/Garthra-v7-projection.npz',**{key+k:np.asarray(v[i],dtype='f') for k,v in objs.items() for i,key in enumerate(['v','i']) if len(v[1])})