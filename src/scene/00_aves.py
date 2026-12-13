import numpy as np,cv2,base64
from math import sin,cos,tau,pi
ge=[]
def norm(n):return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-8)
def push(p,n,m):
 ge.append(np.column_stack([p,n,np.clip((np.abs(p[:,0])-.055)/.87,0.,1.) if wings else np.zeros(len(n)),np.broadcast_to(m,(len(n),))]))
def rings(pts,m):
 p=np.array(pts)
 n=norm(np.cross(np.roll(p,-1,axis=1)-np.roll(p,1,axis=1),np.gradient(p,axis=0)))
 ids=np.arange(p.shape[0]*p.shape[1]).reshape(p.shape[:2])
 s=np.roll(ids,-1,axis=1);ix=np.stack([ids[:-1],s[:-1],s[1:],ids[:-1],s[1:],ids[1:]],axis=-1).ravel()
 push(p.reshape(-1,3)[ix],n.reshape(-1,3)[ix],m)
def curve(p,k=2):
 out=[];p=np.array(p)
 for i,(a,b) in enumerate(zip(p,p[1:])):
  d=p[i-1] if i>0 else a;e=p[i+2] if i+2<len(p) else b
  for t in np.arange(k)/k:out.append(a+(b-a)*(3-2*t)*t*t+.5*t*(1-t)*((1-t)*(b-d)-t*(e-a)))
 return np.array(out+[p[-1]])
def rod(rows,m=0,n=8,k=2):
 rows=curve(rows,k);p=rows[:,:3];T=norm(np.gradient(p,axis=0));u=np.eye(3)[np.argmin(abs(T).max(0))]
 U=[]
 for t in T:
  u=norm(u-t*(u@t));U.append(u)
 U=np.array(U);v=np.cross(T,U);a=np.arange(n)[None,:,None]*(tau/n)
 rings(p[:,None,:]+(U[:,None,:]*np.cos(a)+v[:,None,:]*np.sin(a))*np.maximum(.00006,rows[:,None,3:4]),m)
def line(a,b,r,m=0,n=8):rod([(*a,r),(*b,r)],m,n,1)
def loft(rows,m=0,n=16,k=2):
 q=curve(rows,k);a=np.arange(n)[None,:]*tau/n
 rings(np.stack([q[:,0:1]+np.cos(a)*q[:,3:4],np.broadcast_to(q[:,1:2],(len(q),n)),q[:,2:3]-np.sin(a)*q[:,4:5]],axis=-1),m)
def oval(x,y,z,w,h,d,m=0,n=9):
 loft([(x,y+h*sin(t),z,w*cos(t),d*cos(t)) for t in np.linspace(-1.55,1.55,max(5,n//2+1))],m,n,1)



wings=False
snow,pearl,amber,ink,wax,peach,glint=range(7)
def body(rows,m,n,k):
 q=curve(rows,k);a=np.arange(n)[None,:]*tau/n
 rings(np.stack([np.cos(a)*q[:,2:3],q[:,1:2]+np.sin(a)*q[:,3:4],np.broadcast_to(q[:,0:1],(len(q),n))],axis=-1),m)
def single():
 body([(-.265,.003,.015,.014),(-.221,.005,.057,.043),(-.122,.003,.086,.073),(-.037,-.003,.103,.095),(.058,-.009,.108,.108),(.13,-.007,.097,.101),(.191,.004,.076,.075),(.226,.028,.062,.058),(.26,.048,.064,.06),(.29,.055,.066,.066),(.32,.056,.057,.062),(.343,.05,.039,.045),(.356,.044,.007,.012)],snow,16,2)
 # beak and waxy upper ridge
 body([(.331,.041,.033,.014),(.353,.04,.024,.011),(.388,.036,.014,.007),(.407,.033,.002,.002)],peach,8,1)
 body([(.331,.055,.033,.015),(.35,.055,.027,.018),(.38,.052,.021,.013),(.404,.043,.012,.009),(.412,.032,.003,.002)],amber,10,2)
 oval(.0,.07,.353,.021,.011,.017,wax,8)
def face():
 oval(.0603,.066,.303,.006,.014,.0145,peach,8)
 oval(.064,.066,.303,.006,.011,.011,ink,9)
 oval(.067,.066,.305,.0034,.008,.008,amber,7)
 oval(.068,.066,.307,.004,.0071,.0071,ink,7)
 oval(.071,.069,.309,.0016,.0017,.0019,glint,5)
 oval(.0198,.06,.371,.0026,.002,.0054,peach,5)
def wy(x,z):
 return .033+.094*sin((x-.055)*3.46)-.021*max(0.,(x-.49)/.434)**2-.031*((z-.035)/.21)**2+.039*z
def ty(x,z):return -.003+.029*((z+.178)/.27)**2+.014*(x/.147)**2
def quill(a,b,c,w,m,Y=wy,offset=.0,broad=0,steps=6):
 p=[]
 for t in {7:[0,.163,.35,.533,.7,.844,.948,1],6:[0,.25,.53,.756,.90,.972,1],5:[0,.3,.58,.826,.964,1]}[steps]:
  x,z=(1-t)**2*np.array(a)+2*t*(1.-t)*np.array(b)+t*t*np.array(c)
  dx,dz=norm((np.array(b)-a)*(1-t)+(np.array(c)-b)*t)
  f=(.27+.76*max(0,sin(t*pi*.96))**.58) if not broad else (.49+.53*max(0,sin(t*1.8))**.55)
  if t==1:f=.13 if not broad else .29
  elif t>.925:f*=.9 if not broad else .73
  if t==0:f=.24
  d=w*f
  sp=[]
  for u,v in [(-1,0),(-.32,.81),(.29,1),(1,0),(1,0),(.28,-.83),(-.42,-.52),(-1,0)]:
   X=x-dz*d*u;Z=z+dx*d*u
   y=Y(X,Z)+offset*(.4+.6*t)+d*(v*.124+u*.12)+.0046*sin(2.5*t)
   sp.append([X,y,Z])
  p.append(sp)
 p=np.array(p)
 for w in [p[:,:4],p[:,4:]]:
  normals=norm(np.cross(np.gradient(w,axis=1),np.gradient(w,axis=0)))
  ids=np.arange(len(w)*4).reshape(-1,4)
  i=ids[:-1,:-1]
  ix=np.stack([i,i+1,i+5,i,i+5,i+4],axis=-1).ravel()
  push(w.reshape(-1,3)[ix],normals.reshape(-1,3)[ix],m)
def tail():
 for i in range(-4,5):
  f=i/4
  quill((f*.024,-.163),(f*.079,-.33),(f*.129,-.448+.039*f*f),.027,pearl if abs(i) in [2,4] else snow,ty,-.0025*abs(i),1,6)
def wing():
 rows=[(.018,-.074,.088,.039),(.105,-.135,.148,.049),(.165,-.144,.133,.042),(.24,-.127,.118,.034),(.323,-.093,.141,.03),(.391,-.058,.157,.024),(.44,-.03,.164,.018),(.496,.019,.161,.014),(.56,.055,.149,.011),(.626,.087,.137,.007),(.678,.107,.114,.003)]
 p=[]
 for x,zl,zh,h in curve(rows,2):
  s=[]
  for a in np.arange(14)*tau/14:
   z=(zh+zl)/2+(zh-zl)/2*sin(a)
   y=wy(x,z)+h*cos(a)*(.85+.3*sin(a))
   s.append([x,y,z])
  p.append(s)
 rings(p,snow)
 # flight feathers
 prim=[
 ((.46,.133),(.72,.169),(.881,.099),.036),
 ((.46,.104),(.724,.135),(.927,.036),.044),
 ((.46,.085),(.716,.091),(.911,-.036),.047),
 ((.437,.061),(.677,.044),(.856,-.106),.051),
 ((.42,.05),(.65,.003),(.784,-.159),.055),
 ((.396,.038),(.591,-.039),(.708,-.203),.06),
 ((.38,.023),(.539,-.081),(.625,-.222),.062),
 ((.358,.002),(.485,-.094),(.539,-.236),.061)]
 for i,(a,b,c,w) in enumerate(prim):
  quill(a,b,c,w,pearl if i in [0,2,4,6] else snow,wy,.002-i*.00105,0,7)
 for i in range(7):
  t=i/6
  quill((.338-.22*t,.012-.035*t),(.411-.291*t,-.114),(.472-.366*t,-.24+.031*t*t-.007*sin(pi*t)),.052-.012*t,pearl if i in [1,3,5] else snow,wy,-.005+.003*t,1,5)

 # short dorsal coverts tucked between overlapping flight feathers
 for i in range(8):
  f=i/7
  a=np.array([.116+.39*f,-.032+.145*f])
  b=np.array([.163+.565*f,-.158+.20*f*f])
  dx,dz=norm(b-a)
  p=[]
  for t,width in [(0,.019),(.37,.046),(.776,.048),(1,.008)]:
   x,z=a+t*(b-a);s=[]
   for u in [-1,0,1]:
    X=x-u*width*dz;Z=z+u*width*dx
    H=(.034*(1.-f)**.82+.004)*(1-t)**.7+.006+.004*(1-u*u)-.005*f**3
    s.append([X,wy(X,Z)+H,Z])
   p.append(s)
  p=np.array(p)
  normals=norm(np.cross(np.gradient(p,axis=1),np.gradient(p,axis=0)))
  i=np.arange(12).reshape(4,3)[:-1,:-1]
  ix=np.stack([i,i+1,i+4,i,i+4,i+3],axis=-1).ravel()
  push(p.reshape(-1,3)[ix],normals.reshape(-1,3)[ix],snow)

single();tail()
mark=len(ge);face()
wings=True
wing()
for g in ge[mark:]:
 h=g.reshape(-1,3,8)[:,::-1].copy().reshape(-1,8);h[:,[0,3]]*=-1;ge.append(h)
v=np.vstack(ge).astype('f4').reshape(-1,3,8)
P=v[:,:,:3];N0=v[:,:,3:6];tri=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);sign=(tri*N0.mean(1)).sum(1);mask=np.linalg.norm(tri,axis=-1)>1e-11
v[sign<0]=v[sign<0,::-1]
v=v[mask]

q=v.reshape(-1,8)
print(q.dtype,len(q)//3,q.min(0),q.max(0),np.isfinite(q).all(),(np.linalg.norm(q[:,3:6],axis=-1)<.99).sum(),(sign<0).sum(),np.unique(v[:,0,7],return_counts=True))
with open('build/scene/Garthra-v10-aves.npz','wb') as r:np.savez(r,vaves=q)
