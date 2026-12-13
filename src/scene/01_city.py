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
obj('b')
for j in range(4):
 a=j*pi/2;X=cos(a)*.5;Z=sin(a)*.5
 def face(u,y):return (X*u+Z,y,Z*u-X)
 quad(face(-1,0),face(-1,1),face(1,1),face(1,0))
quad((-.5,1,-.5),(-.5,1,.5),(.5,1,.5),(.5,1,-.5))
quad((-.5,0,.5),(-.5,0,-.5),(.5,0,-.5),(.5,0,.5))
obj('panel');quad((-.5,0,0),(-.5,1,0),(.5,1,0),(.5,0,0))

obj('roof')
for i in [-1,1]:
 quad((-.5*i,0,-.5*i),(-.27*i,1,0),(.27*i,1,0),(.5*i,0,-.5*i))
 tri((.5*i,0,-.5*i),(.27*i,1,0),(.5*i,0,.5*i))
def lathe(nm,N,profile):
 obj(nm)
 for j in range(N):
  for k,((r,h),(s,l)) in enumerate(zip(profile,profile[1:])):
   def pt(t,r,h):return (.5*r*cos(t*tau/N),h,.5*r*sin(t*tau/N))
   a,b,d,e=pt(j,r,h),pt(j,s,l),pt(j+1,s,l),pt(j+1,r,h)
   u=j/N;v=(j+1)/N
   if s>0:tri(a,b,d,(u,h),(u,l),(v,l))
   if r>0:tri(a,d,e,(u,h),(v,l),(v,h))
lathe('c',14,[(0,0),(1,0),(1,1),(0,1)])
lathe('o',10,[(0,0),(.72,.14),(1,.45),(.84,.78),(0,1)])
lathe('p',8,[(1,0),(0,1)])
lathe('t',8,[(0,0),(.81,.1),(1,.28),(.8,.58),(.48,.84),(0,1)])
lathe('d',40,[(cos(i*pi/20),sin(i*pi/20)) for i in range(11)])
for name in ['o','c','d','p','t']:
 for v in objs[name][0]:
  x,y,z=v[:3]
  if name=='d':n=np.array([4*x,y,4*z])
  elif name=='o' or name=='t':n=np.array([x,y-.5,z])
  elif abs(v[4])<.01:n=np.array([x,0.,z])
  else:continue
  v[3:6]=n/(np.linalg.norm(n)+1e-6)
for nm,r in [('arch',1),('band',1.115)]:
 obj(nm)
 for i in range(20):
  a=i*pi/20;b=(i+1)*pi/20
  def ap(t,z,q=1):return (-cos(t)*.5*q,sin(t)*q if q==1 or nm=='band' else 1,z)
  def up(t,z):return ap(t,z,r) if nm=='band' else (ap(t,z)[0],1,z)
  for z in [-.5,.5]:quad(ap(a,z),up(a,z),up(b,z),ap(b,z))
  quad(ap(a,-.5),ap(b,-.5),ap(b,.5),ap(a,.5))
  if nm=='band':quad(up(a,-.5),up(a,.5),up(b,.5),up(b,-.5))
def put(shape,x,y,z,w,h,d,col,mat=0,a=0,tilt=0):
 ca,sa=cos(a),sin(a);ct,st=cos(tilt),sin(tilt)
 objs[shape][1].append((w*ca*ct,w*st,w*sa*ct,-h*st*ca,h*ct,-h*st*sa,-d*sa,0,d*ca,x,y,z,*color(col),mat))
def box(x,y,z,w,h,d,col=iv,m=0,a=0):put('b',x,y,z,w,h,d,col,m,a)
def cy(x,y,z,w,h,col=iv,m=0):put('c',x,y,z,w,h,w,col,m)
def ball(x,y,z,w,h,d,col=go,m=2,a=0):put('o',x,y-h/2,z,w,h,d,col,m,a)
def shaft(x,y,z,w,h,r,tilt,a=0,col=go,mat=2):
 put('c',x,y,z,w,h,w,col,mat,a,tilt)
obj('leaves')
quad((-.5,0,0),(-.5,1,0),(.5,1,0),(.5,0,0))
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
obj('victor')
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
 strand([(-.094,.85,.057,.077),(.073,.727,.201,.052),(.008,.519,.2,.031),(.018,.489,.2,.022)],2,10)
 sph(.043,.484,.2,.064,.023,.037,2)
 strand([(-.105,1.124,.105,.055),(-.051,1.005,.148,.042),(.026,.978,.145,.036),(.154,1,.094,.023)],0,10)
 sph(.159,1,.094,.031,.03,.028)
 sph(-.108,1.119,.106,.079,.044,.061)
 for i in range(5):sph(-.104,1.175-i*.011,.116,.06+i*.004,.01,.034+i*.005,2 if i%2 else 1)
for m in range(11):
 k=(m-5)*.011
 tube([(-.445,.754,k,.023),(-.543,.707,k,.029),(-.589,.574+k,k,.027),(-.664,.488+1.3*k,k,.021),(-.762,.494+2*k,k,.001)],2)
loft([(-.087,.79,0,.111,.149),(-.085,.932,0,.073,.089),(-.086,1.068,0,.097,.117),(-.105,1.125,0,.092,.141),(-.096,1.168,0,.049,.074),(-.089,1.211,0,.039,.041)],2)
for i in range(5):orb(-.086,.902+i*.026,0,.086,.016,.105,1)
orb(-.071,1.241,0,.067,.092,.071)
orb(-.001,1.242,0,.013,.019,.012,1)
orb(-.082,1.3,0,.088,.072,.083,1)
orb(-.074,1.278,0,.094,.017,.09,2)
for i in range(6):tube([(-.06,1.347,0,.016),(-.102,1.415-i*.009,0,.016),(-.201,1.419-i*.015,0,.011),(-.276,1.356-i*.012,0,.001)],1)
for m in [0,1]:
 rows=[]
 for i in range(17):
  u=i/16;row=[]
  for j in range(25):
   a=j/12-1
   row.append((-.158-.45*u+.02*cos(a*16)*u,1.135-.277*u+.045*u*sin(2*pi*u+a)+.024*cos(a*15)*u-.038*a*a,a*(.144+.095*u)))
  rows.append(row)
 rings(rows,0,4)
 break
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
def tower(x,y,z,w,h,mode=0):
 if 400<z<970 and y>25:box(x,-40,z,w*1.132,y+40.06,w*1.132,iv,66)
 box(x,y,z,w,h,w,iv,0)
 for loc,scale,t in [(0,1.15,.15),(.17,1.08,.036),(h/w-.54,1.08,.066),(h/w-.465,1.03,.02),(h/w-.15,1.08,.073),(h/w-.077,1.146,.055),(h/w-.02,1.16,.035)]:
  box(x,y+loc*w,z,w*scale,t*w,w*scale,go if t in (.02,.055) else wh,2 if t in (.02,.055) else 0)
 for i in range(4):
  a=i*pi*.5
  def pl(u,v,r):return x+w*(u*cos(a)+r*sin(a)),y+h+v*w,z+w*(u*sin(a)-r*cos(a))
  for j in range(-2,3):put('panel',*pl(.18*j,-.438,.502),w*.178,w*.261,1,iv,32,a)
  box(*pl(.43,-h/w,.43),w*.168,h,w*.168,iv)
  if h>28:column(*pl(.441,-h/w,.458),w*.053,h-.49*w)
  for side in [-1,1]:
   put('panel',*pl(.313*side,-h/w+.22,.505),w*.112,max(.5,h-.8*w),1,iv,33,a)
  if h>w*1.36 and (abs(x)<60 or int(x+z+i)%5!=1):
   hh=h-.80*w
   put('panel',*pl(0,-.54-hh/w,.504),.44*w,hh,1,bl,10,a)
   if abs(x)==27 and i==0 and z==10:pass
   elif abs(x)==16 and z==-190 and i==0:
    for q in range(12):
     put('o',*pl(0,-1.31,.53),.036*w,.21*w,.026*w,glt,2,0,q*pi/6)
    ball(*pl(0,-1.31,.55),.11*w,.11*w,.065*w,go)
   elif abs(x)==69 and z==1063 and i==0:
    for s in [-1,1]:
     for k in range(6):
      put('o',x+s*(.84+k*.89),y+57-k*.44,z-20.65,1.8,12+.9*k,1.41,glt,2,0,-s*(.12+k*.071))
    ball(x,y+54,z-20.75,3.54,4.76,2.3,go)
   elif (int(abs(x)+z)+i)%3!=0:
    for b in [-1,0,1]:
     put('o',*pl(.073*b,-1.01,.516),.074*w,.30*w,.046*w,glt,2,a,-b*.45)
    box(*pl(0,-1.03,.52),.224*w,.024*w,.027*w,go,2,a)

 box(x,y+h,z,.87*w,.105*w,.87*w,iv)
 if mode==0:dome(x,y+h+.10*w,z,w*.473)
 if mode==1:horse(x,y+h+.10*w,z,w*.715,-pi*.5+.77*(1 if x<0 else -1))
 if mode==2:put('p',x,y+h+.095*w,z,w*.75,w*1.7,w*.75,bl,8)
def arch(x,y,z,w,h,depth,a=0):
 put('arch',x,y,z,w,h,depth,iv,0,a)
 put('band',x,y,z,w,h,depth+.56,wa,0,a)
 put('band',x,y,z,w*.982,h*.982,depth+.67,wa,0,a)
 put('band',x,y,z,w*.99,h*.99,depth+.72,iv,0,a)
def hall(x,y,z,w,h,d,n=1):
 if 30<y<=166:box(x,-48,z,w+3.14,y+48.08,d+3.14,wa,66)
 for k in range(n):box(x,y+h*k/n,z,w,h/n,d,wh,4)
 for i in range(n+1):
  box(x,y+i*h/n,z,w+1.6,1.4,d+1.6,wh)
  box(x,y+i*h/n+1.4,z,w+2,.46,d+2,go,2)
  if i==n:box(x,y+h+1.86,z,w+1,.5,d+1,iv)
 for i in [-1,1]:
  for j in [-1,1]:box(x+i*w*.49,y,z+j*d*.49,3,h,3,iv)

def bend(x):
 return .00025*x*x+34*sin(x*.008)**3
def slope(x):
 return atan2(bend(x+1)-bend(x-1),2)
def land(x,z):
 if 36<x<705 and 156<z+bend(x)<445:return 14
 return 14+max(0,min(1,(z-12)/200))*max(0,min(1,(abs(x)-26)/130))*(6+4*sin(x*.021)+2*cos(z*.05)+6*cos(x*.008+z*.023))
def ground(name,q,r,height,col,m):
 xx,zz=np.meshgrid(q,r);yy=height(xx,zz)
 obj(name)
 A=np.stack([xx,yy,zz+bendnp(xx)],axis=2)
 V=np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,:-1],A[1:,1:],A[:-1,1:]],axis=2).reshape(-1,3,3)
 norm=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);norm/=np.linalg.norm(norm,axis=1,keepdims=True)
 objs[name]=(np.concatenate([V.reshape(-1,3),np.repeat(norm,3,axis=0),np.zeros((V.size//3,2))],axis=1),[])
 put(name,0,0,0,1,1,1,col,m)
bendnp=lambda x:.00025*x*x+34*np.sin(x*.008)**3
ground('earth',np.arange(-1580,1581,10),np.arange(0,1761,6),np.vectorize(land),0x969256,11)
ground('farm',np.arange(-1660,1661,16),np.arange(-1200,-189,10),lambda x,z:9+x*0,0x98924E,11)
box(0,-2,180,4600,2,2380,te,12)
for x in range(-1500,1501,10):
 h=bend(x);a=slope(x);dx=10/cos(a)+.5
 box(x,-3,h+4,dx,17,23,iv,0,a)
 box(x,-3,h-201,dx,11.87,24,iv,0,a)
 if abs(x)<17:continue
 w=rand(7,14);z=h-rand(14,25)
 box(x,-2.1,z,dx,rand(4,6),2*(h-z)-8,wa,0,a)
 for j in range(9):
  ball(x+rand(-6,6),rand(-1,1.5),z-(h-z)+rand(0,10),rand(4,10),rand(4,9),rand(6,12),pick([0x958D78,0xB1A586,0x777468]),34,a)
 if abs(x)>40:
  if rand(0,1)<.53:
   v=rand(6,15)
   v=4.3+.245*v if abs(x)<410 else v
   box(x,2,z+4,10,v+.4,11,wh,35,a)
   put('roof',x,2.4+v,z+4,11,3,12,0xB86643,5,a)
   if rand(0,1)>.63:
    box(x,1.3,z-12,6,.71,19,wa,1,a)
    for i in [-1,1]:cy(x+2*i,0,z-20,.51,3,0x60422B)
  else:grove(x,3,z,rand(8,18)*(.58 if abs(x)<375 else 1))
  tree(x+5,3,z+7,rand(12,26)*(.4 if abs(x)<365 else 1))
  tree(x+rand(-4,4),2.5,2*z-h+rand(5,9),rand(3,7),3)
  if abs(x)%30==0:grove(x-2,3,2*z-h+10,rand(6,14))
  for q in [-1,1]:
   cy(x+q*4.6,0,2*z-h+4,.43,5,0x574637)
  grove(x,8,h-204,rand(8,24))
  if rand(0,1)<.6:tree(x,8,h-201,rand(18,32))
for side in [-1,1]:
 for j in range(1,20):
  x=j*side*58
  a=slope(x);z=bend(x)+14;w=58/cos(a)+2;h=rand(37,39)
  def along(t,k):return x+cos(a)*t-sin(a)*k,z+sin(a)*t+cos(a)*k
  box(x,12,z,w,h,14,wh,0,a)
  box(x,12+h,z,w,1.42,15.6,iv,0,a);box(x,11.3+h,z,w,.62,16,glt,2,a)
  if j>=2:
   xx,zz=along(0,-7.38)
   span=min(w*.689,38.4)
   put('panel',xx,15.2,zz,span,33.2,1,wh,13+((side*j)%4) if j%6 else 33,a)
   for factor,dz,ma in [(1.036,.81,0),(1.008,1.24,2),(.973,1.42,0)]:
    put('band',xx,31.8,zz,span*factor,16.6*factor,dz,iv if ma==0 else go,ma,a)
   for v in [14.32,15.03]:
    box(xx,v,zz,span+3,.65,2.3,go if v>15 else iv,2 if v>15 else 0,a)
   for b in range(17):
    t=(b+.5)*pi/17
    u,vv=along(span*.535*cos(t),-8.15)
    ball(u,31.8+17.96*sin(t),vv,.91,1.21,.91,glt)
  else:
   xx,zz=along(15.8*side,-7.42)
   put('panel',xx,15,zz,15,31,1,iv,32,a)
  for s in [-1,1]:
   xx,zz=along(w*.363*s,-7.94)
   column(xx,13,zz,.88,19)
   tree(xx,13,zz-3,rand(15,26)*.46)
  if j%2 or j==2:
   u=x+29*side
   tower(u,13,bend(u)+13,rand(13,17),rand(45,52),1 if j%3 else 0)
for off in [-497,-876,762]:
 a=slope(off)
 for k in range(6):
  z=bend(off)-192+k*33
  box(off,-3,z,11,14,4,iv)
  arch(off,2,z+16.5,29,9,10,pi/2)
 box(off,11,bend(off)-93,12,2.95,206)
for s in [-1,1]:
 tower(s*27,13,10,24,58,1)
 tower(s*57,13,9,12,43,0)
 box(s*45,13,10,14,35,16,iv);put('panel',s*45,14,1.83,14,27,1,wh,32)
 for i in [-1,1]:column(s*45+i*6.7,14,1,1,25)
 put('panel',s*45,41,1.9,14,7,1,wh,33)
 for v in [-1,1]:column(s*(14.8+v*1.7),14,-2.8,1.41,22)
 tower(s*16,9,-190,13,30,1)
 for z in range(-180,0,15):
  box(12*s,14.2,z,1.36,2.12,1.36)
  cy(12*s,16.32,z,.84,.47,go,2);ball(12*s,17.4,z,1.03,1.22,1.03,glt)
 for z in range(-186,-3,2):cy(12*s,14.34,z,.32,1.21)
 box(12*s,15.5,-94,.62,.42,185)
 box(12*s,14.08,-94,.9,.45,185)
for s in [-1,1]:
 for z in range(-179,-9,4):
  cy(12*s,14.66,z,.53,.36,iv)
  cy(12*s,15.1,z,.43,.31,wa)
 for z in range(-186,-12,34):
  put('panel',12.73*s,9.5,z-1,2.82,3,1,wh,33,s*pi/2)
for i in range(5):
 z=-187+i*34
 box(0,-2,z,25,14,5)
 box(0,-1,z,26.5,4,6)
 arch(0,3,z+17,29,9,24,pi/2)
box(0,11.92,-101,25,2.12,174)
box(0,2,-191,25,12.03,8);box(0,2,-10,25,12.03,17)
box(0,14.08,-89,21,.1,220,wh,19)
arch(0,36,10,30,15,23.75)
box(0,50.99,10,32,9,23.7);box(0,59.9,10,33,1.5,25,glt,2)
for s in [-1,1]:
 put('panel',s*10,52.2,-1.97,10,6,1,wh,33)
box(0,50.47,-2.04,10,11,.6,bl,10)
put('panel',0,50.72,-2.4,9.8,10.7,1,wh,27)
for s in [-1,1]:box(s*10.5,58.55,-1.89,11,.78,.3,go,2)
def house(x,y,z,w,d,h,a):
 if y>25:box(x,-45,z,w+.41,y+43.25,d+.41,wa,66,a)
 co=pick([0xFFE6C4,0xEDD4BC,0xFFE7C7,wh,0xEDC19D])
 box(x,y-2,z,w,h+2,d,co,pick([3,35,35]),a)
 box(x,y+h-.54,z,w+.54,.6,d+.56,iv,0,a)
 put('roof',x,y+h,z,w+1.4,w*rand(.18,.29),d+1.4,pick([0xA35136,0xB15131,0xC37947,0xA75436,0x924D32,0x5D5D60]),5,a)
 if rand(0,1)<.6:box(x+2,y+h,z+1,1.2,w*.32,1.2,wa)
 if rand(0,1)<.46:
  box(x+.45*w,y-1,z+.33*d,w*.55,h*.71,d*.6,co,3,a)
  put('roof',x+.45*w,y-1+h*.71,z+.33*d,w*.6,w*.14,d*.66,0xA55232,5,a)
def inside(x,z):
 return ((x-220)/157)**2+((z-307)/119)**2<1.0
def high(x,z):return 14 if inside(x,z) else land(x,z-bend(x))
for s in [-1,1]:
 for j in range(77):
  x=s*rand(30,1300);z=rand(68,470)
  if inside(x,z):continue
  for t in range(23):
   u,v=x+rand(-62,62),z+rand(-59,59)
   if abs(u)>25 and 38<v-bend(u)<505 and not inside(u,v):tree(u,high(u,v)-1,v,rand(11,31),pick([0,0,1,1,2,3]))
for j in range(76):
 z=rand(49,67)+j*19
 x=-1370+rand(0,18)
 while x<1370:
  w=rand(10,22);x+=w+rand(1,9)
  zz=z+rand(-4,4)+9*sin(.02*x+z*.01)+15*sin(z*.06+x*.009)+bend(x)
  if abs(x)<36 or zz-bend(x)<36 or (zz>508 and abs(x)<625) or inside(x,zz) or rand(0,1)<.16:continue
  y=high(x,zz)
  a=.4*sin(x*.013+z*.02)+.29*sin(zz*.06)+rand(-.15,.15)
  if rand(0,1)<.035 and abs(x)>120:
   tower(x,y-2,zz,rand(9,15),rand(24,43),pick([2,0,0,3]))
  else:house(x,y,zz,w,rand(9,16),rand(8,22),a)
  if abs(x)<920:
   tree(x+w*.57,y-1,zz+5,rand(8,24),pick([0,0,1,3]))
for i in range(2200):
 x=rand(-1380,1390);z=rand(-943,-231)+bend(x)
 if abs(x)<61 :continue
 if i%5==0:house(x,9,z,rand(12,19),11,rand(8,14),rand(-1,1))
 else:tree(x,9,z,rand(12,30),pick([1,0,0,2]))
def aqu(x,z,ex,ez,base,top,h,endh):
 a=atan2(ez-z,ex-x);dist=math.hypot(ex-x,ez-z)
 n=round(dist/48);w=dist/n
 for i in range(n):
  t=i/n;u=x+(ex-x)*t;v=z+(ez-z)*t
  Y=base+(top-base)*t;H=h+(endh-h)*t
  m=u+w*.5*cos(a);p=v+w*.5*sin(a)
  box(u,Y,v,9,H-Y+4,10,wh,0,a)
  arch(m,H-22,p,w-8,22,8,a)
  box(u,H-26,v,11,4,12,iv,0,a)
  box(u,H-22,v,11.3,.66,12.3,go,2,a)
  box(m,H,p,w+.2,5,10,iv,0,a)
  box(m,H+4,p,w+.26,1,11,wa,0,a)
  if i%5==0:tower(u,H+4,v,11,12,1)
skip7=snap7={k:len(v[1]) for k,v in objs.items()}
aqu(-990,350,-255,209,7,10,50,85)
aqu(-255,209,-456,766,8,12,85,134)
for k,v in objs.items():del v[1][skip7[k]:]
aqu(687,434,891,179,5,8,54,39)
aqu(92,517,402,473,11,14,75,61)
def basin(x,y,z,s):
 cy(x,y,z,s*2,1);cy(x,y+1,z,s*1.87,.25,0x30A4BD,20)
 for i in range(3):
  w=s*(1-i*.284)
  cy(x,y+i*s*.52+1,z,w*.33,s*.55)
  cy(x,y+(i+1)*s*.52,z,w,.77,glt,2)
  cy(x,y+(i+1)*s*.52-2.35,z,w*.91,2.3,0xBFEFFF,17)
 ball(x,y+s*1.85,z,s*.4,s*.48,s*.4,glt)
basin(0,14.2,371,14)
# Arena
def snap6():return {k:len(v[1]) for k,v in objs.items()}
def clear6(t):
 for k,v in objs.items():del v[1][t.get(k,0):]
save6=snap6()
X=220;Z=307;N=88
def arena(u,r):return X+(136+r)*cos(u),Z+(96+r)*sin(u)
for i in range(N):
 a=i*tau/N;b=(i+1)*tau/N
 def ring(r,y,h,d,col,m=0):
  x,z=arena(a,r);xx,zz=arena(b,r)
  box((x+xx)/2,y,(z+zz)/2,math.hypot(xx-x,zz-z)+.42,h,d,col,m,atan2(zz-z,xx-x))
 ring(-1,14.03,32,5,iv)
 ring(-1,44,2,7,go,2)
 ring(-1,46,2,7,iv)
 for j in range(12):
  ring(-36+j*2.84,14,5+j*1.9,3.14,iv if i%8==0 else pick([0xAFA698,0xBEB1A3,0xB7A58E]),21 if i%8!=0 else 0)
 ring(-37,14,6,2,wa)
 x,z=arena(a,-1);xx,zz=arena(b,-1)
 column(x,48,z,.91,8)
 ang=atan2(zz-z,xx-x)
 arch((x+xx)/2,56,(z+zz)/2,math.hypot(xx-x,zz-z)-1.4,3.4,1.6,ang)
 ring(-1,59.34,1.3,3.5,iv);ring(-1,60.6,.55,4,glt,2)
 put('panel',(x+xx)*.5+3*cos(a),15,(z+zz)*.5+3*sin(a),math.hypot(xx-x,zz-z),28,1,wh,32,ang+pi)
 if i%6==0:
  tower(x,45,z,7,18,1)
 if i%8<5:ring(-7,58,1.2,12,bl,8)
put('c',X,14.17,Z,224,.39,134,wa,36)
for x in range(148,293,24):
 cy(x,14,Z,8,2);cy(x,16,Z,5,1,glt,2)
 if x%48==-292%48:
  put('p',x,17,Z,5,25,5,iv);ball(x,42,Z,2,2,2,glt)
 else:horse(x,17,Z,6,0)
clear6(save6)
# Hillside
def edge(j,x):
 return [487,636,744,895][j]+(x-[23,58,-24,0][j])**2*[.00052,.00078,.00091,.00102][j]+[13,-13,16,0][j]*sin(x*.019)+8*cos(x*.031+j)
for j,(y,w) in enumerate([(62,612),(112,503),(165,387),(218,297)]):
 start=[14,62,112,165][j]
 for x in range(-w,w,10):
  z=edge(j,x)
  a=atan2(edge(j,x+5)-edge(j,x-5),10)
  box(x,-40,z+352,10.032,y+39.89,684.6,wa)
  box(x,-36,z,10.45/cos(a),y+36,21,iv,0,a)
  for h2,b in [(-4,22),(-1.6,24)]:box(x,y+h2,z,10.6/cos(a),2.1,b,iv,0,a)
  if abs(x)<22:continue
  if x%30<10:
   put('panel',x+sin(a)*11.15,y-43,z-cos(a)*11.15,27,38,1,wh,pick([32,32,4,33]),a)
   column(x+sin(a)*12+13*cos(a),y-45,z-cos(a)*12+13*sin(a),1.64,41)
  if rand(0,1)<.81:tree(x,y,z+rand(0,18),rand(13,33),pick([0,0,0,1,3]))
  if j<3 and abs(x)>37:
   tree(x,start,z-rand(12,22),rand(12,35),pick([0,0,1,2,3]))
   if rand(0,1)<.63:grove(x,start,z-20,rand(12,23))
  if rand(0,1)<.65:grove(x,y,z+20,rand(9,19))
 for side in [-1,1]:
  x=rand(55,90)*side
  while abs(x)<w-41:
   z=edge(j,x);a=rand(-.35,.35)
   if j<3 or abs(x)>198:
    b=rand(30,62)
    if rand(0,1)<.36:
     ht=rand(22,42);hall(x,y,z+56,b,ht,rand(30,50),pick([1,2]))
     if rand(0,1)<.36:dome(x,y+ht+2,z+56,14)
    else:
     for k in range(2):house(x+(k-.5)*24,y,z+rand(36,60),rand(17,26),rand(14,24),rand(10,23),a)
    if rand(0,1)<.43:tower(x+side*21,y,z+10,rand(13,22),rand(19,46),pick([0,1,3]))
   x+=rand(67,108)*side
  if j<3:
   for k in range(135):
    x=side*rand(39,w-16);z=rand(edge(j,x)+12,edge(j+1,x)-13)
    tree(x,y-1,z,rand(12,34),pick([0,0,1,2,3]))
   tower(23*side,start,edge(j,0)-12,16,y-start+14,1 if j==0 else 0)
   for u in range(80):
    z=edge(j,0)-125+u*1.58
    if side==1:box(0,start-.73,z,34,1.63+u*(y-start)/80,1.81,iv)
    box(16.4*side,start-.84,z,1.32,2.94+u*(y-start)/80,1.91,wa)
  for xx in ([103,285] if side==1 else [165]):
   x=xx*side;z=edge(j,x)
   box(x,start,z-21,13.7,y-start+1.4,2,0xDAFAFF,17)
   box(x,y,z+4,14,1.4,52,0x63B4C5,20)
   box(x,start,z-24,24,.96,23,0x63B4C5,20)
   for b in [-1,1]:box(x+b*8,start,z-13,2,y-start+2,20,iv)
 if j<3:
  for s in [-1,1]:
   cy(s*13,y+23.2,edge(j,0)-9,6.15,1.1,iv)
   cy(s*13,y+24.29,edge(j,0)-9,6.61,.52,go,2)
   horse(s*13,y+24.81,edge(j,0)-9,5.76,-pi*.5+s*.67)
  put('panel',0,start,edge(j,0)-11,32,y-start,1,wh,32)
  box(0,y,edge(j,0)-5,36,2.13,17,iv)
  arch(0,y+10,edge(j,0)-9,28,11,8)
  for s in [-1,1]:column(s*14,y,edge(j,0)-9,1.63,10)
  box(0,y+21,edge(j,0)-9,32,2.21,9,wh)
box(0,218.17,993,204,.21,195,wh,19)
for s in [-1,1]:
 for k in range(9):
  z=913+k*15
  column(s*76,218,z,2.5,46)
  if k!=8:arch(s*76,264,z+7.5,11,6,5,pi/2)
 box(s*76,270,973,9,3,133,glt,2)
 tower(s*69,218,1063,39,109)
 tower(s*114,218,1069,34,75,1)
 hall(s*120,218,1130,130,110,109,3)
 dome(s*119,330,1130,44)
 for k in range(3):
  x=s*(24+16*k)
  column(x-8*s,218,1050,2,45)
  arch(x,263,1050,13,9,5)
  put('panel',x,218,1055,16,54,1,wh,28)
column(-16,218,1050,2.5,45);column(16,218,1050,2.5,45)
arch(0,263,1050,29,12,6)
hall(0,274,1105,129,104,113,3)
hall(0,378,1105,83,48,86,2)
dome(0,428,1105,42)
for s in [-1,1]:
 for k in range(4):
  tower(53*s,379,1062+28*k,15,36,2)
hall(0,218,1187,157,92,48,2)
for i in range(-4,5):
 if abs(i)>1:column(i*12,218,1139,2.5,56)
for i in [-1,1]:basin(i*49,218,983,11)
# Palace frieze and sanctum
box(0,293,1047,35,65,4,go,2)
box(0,294,1044.7,33,63,1,bl,8)
put('panel',0,299,1043.9,33,51,1,wh,26)
for s in [-1,1]:
 for x in [22,36,50]:
  column(x*s,276,1040,2.7,99)
  cy(x*s,375,1040,7.3,4,glt,2);horse(x*s,379,1040,6,-pi*.47)
 for z in [1072,1096,1120,1144]:
  column(s*67,276,z,2,99)
 box(s*36,373,1043,56,4,11,iv)
 box(s*36,377,1043,56,1.4,11,glt,2)
 for i in range(5):tree(s*(21+i*10),379,1054,rand(10,19))
 for j in range(8):
  x=s*(19+14*j)
  for k in range(4):
   z=913+37*k
   if j>=4:tree(x,218,z,rand(12,29))
 for z in range(912,1047,18):
  tree(s*64,218,z,19);grove(s*67,218,z+8,8)
 put('panel',s*27,34.5,-2.36,11.2,12.6,1,wh,24 if s<0 else 25)
for i in range(-5,6):column(i*8,381,1060,1.52,43)
box(0,422,1060,86,5,7,iv);box(0,427,1060,87,1,7,go,2)
# high holy sign on dome
for s in [-1,1]:
 shaft(s*14.5,474,1105,2.2,30,0,s*.495,0,glt)
box(0,474,1105,31,2,2,glt,2)
box(0,494,1105,34,2,2,glt,2)
ball(0,506.7,1105,11,11,11,glt)
for s in [-1,1]:shaft(0,474,1105+s*14.5,2.2,30,0,s*.495,pi*.5,glt)
box(0,474,1105,2,2,31,glt,2)
box(0,494,1105,2,2,34,glt,2)
save6=snap6()
# arena ornament
for i in range(N):
 a=i*tau/N
 x,z=arena(a,2)
 column(x,14,z,1.14,29)
 if i%2==0:
  x,z=arena(a,-35)
  put('panel',x,16,z,6,2.6,1,bl if i%4 else 0xA12B26,10,atan2(96*cos(a),-136*sin(a)))
for x in [295,261,220,178,142]:
 for z in [277,337]:
  box(x,14.23,z,5,.33,5,iv);cy(x,14.4,z,1.7,8,wa);cy(x,22.34,z,2.2,.56,go,2)
  put('p',x,22.86,z,1.8,5,1.8,bl,8)
clear6(save6)
# river sails
obj('sail')
tri((0,0,0),(.1,1,.04),(.19,.08,.94))
for x,z in [(-430,-76),(-202,-145),(-79,-151),(-113,-48),(231,-92),(430,-92),(570,-58)]:
 ball(x,0,z,5,2.72,15,0x774B2F,1)
 cy(x,.6,z,.32,15,0x5F3920)
 put('sail',x,2,z,10,13,7,wh,1);put('sail',x,2,z,-7,11,-6,wa,1)
# flock above city
obj('gull')
for k in [-1,1]:
 tri((0,0,-.22),(k*.55,.16,.03),(0,0,.48));tri((k*.55,.16,.03),(k*.96,-.08,-.31),(0,0,-.22))
for t,x,y,z in [(9,-586,154,-242),(23,-276,47,-52),(43,42,28,-38),(58,-17,42,-85),(73,37,65,148),(86,-158,88,281),(111,-151,178,640),(134,-32,268,990),(152,44,426,1044),(167,251,483,951)]:
 for i in range(16):
  s=rand(.65,1.55)
  put('gull',-x+rand(-18,18),y+rand(-8,8),z+rand(-20,20),s,s,s,wh,100+t)

for i in range(-8,9):
 for j in range(4):
  x=i*31;z=1215+j*39
  if abs(x)>155:continue
  grove(x,218,z,rand(13,27));grove(x+15,218,z+15,rand(10,21))
  if abs(i)%3==0 and j==2:tower(x,218,z,21,49,0)
for s in [-1,1]:
 for x in (18,37,56):
  column(x*s,276,1166,2.4,100)
  cy(x*s,375,1166,6,4,go,2)
 box(0,375,1166,125,4,8,iv);box(0,379,1166,125,1.5,9,glt,2)
 for x in (55,86,115,144,170):
  tree(x*s,218,1207,rand(19,32))
 box(177*s,291,1046,7,3,134,iv);box(177*s,294,1046,7.7,1,134,glt,2)
 for z in range(983,1120,18):
  column(177*s,218,z,2.5,73)
 tower(s*74,218,1210,26,98,2)
 tower(s*31,218,1210,21,82,1)
 for i in range(9):
  column(s*(6+i*7),218,1214,1.45,63)
  tree(s*(6+i*7),218,1221,rand(9,24))
 for i in range(300):
  x=s*rand(1150,1500);z=rand(-600,1050)
  if -198<z<0:continue
  tree(x,9 if z<0 else 14,z,rand(15,40))
box(0,279,1214,150,6,8,iv)
box(0,285,1214,150,1,8,go,2)
box(0,286,1164,27,81,7,bl,8)
put('panel',0,312,1167.71,27,36,1,wh,26,pi)
# sweeping steps to the bridge
for j in range(66):
 box(0,8.6,-199-j*1.54,26,5.51-.076*j,1.66,wh,19)
 for s in [-1,1]:
  box(12.8*s,8.9,-199-j*1.54,1,6.35-.077*j,1.7,iv)
for s in [-1,1]:
 for j in range(18):
  tree(s*rand(19,28),9,-205-j*6,rand(11,21),0)
  grove(s*rand(30,46),9,-211-j*5,rand(7,14))
 for i in range(315):
  x=rand(36,602)*s;z=rand(-392,-233)+bend(x)
  tree(x,9,z,rand(9,28),pick([0,0,1,3]))
# tiered rotundas
def rotunda(x,y,z,r,h):
 cy(x,y,z,r*1.64,h,iv)
 for i in range(16):
  a=i*tau/16;d=a+pi/16
  column(x+r*cos(a),y,z+r*sin(a),r*.055,h*.73)
  put('panel',x+r*.85*cos(d),y,z+r*.85*sin(d),r*.377,h*.92,1,wh,32,d+pi*.5)
  arch(x+r*.98*cos(d),y+h*.73,z+r*.98*sin(d),r*.298,h*.185,r*.135,d+pi*.5)
 cy(x,y+h*.91,z,2.13*r,h*.099,iv)
 cy(x,y+h,z,2.17*r,.59,go,2)
 dome(x,y+h+.53,z,.89*r)
for x,z,r,y in [(-153,163,19,high(-153,163)),(-265,303,12,high(-265,303)),(158,119,12,high(158,119)),(-124,412,17,high(-124,412)),(374,612,23,62),(-178,595,17,62),(-237,725,19,112),(192,814,19,165),(-215,965,31,218),(228,1092,27,218)]:
 rotunda(x,y-2,z,r,r*1.51)
for s in [-1,1]:
 for k in range(4):
  x=(87+29*k)*s
  hall(x,218,1186,24,65-7*k,98,2)
  for i in range(4):tree(x+rand(-12,12),285-7*k,1163+i*22,rand(9,17))
 for k in range(28):
  x=s*rand(117,277);z=rand(1246,1465)
  if k%5:house(x,218,z,21,18,rand(13,26),rand(-.6,.6))
  else:tower(x,218,z,18,43,2)
 for i in range(254):
  x=s*rand(14,281);z=rand(1238,1486)
  tree(x,218,z,rand(11,36),pick([0,0,1,2,3]))
 for k in range(19):
  z=1010+11*k
  column(145*s,218,z,1.22,30)
 box(145*s,248,1109,7,3,210,iv)
 for k in range(7):
  x=s*(23+k*7)
  tree(x,14.1,rand(282,336),rand(8,15))
for i in range(13):
 x=-330+i*42
 for k in range(2):
  z=rand(518,542)+max(0,edge(0,x)-490)
  if abs(x)<44:continue
  house(x+rand(-8,8),62,z,rand(14,23),16,rand(9,22),rand(-.32,.32))
save6=snap6()
# tier seating
for i in range(460):
 a=(i+.53)*tau/460
 if (a*N/tau)%8<1.3 or (a*N/tau)%8>7.95:continue
 for k in range(12):
  x,z=arena(a,-36+k*2.84)
  y=19+k*1.9
  co=pick([0x72412C,0xB59E81,0x203E72,0x273451,0x503838,0xAC704E,0xCABEB0,0xA44A2D])
  put('t',x,y,z,.91,rand(1.02,1.46),.83,co,1)
  ball(x,y+1.24,z,.49,.54,.45,0xB78664,1)
clear6(save6)
# mountain mesh
rng=np.random.default_rng(31)
n=510
q=np.linspace(-5500,5500,n,dtype='f')
xx,zz=np.meshgrid(q,q)
dist=np.maximum(abs(xx)*.89,abs(zz-340))
noise=sum(cv2.resize(rng.standard_normal((k,k)).astype('f'),(n,n),interpolation=cv2.INTER_CUBIC)*amp for k,amp in [(13,145),(29,95),(70,52),(140,28),(320,14)])
# Valley; keep the headwater skyline open
ramp=np.clip((dist-1340)/1350,0,1)
meander=390+322*np.sin(xx*.0028+1.2)+.021*(xx+1890)
water=1-np.exp(-((zz-meander)/620)**2)
ridges=99+65*np.sin(.0042*xx+.0015*zz)+37*np.sin(.0028*zz-.006*xx)+22*np.cos(.009*zz+xx*.013)+.204*noise
height=-18+ramp**1.32*(np.maximum(24,ridges)*(.26+.74*water)+40)
height=np.where((dist<1650)&(np.abs(zz+90)<130),-31,height)
obj('mnt')
A=np.stack([xx,height,zz],axis=2)
V=np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,:-1],A[1:,1:],A[:-1,1:]],axis=2).reshape(-1,3,3)
norm=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);norm/=np.linalg.norm(norm,axis=1,keepdims=True)
objs['mnt']=(np.concatenate([V.reshape(-1,3),np.repeat(norm,3,axis=0),np.zeros((V.size//3,2))],axis=1),[])
put('mnt',0,0,0,1,1,1,wh,68)
print('scene',sum(len(v[1]) for v in objs.values()),sum(len(v[0])*len(v[1]) for v in objs.values())//3,flush=True)

# Main street
random.seed(9823)
for k in range(237):
 z=21.8+2*k
 box(0,13.17,z,36,1.052,2.002,wh,46)
lathe('vase',16,[(.56,0),(.44,.13),(.95,.52),(.91,.69),(.52,.88),(.58,1)])
for s in [-1,1]:
 for k in range(28):
  z=34+k*9.5
  x=s*rand(12,14) if k<14 else s*rand(14.5,17.5)
  d=9.15;h=rand(11.7,19.7)
  a=-pi*.5*s
  box(x+s*7,12,z,14,h+2,d,wh,0)
  put('roof',x+s*7,14+h,z,15.16,3.7,d+.68,pick([0xA34E2A,0xBA5733,0x904628]),5)
  put('panel',x-.1*s,13.84,z,d,5.36,1,wh,43,a)
  bird=(k+s)%3==0
  if bird:
   put('panel',x-.36*s,20.02,z,d-.48,min(9.15,h-6.48),1,wh,42,a)
   for u in [-4.42,4.42]:box(x-.37*s,19.3,z+u,.36,h-5.4,.21,go,2)
  else:put('panel',x-.11*s,19.2,z,d,h-5.22,1,wh,44,a)
  box(x,19.13,z,.94,.29,d,iv)
  box(x,14+h-.38,z,.89,.38,d,wa)
  column(x-.26*s,13.5,z-d*.49,.29,5.91)
  if k%4!=1:
   for v in range(19):
    zz=z-4+v*.446
    ball(x-s*4.64,17.01,zz,.061,.142,.142,go)
    if v%3==1:put('p',x-s*4.64,16.729,zz,.093,.28,.093,go,2)
   for t in [-1,1]:
    z1=z+t*3.62
    cy(x-s*4.01,16.42,z1,.032,1.13,go,2)
    cy(x-s*4.01,16.07,z1,.21,.42,0xFFAF49,65)
    cy(x-s*4.01,16.01,z1,.298,.09,go,2)
    put('p',x-s*4.01,16.46,z1,.377,.206,.377,go,2)
   put('b',x-s*2.15,17.52,z,d-.42,.16,4.9,wh,45 if (k+s)%3 else 49,0 if False else pi/2,0)
   put('panel',x-s*4.6,17.01,z,d-.42,.63,1,wh,45 if (k+s)%3 else 49,a)
   for u in [-3.84,3.84]:
    cy(x-s*4.35,13.9,z+u,.118,3.86,0x694523);cy(x-s*4.35,17.52,z+u,.21,.34,go,2)
   if k<15:
    box(x-s*2.3,14.01,z,1.85,1,5.84,0x784123,1)
    for t in range(3):
     put('panel',x-s*3.25,14.08,z+(t-1)*1.94,1.91,.85,1,iv,49 if k%2 else 45,a)
    for t in range(6):
     cy(x-s*3.09,15.06,z-2.6+t*.99,.82,.21,wa,1)
     cy(x-s*3.09,15.22,z-2.6+t*.99,.86,.09,go,2)
     for v in range(6):
      ball(x-s*(3.09+.25*sin(v*1.047)),15.36,z-2.6+t*.99+.25*cos(v*1.047),.24,.24,.23,[0xD34A26,0xF5951C,0xBED246][(t+k)%3],1)
    box(x-s*2.3,15.01,z,1.93,.13,5.97,go,2)
    for j in range(37):
     ball(x-s*rand(1.55,3.05),rand(15.16,15.46),z+rand(-2.82,2.82),.35,.34,.35,pick([0xA63112,0xE9910A,0xFFAA19,0xABC134]),1)
  if k%3==1 and not bird:
   box(x-.39*s,20,z,2.01,.48,6,iv)
   for j in range(12):cy(x-1.26*s,20.4,z-2.77+.50*j,.124,.84)
   box(x-1.25*s,21.22,z,.24,.21,6,iv)
  for u in [-3.3,2.4]:
   tree(x-.81*s,18+rand(0,4),z+(u if not bird else 4.5*np.sign(u)),rand(2,4.32)*(.48 if bird else 1),3)
   tree(x-s*4.91,14.1,z+u,rand(1.1,2.24),3)
  state=random.getstate()
  if k<17:
   if k%3!=1:
    w=x-s*4.8
    put('vase',w,13.95,z-3.58,.84,1.21,.84,pick([0x113563,0x1F6076,0x9C5133]),1)
    for r,t in [(.54,.08),(.799,.488),(.799,.64),(.52,.97)]:
     cy(w,13.95+t*1.21,z-3.58,r,.046,go,2)
    tree(w,15.1,z-3.58,1.86,3)
   for m in range(5):
    zz=z+rand(-4,4);yy=rand(19.08,19.94) if bird else rand(19.9,21.45);shade=pick([0xCB1261,0xF36890,0xFFF4BB,0x9446A3])
    for j in range(random.randint(6,15)):
     ball(x-s*rand(1.34,1.63),yy-j*.123,zz+rand(-.25,.25),.33,.33,.41,pick([0x375324,0x829C39,shade,shade]),1)
  random.setstate(state)
  for j in range(12):rand(19.74,21.5);rand(-4,4);pick([1,2,3,4])
 for z in range(301,481,12):tree(s*rand(22,32),14,z,rand(10,21),pick([0,1,2]))
 for z in range(38,290,12):
  cy(s*8.6,14,z,.28,2.95,0x664620)
  cy(s*8.6,16.95,z,.49,.63,glt,2)
  put('p',s*8.6,17.58,z,.71,.34,.71,bl,2)
for z in [69,141,236]:
 for j in range(-2,3):
  x=21*j
  arch(x,23,z,19.45,6.85,3.18)
  column(x-10.5,13.7,z,.89,9.5)
  box(x,29.8,z,21,1.6,3.8,wh,47)
  box(x,31.4,z,21,.44,4,iv)
  box(x,31.83,z,21,.32,3.67,te,20)
  if abs(j)<2:tree(x-10,28,z-2,3.78,3)
for style,name in enumerate(['tunic','robe','court','cloak']):
 obj(name)
 gown=style in [1,2]
 def body(rows,m=0,b=0,N=14,freq=0):
  loft([(0,y,z,w,d,r) for y,w,d,z,r in rows],m,b,N,freq)
 body([(1.33,.065,.075,0,0),(1.46,.056,.054,.008,0),(1.55,.055,.055,0,0)],2)
 body([(1.457,.024,.026,.058,0),(1.484,.062,.072,.031,0),(1.545,.092,.095,.015,0),(1.588,.094,.106,.004,0),(1.653,.085,.089,-.008,0),(1.70,.045,.049,-.02,0)],2,0,18)
 tube([(0,1.586,.104,.009),(0,1.539,.123,.012),(0,1.535,.106,.016)],2)
 orb(0,1.502,.109,.021,.004,.005,7,0,7)
 orb(0,1.64,-.021,.105,.091,.119,1,0,14)
 for s in [-1,1]:
  orb(s*.09,1.548,0,.013,.027,.019,2,0,7)
  orb(s*.039,1.566,.102,.018,.005,.006,8,0,7)
  orb(s*.038,1.566,.107,.006,.006,.003,1,0,7)
  tube([(s*.019,1.584,.11,.003),(s*.048,1.591,.101,.005),(s*.069,1.583,.076,.002)],1,0,5)
  orb(s*.09,1.609,-.015,.021,.07,.079,1,0,8)
  if gown:
   orb(s*.095,1.51,.022,.009,.016,.011,3,0,6)
   for j in range(7):orb(s*(.078+j*.004),1.56-.041*j,-.066-j*.012,.04,.044,.039,1,0,7)
 if style==1:
  orb(0,1.7,-.092,.086,.065,.083,1)
  body([(1.625,.113,.128,-.014,0),(1.646,.111,.126,-.014,0)],3)
  orb(0,1.645,.115,.014,.024,.009,5)
 if style==2:
  body([(1.59,.109,.1,-.035,0),(1.692,.126,.139,-.017,.04),(1.752,.073,.09,-.025,0),(1.76,.001,.001,-.018,0)],4,0,24,6)
  body([(1.681,.133,.148,-.016,0),(1.699,.126,.141,-.015,0)],3)
 if style==0:
  body([(1.639,.114,.125,-.014,0),(1.69,.142,.156,-.011,.046),(1.73,.133,.147,-.008,.06),(1.768,.02,.018,0,0)],0,0,24,8)
  body([(1.65,.122,.133,-.009,0),(1.672,.138,.147,-.011,0)],6)
  orb(.078,1.692,.108,.018,.021,.014,3)
 if style==3:
  orb(0,1.478,.062,.063,.062,.045,1)
  for s in [-1,1]:orb(s*.042,1.514,.088,.04,.013,.021,1)
  orb(0,1.546,-.061,.108,.114,.09,1)
 w=.126 if gown else .155
 body([(.872,.177,.117,-.014,.035),(1.005,w,.104,0,.018),(1.219,.184,.128,.008,.04),(1.316,.205,.116,0,.025),(1.362,.168,.096,0,.012),(1.393,.073,.079,0,0)],0,0,22,9)
 body([(1.36,.135,.097,0,0),(1.394,.082,.082,0,0),(1.415,.075,.077,0,0)],4 if gown else 6)
 body([(1.393,.085,.084,0,0),(1.404,.084,.082,0,0)],3)
 body([(.971,w+.018,.12,0,0),(1.03,w+.011,.117,0,0)],6)
 for y in [.974,1.025]:body([(y,w+.019,.121,0,0),(y+.008,w+.019,.121,0,0)],3)
 orb(0,1,.124,.031,.036,.012,3)
 orb(0,1,.135,.015,.018,.009,5)
 for j in range(8):
  orb(0,1.067+.035*j,.118+.018*sin(j*.34),.008,.008,.008,3,0,6)
 for s in [-1,1]:
  tube([(s*.104,1.37,.084,.008),(s*.066,1.307,.122,.008),(0,1.241,.141,.007)],3,0,6)
 orb(0,1.235,.147,.016,.027,.009,3)
 bottom=[.658,.097,.14,.536][style]
 ww=.34 if gown else .238
 dd=.32 if gown else .203
 body([(bottom,ww,dd,-.027,.091),(bottom+.11,ww*.932,dd*.932,-.022,.115),(.762,.215,.165,-.018,.071),(.93,.18,.116,-.014,.032),(1.,w,.104,0,.02)],0,0,40,12)
 for y,m,d in [(bottom,3,.014),(bottom+.025,6,.038),(bottom+.067,3,.007)]:
  rr=1.015-(y-bottom)*.596
  body([(y,ww*rr,dd*rr,-.026,.1),(y+d,ww*(rr-d*.6),dd*(rr-d*.6),-.026,.102)],m,0,40,12)
 if style in (2,3):
  for i in [0,1]:
   rows=[]
   for j in range(9):
    f=j/8
    rows.append([(a*(.185+.12*f),1.357-f*(.9 if i==0 else .951)+a*a*.059*f,-.036-.201*f-.084*(1-a*a)+.024*cos(16*a+f)) for a in np.linspace(-1,1,25)])
   rings(rows,0,6 if i else 0)
 for s in [-1,1]:
  b=1 if s==-1 else 2
  def limb(rows,m,t=0):loft([(x*s,y,z,a,d) for x,y,z,a,d in rows],m,b+t,10)
  limb([(.091,.36,0,.055,.055),(.095,.47,.01,.066,.067),(.091,.79,-.01,.092,.092),(.085,.89,0,.088,.086)],6)
  limb([(.091,.046,0,.053,.061),(.094,.125,0,.053,.056),(.095,.296,-.016,.066,.079),(.094,.406,0,.062,.066)],1)
  limb([(.095,.362,0,.071,.075),(.095,.406,0,.069,.072)],6)
  limb([(.096,.007,.045,.061,.117),(.096,.049,.051,.066,.121),(.094,.102,.017,.055,.079)],1)
  limb([(.222,1.016,.014,.052,.063),(.228,1.15,0,.068,.075),(.207,1.292,0,.086,.095),(.187,1.337,0,.061,.067),(.175,1.359,0,.014,.02)],0,2)
  limb([(.238,.822,.072,.046,.045),(.239,.957,.044,.062,.059),(.22,1.051,.008,.061,.066)],4 if gown else 0,2)
  limb([(.222,1.195,.0,.079,.086),(.223,1.218,.0,.085,.09)],3,2)
  limb([(.242,.809,.078,.052,.051),(.24,.879,.067,.055,.053)],6,2)
  limb([(.241,.824,.078,.055,.054),(.241,.835,.076,.055,.054)],3,2)
  orb(.242*s,.761,.088,.035,.074,.042,2,b+2,8)
  orb(.223*s,.768,.121,.017,.041,.017,2,b+2,7)
crowd={}
for j in range(222):
 z=rand(-164,322)
 if -7<z<24:continue
 dir=pick([-1,1]);side=pick([-1,1])
 lane=pick([0,1])
 x=side*(2.29+lane*2.21+1.058*(dir>0)+rand(-.124,.124))
 if any(abs(z-u)<2.51 for u in crowd.setdefault((dir,side,lane),[])):continue
 crowd[dir,side,lane].append(z)
 h=rand(.933,1.119)
 put(pick(['robe','tunic','court','cloak']),x,14.21,z,h,h,h,pick([0xB15C20,0x89212D,0x176264,0x173D7A,0x723451,0x49352A,0xCE994B,0xE4CFA9,0x455641,0x263859,0x4F314F]),60,0 if dir==1 else pi)
random.seed(385)
# Niante

# stepped stone supports, on the same terrace as each architectural mass
def base(x,y,z,w,d):
 if y<2:return
 foot=-20
 box(x,foot,z,w-.26,y-foot+.04,d-.26,0xF2E2C9,56)
 for hh,sz,ex,ma in [(y-6,2,1.1,0),(y-3.9,.77,2,2),(y-3,3.04,3.6,0)]:
  box(x,hh,z,w+ex,sz,d+ex,iv if ma==0 else go,ma)
 if y>38:
  for u in [-1,1]:
   for b in [-1,1]:
    box(x+u*(w*.5-1),foot,z+b*(d*.5-1),5,y-foot-4,5,wa)
  for u in range(1,int(w/22)):
   box(x+w*(u/int(w/22)-.5),foot,z-d*.5,2.2,y-foot-4,2.2,iv)
for s in [-1,1]:
 base(313*s,187,1113,225,188)
 base(486*s,136,1164,178,143)
 base(681*s,95,1348,276,190)
 for j in range(4):
  base((85+j*170)*s,180,1650,176,330)
  base((61+83*j)*s,210,1330,87,180)
  base((262+148*j)*s,12,1089,151,452)
 for x0,z,b,r in [(193,1073,217,24),(367,1223,218,19),(582,1082,88,24),(753,1272,226,15)]:
  base(x0*s,b,z,1.7*r,1.7*r)
 base(675*s,432,1656,26,310)
 base(107*s,218,1103,158,174)
 base(177*s,218,1051,14,156)
 base(69*s,218,1063,40,39)
 base(114*s,218,1069,34,34)
 for i in range(11):
  x=s*(110+i*54)
  box(x,-17,823,13,91,18,iv)
  box(x,68,823,14,6,20,wa)
  box(x,72,823,15,2.12,21,iv)
  if i<6:box(x+27*s,-23,856,54.1,191,46,wa,56)
 for x in range(122,682,48):
  box(s*x,-24,896,48.05,218,122,wa,56)
# summit
base(0,224,1480,241,184)
base(0,218,1187,158,48)
base(0,218,994,205,194)
base(0,218,1343,356,280)

box(0,-40,1834,1390,297.8,230,iv,56)
box(0,216,1116,124,58,109,iv,56)
put('panel',0,218,1061.2,31,54,1,iv,32)
for s in [-1,1]:
 box(s*76,217.65,973,13,.61,135,iv)
 for j in range(8):
  z=920.5+15*j
  box(s*76,273,z,8.91,.81,15.01,iv)
  box(s*76,274,z,8,.52,15,go,2)
  for k in range(4):
   cy(s*72,274.4,z-5.6+k*3.75,.95,3.25,iv)
  box(s*72,277.6,z,1.62,.88,15.1,iv)
  box(s*72,278.48,z,1.73,.42,15.22,go,2)
 for k in range(9):
  z=913+15*k
  cy(s*72,274,z,2.4,5,iv)
  ball(s*72,280,z,2.4,2.5,2.4,go)

def glass(x,y,z,w,h,d,stories=1):
 if y==75 or y==86:base(x,y,z,w,d)
 for i in range(stories):
  v=y+i*h/stories
  box(x,v,z,w,h/stories,d,wh,54)
  box(x,v,z,w+4,2.8,d+4,iv)
  box(x,v+2.82,z,w+4.3,1.25,d+4.3,go,2)
 for s in [-1,1]:
  for b in [-1,1]:column(x+s*w*.488,y,z+b*d*.49,3.4,h)
  n=max(2,round(w/31))
  for i in range(1,n):
   u=x+w*(i/n-.5)
   column(u,y,z+s*(d*.5),2.1,h)
   put('p',u,y+h+5,z+s*(d*.5),3,13,3,glt,2)
 if z>=900:
  for side in [-1,1]:
   zz=z+side*(d*.5+1.71)
   for t in range(1,n):
    u=x+w*(t/n-.5)
    cy(u,y+h-3.6,zz-side*1.48,4.5,1.195,iv)
    cy(u,y+h-2.4,zz-side*1.48,5.15,1.38,go,2)
    for v in [-1,1]:ball(u+v*1.71,y+h-2.63,zz,1.31,2.86,1.21,go)
   for t in range(round(w/4.2)):
    u=x-w*.5+(t+.5)*w/round(w/4.2)
    box(u,y+h-.89,zz,1.98,1.12,2.04,iv)
 box(x,y+h,z,w+8,5,d+8,wh)
 box(x,y+h+1.17,z,w+8.33,.58,d+8.33,go,2)
 box(x,y+h+3.21,z,w+8.81,1.31,d+8.81,wa,62)
 box(x,y+h+5,z,w+9,1.15,d+9,go,2)
 box(x,y+h+6.16,z,w+6,1.5,d+6,te,55)
def lantern(x,y,z,r,h):
 cy(x,y-16,z,r*2.01,16.1,iv,56)
 for off,wide,high,ma in [(-3,2.09,2,0),(-1,2.14,1.18,2),(.16,2.08,1.28,0),(h-3,2.05,1.87,0),(h-1.1,2.1,1.26,2)]:
  cy(x,y+off,z,r*wide,high,go if ma else iv,ma)
 cy(x,y,z,r*1.91,h,bl,55)
 for i in range(24):
  a=tau*i/24
  column(x+r*cos(a),y,z+r*sin(a),r*.045,h)
 cy(x,y+h,z,r*2.15,4,iv)
 cy(x,y+h+1.6,z,r*2.16,.76,go,2)
 dome(x,y+h+4,z,r*1.02)
for s in [-1,1]:
 glass(313*s,187,1113,225,121,188,2)
 glass(275*s,308,1150,152,101,106,1)
 glass(486*s,136,1164,178,168,143,2)
 glass(505*s,304,1181,124,74,111)
 lantern(504*s,382,1182,49,65)
 glass(681*s,95,1348,276,235,190,3)
 glass(675*s,330,1362,220,115,153)
 for j in range(4):
  x=s*(398+107*j)
  z=1410+rand(-25,34)
  glass(x,75,z,114,414+(j%2)*77,210,4)
  if j%2:lantern(x,575,z,44,101)
 for j in range(9):
  a=(j/8-.5)*1.23
  x=s*(401+410*sin(a));z=932+233*(1-cos(a))
  h=rand(3,39)
  glass(x,86,z,58,119+h,104,2)
  if j in [1,4,7]:tower(x,205+h,z,22,68,0)
  for q in range(7):
   tree(x+rand(-26,26),212+h,z+rand(-43,33),rand(18,34))
  if j in [2,5,8]:
   box(x,30,z-54,23,183+h,3,wh,17)
   box(x,30,z-78,39,2,61,te,20)
 for i in range(4):
  x=s*(61+83*i)
  glass(x,210,1330,87,235,180,3)
  glass(x,445,1349,70,133+(i%2)*67,128,2)
  if i%2:lantern(x,654,1349,32,67)
 for x0,z,b,r,h in [(193,1073,217,24,302),(367,1223,218,19,293),(582,1082,88,24,348),(753,1272,226,15,287)]:
  x=s*x0
  glass(x,b,z,r*1.7,h,r*1.7,3)
  lantern(x,b+h+7,z,r*.94,51)
 for j in range(4):
  x=s*(85+j*170)
  glass(x,180,1650,176,544-j*54,330,5)
  lantern(x,732-j*54,1610,54,94)
 for i in range(11):
  x=s*(110+i*54)
  column(x,74,823,4,100)
  if i>=4:box(x,-8,823,12,85,17,iv)
  if i>=6:box(x+27*s,0,853,55,162,48,wh,54)
  arch(x+s*27,174,823,49,24,10)
  box(x+s*27,198,823,54,5.6,12,wh)
  box(x+s*27,203.6,823,54,2,12,glt,2)
 for i in range(4):
  x=(262+148*i)*s
  glass(x,12,1089,151,119,452,2)
  for k in range(14):tree(x+rand(-69,69),137,895+rand(0,75),rand(14,28))
  for k in range(9):tree(x+rand(-67,67),132,1283+rand(0,31),rand(13,26))
 tower(704*s,0,823,48,208,0)
 box(704*s,39,890,49,69,141,wh,54)
 for i in range(4):
  x=(85+i*170)*s;h=731-i*54
  for j in range(22):
   tree(x+rand(-72,72),h,rand(1692,1796),rand(12,32),pick([0,0,1,2]))
  for j in range(4):
   z=1515+j*94
   if i==3:
    tower(s*675,432,z,21,143,0)
    for k in range(5):tree(s*rand(655,674),566,z+rand(-38,41),rand(12,28))
  for u in [-1,1]:
   box(x+u*67,h,1650,2,3,326,glt,2)

 for k in range(4):
  x=s*(248+k*32)
  box(x,315.4,1043,31.91,1.86,34,iv)
  box(x,317.26,1043,31.98,.62,34.6,go,2)
  box(x,317.88,1043,30.29,.38,32,0x40542E,1)
 for k in range(10):
  for j in range(6):
   x=rand(233,359)*s
   tree(x,318,rand(1028,1058),rand(8,21),pick([0,1,3]))
glass(0,224,1480,241,522,184,4)
glass(0,746,1480,171,189,155,2)
lantern(0,943,1480,80,81)
for x in [-107,107]:
 tower(x,732,1400,38,187,2)
box(0,258,1834,1390,32,230,wh)

def altitude(z):
 u=max(0,min(1,(z-810)/75))
 return (.185*(z-24)+.155*(z-340))*(1-u*u*(3-2*u))+248.86*u*u*(3-2*u)
def snap():
 return {k:len(o[1]) for k,o in objs.items()}
def setLevel(old,offset):
 for k,o in objs.items():
  for i in range(old.get(k,0),len(o[1])):
   q=list(o[1][i])
   q[10]+=offset-altitude(q[11])
   o[1][i]=tuple(q)
sl=snap()
def coursed(x,z,w,d,top,depth=128):
 box(x,top-depth,z,w,depth,d,wa,66)
 for down,out,hue,dh in [(1.5,3.2,iv,1.53),(1.94,2.6,go,.45),(3.2,1.7,wh,1.27),(5.2,.9,iv,2.02),(12,.7,iv,.8),(24,1.4,iv,1.31),(38,2,iv,2)]:
  box(x,top-down,z,w+out,dh,d+out,hue,2 if hue==go else 0)
def parapet(x,y,z,w):
 box(x,y,z,w,1.11,1.94,iv)
 box(x,y+1.09,z,w,.36,2.12,go,2)
 for j in range(int(w/1.32)):
  xx=x-w/2+(j+.5)*1.32
  cy(xx,y+1.41,z,.45,1.74,iv)
  ball(xx,y+2.19,z,.686,.89,.686,iv,0)
 box(x,y+3.08,z,w,.48,1.48,iv)
 box(x,y+3.56,z,w,.17,1.52,go,2)
def lamp(x,y,z,w):
 for l,d,h,c1 in [(0,1.74,.28,iv),(.28,1.35,.32,go),(.6,1.,.27,iv),(.87,.73,1.77,iv),(2.64,1.08,.33,go),(2.97,1.92,.41,iv),(3.38,2,.19,go)]:
  cy(x,y+l*w,z,d*w,h*w,c1,2 if c1==go else 0)
 ball(x,y+4.03*w,z,1.17*w,1.46*w,1.17*w,0xFFBF58,65)
 for j in range(6):
  a=tau*j/6
  cy(x+.709*w*cos(a),y+3.48*w,z+.709*w*sin(a),.096*w,1.38*w,go,2)
 put('p',x,y+4.83*w,z,2*w,.81*w,2*w,go,2)
 ball(x,y+5.69*w,z,.31*w,.55*w,.31*w,go)
coursed(0,870,100,65,0)
for s in (-1,1):
 coursed(s*45,862,16.8,63,0)
 for u in (17,29,41,50):
  xx=s*u
  box(xx,-119,836.9,4.2,115,5.9,iv)
  box(xx,-119,837.1,6.4,84,9.4,wa,66)
  for h in [-34,-22,-9,-6]:
   box(xx,h,836.5,5.1,1.2,7,iv)
  box(xx,-5.42,836.5,5.76,.52,7.74,go,2)
 for i in (23,35,46):
  put('panel',s*i,-28.8,835.92,7.55,23,1,wh,33)
 parapet(s*32.9,.01,837.2,34.1)
 for u in (16,29,50):lamp(s*u,.03,837.2,1.32)
 for x in [15,44]:
  cy(x*s,.03,846,6.8,.78,iv)
  cy(x*s,.8,846,6.4,.42,go,2)
  horse(x*s,1.23,846,5.47,-pi*.5+s*.55)
# Solid core and deep vaults
box(0,0,878.85,90,51.17,22.3,iv)
for side in [-1,1]:
 box(side*46,0,867,5.3,51,30,iv)
for x in [-29,0,29]:
 box(x,0,860,29,1.21,15.8,iv)
 arch(x,34.5,860.9,23.45,14.6,16.1)
 for j in range(2):
  put('band',x,34.5,852.63-j*.32,23.3+j*2,14.61+j*.75,.69,iv if j else go,0 if j else 2)
 for j in range(21):
  a=(j+.5)*pi/21
  xx=x+12.25*cos(a)
  yy=34.5+15.31*sin(a)
  ball(xx,yy,852.07,.712,.772,.58,go)
 for z in [853.7,858,862.3,866.6]:
  put('band',x,34.4,z,22.32,13.8,.72,wa,0)
  put('band',x,34.4,z-.12,22.19,13.77,.51,go,2)
 put('panel',x,1,867.46,22.79,47.7,1,iv,32)
 # doors
 box(x,1,867.18,13.76,22.7,.76,0x33414C,67)
 for u in [-6.5,0,6.5]:box(x+u,1.08,866.55,.24,22.56,.57,go,2)
 for j in range(4):
  box(x,1.24+j*5.47,866.6,13.5,.29,.43,go,2)
  for s in [-1,1]:
   xx=x+3.24*s
   box(xx,1.91+5.47*j,866.69,5.31,4.51,.265,0x745037,67)
   for a in range(8):
    t=a*tau/8
    put('o',xx+.59*sin(t),4.05+5.47*j-.59*cos(t),866.34,.436,1.72,.295,go,2,0,t)
   for k in [-1,1]:
    box(xx+2.555*k,1.92+5.47*j,866.44,.15,4.5,.31,glt,2)
    box(xx,4.05+k*2.19+5.47*j,866.43,5.11,.15,.31,glt,2)
   ball(xx,4.05+5.47*j,866.18,.87,.85,.37,go)
 put('band',x,23.35,866.56,13.6,8.15,.55,go,2)
 put('panel',x,23.5,866.7,12.4,7.4,1,wh,33)
 cy(x,35,859,.14,13.39,go,2)
 for u in [-1,1]:
  yy=34.28+u*1.31
  cy(x,yy,859,2.74,.27,go,2)
 ball(x,34.49,859,2.14,2.89,2.14,0xFFAF3E,65)
 for s in [-1,1]:
  box(x+13.07*s,0,860.91,2.87,34.57,16.06,iv)
  for z in [854,861,866]:
   column(x+s*11.11,1.18,z,.736,33.35)
  lamp(x+s*9.28,1.21,853.04,1.19)
  for j in range(6):
   box(x+s*10.3,.09+j*.18,849.11+j*.65,.89,.6+j*.18,.672,wa)
 for j in range(6):box(x,0,849.19+j*.66,19.95,.212*(j+1),.691,iv)
 box(x,49,860.8,29,2.16,16.34,iv)
 for j in range(12):box(x-13.25+2.42*j,50.07,851.76,1.26,1.23,1.45,iv)
for x in [-43.5,-14.5,14.5,43.5]:
 column(x,0,851.48,2.17,51.2)
 for j in range(12):
  a=j*pi/6
  ball(x+2.48*cos(a),48.79,851.5+2.48*sin(a),.98,2.43,.98,go)
for y,w,d,h,m in [(51,98,18.3,1.1,0),(52,99,19.2,.74,2),(52.7,98,18.6,.78,0)]:
 box(0,y,860,w,h,d,iv if m==0 else glt,m)
# full-width staircase down to third terrace
for i in range(96):
 z=761+i*.805
 top=-48.45+i*.51
 w=32.9+(95-i)*.117
 box(0,-124,z,w,124+top,.824,iv)
 for s in [-1,1]:
  x=(w*.5+.886)*s
  box(x,-126,z,2.68,128.56+top,.827,wa,66)
  box(x,top+2.44,z,3.11,.45,.838,iv)
  box(x,top+2.86,z,3.24,.155,.838,go,2)
  if i%16==14:lamp(x,top+2.99,z,1.04)
setLevel(sl,408.8)
sl=snap()
coursed(81.7,825.3,59.36,52.3,0,149)
for x in [54.5,64,74,84,94,104,110]:
 box(x,-148,798.21,2.4,143,4.1,iv)
 box(x,-148,797.6,4.32,122,5.4,wa,66)
 for b in [-5.2,-18.7,-28.6]:
  box(x,b,798.06,3.61,.66,5.26,go,2)
for x in [58.13,64.81,71.51,78.18,84.86,91.56,98.24,104.94]:
 column(x,0,800.4,.658,32.4)
for s in [-1,1]:
 for x in [53.1,110.1]:
  box(x,-143,825+20*s,5.58,141.84,6.2,wa,66)
 box(81.7,29.73+s*1.51,800.26,59,.62,2.1,go,2)
box(81.7,-132,823,57.7,131.69,47.5,iv)
setLevel(sl,165+altitude(824.74))

objs['leaves'][1][:]=[row for row in objs['leaves'][1] if not (abs(row[9])<55 and 833<row[11]<879 or 769<row[11]<840 and abs(row[9])<31)]

sl=snap()
for s in [-1,1]:
 for x in [109,132,155,178,201]:
  put('panel',s*x,389,832.2,21.8,47,1,wh,32)
  for v in [1,-1]:column(s*(x+10.48*v),385,831.8,1.1,54)
 for j in range(3):
  put('panel',s*97.39,393,846.05+21.4*j,21,44,1,wh,4,-s*pi/2)
  column(s*97.14,390,835.4+j*21.4,1.33,50)
 for ht,ma,w in [(437.,0,119),(439.,2,120),(441.,0,122),(443.,2,122)]:
  box(s*156,ht,860,w,2.01,57.56+(ht-437)*.47,iv if ma==0 else go,ma)
 for j in range(5):
  x=s*(108+j*23)
  parapet(x,445,833,23.05)
  lamp(x-11.54*s,445,833,1.18)
 for j in range(5):
  x=s*(58+j*6.15)
  box(x,372,863,6.15,29,15,iv)
  cy(x,401,858,3.11,1.,go,2)
  tree(x,402,858,15+j%3*5,1)
setLevel(sl,0.)
for i in range(16):
 for s in [-1,1]:
  x=s*(3.4+(i%3)*.366)
  z=788+2.91*i+1.3*s
  put(['tunic','robe','court','cloak'][(i+s)%4],x,0,z,1.1,1.1,1.1,[0xE4CFA3,0x7F2932,0x1B4484,0xFAEDCF][(i+s)%4],60,0)
for i in range(36):
 z=858.8+i*1.052
 top=217.94+i*.013
 box(0,210,z,81,top-210,1.06,iv)
 for s in [-1,1]:
  box(37*s,top-.02,z,3.4,1.45,1.063,iv)
  box(37*s,top+1.41,z,3.6,.18,1.091,go,2)
  if i%6==1:
   cy(37*s,top+1.53,z,2.23,2.5,iv)
   ball(37*s,top+4.93,z,2.1,2.18,2.1,glt)
  box(31.5*s,top,z,1.2,.085,1.05,bl,8)
for s in [-1,1]:
 for x in [16,45]:
  cy(s*x,217.86,856,3.81,1.15,iv)
  cy(s*x,219,856,3.18,1.44,go,2)
  horse(s*x,220.45,856,4.88,-pi/2-.31*s)
 for k in range(7):
  z=965+23*k
  box(s*177,184,z,8,34,9,iv)
 for x in [10,21,32,43,54,65,76]:
  box(x*s,274.5,1045,10.93,.91,7.8,iv)
  box(x*s,274.13,1044,10.91,.43,6.88,go,2)
 for j in range(9):
  z=916+j*15
  for x in [72,80]:
   box(x*s,269.2,z,.74,.76,14.99,go,2)
 for j in range(6):
  x=(206+33*j)*s
  box(x,315.5,1031,32,2.76,4,iv)
  for k in range(4):
   cy(x+(-12+k*8),318,1031,.77,2.75,iv)
  box(x,320.7,1031,33,.54,1.31,go,2)

for s in [-1,1]:
 for j in range(10):
  x=s*(46+j*20)
  for k in range(6):
   tree(x+rand(-19,19),218,962+rand(0,39),rand(11,30))

# Crown wall
def ridge(x):return 1850+143*sin(x*.0033)+175*cos(x*.0021)
def crest(x):return 534+117*cos(x*.0045)+57*sin(x*.008)+21*sin(x*.019)
nx=np.arange(-3500,1470,9.)
xx,dd=np.meshgrid(nx,np.arange(-870,861,10.))
zz=dd+np.vectorize(ridge)(xx)
rgen=np.random.default_rng(817)
v=np.vectorize(crest)(xx)
n1=sum(cv2.resize(rgen.standard_normal((k,k*2)),xx.shape[::-1],interpolation=2)*a for k,a in [(16,62),(49,33),(110,15),(210,5)])
height=(v-69+n1*np.clip(abs(dd)/140,0,1)*.69-abs(dd)*.69)
height-=np.clip((xx+515)/610,0,1)*470
obj('peak')
A=np.stack([xx,height,zz],axis=2)
V=np.stack([A[:-1,:-1],A[1:,:-1],A[1:,1:],A[:-1,:-1],A[1:,1:],A[:-1,1:]],axis=2).reshape(-1,3,3)
norm=np.cross(V[:,1]-V[:,0],V[:,2]-V[:,0]);norm/=np.linalg.norm(norm,axis=1,keepdims=True)
objs['peak']=(np.concatenate([V.reshape(-1,3),np.repeat(norm,3,axis=0),np.zeros((V.size//3,2))],axis=1),[])
put('peak',0,0,0,1,1,1,wh,22)
for x in range(-3420,-490,90):
 z=ridge(x);y=crest(x)
 tower(x,y-99,z,33,155,1 if x%360==0 else 0)
 for side in [-1,1]:
  put('panel',x,y-27,z+side*16.95,12,62,1,bl,10,0 if side<0 else pi)
 for j in range(9):
  u=x+5+10*j;v=ridge(u);a=atan2(ridge(u+5)-ridge(u-5),10)
  h=crest(u)
  box(u,h-135,v,10.6/cos(a),149,21,wa,0,a)
  box(u,h+14,v,10.8/cos(a),3.1,23,iv,0,a)
  for s in [-1,1]:
   box(u-s*10*sin(a),h+17,v+s*10*cos(a),10.9/cos(a),2.61,3.3,iv,0,a)
   box(u-s*10*sin(a),h+19.6,v+s*10*cos(a),5.3,3,3,iv,0,a)
   if j%3==1:column(u-s*11*sin(a),h-76,v+s*11*cos(a),2.94,89)

for name,(bu,ins) in objs.items():
 if name in ['earth','farm','mnt','peak','gull','tunic','court','cloak','robe']:continue
 ins[:]=[q for q in ins if not (56<q[9]<661 and 185<q[11]<419 and q[10]<145)]
np.savez('build/scene/Garthra-v7-core.npz',**{key+k:np.asarray(v[i],dtype='f') for k,v in objs.items() for i,key in enumerate(['v','i']) if len(v[1])})