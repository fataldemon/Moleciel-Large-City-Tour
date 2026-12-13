import numpy as np,cv2,base64
from math import sin,cos,tau,pi
ge=[]
def norm(n):return n/np.maximum(np.linalg.norm(n,axis=-1,keepdims=True),1e-8)
def push(p,n,m):
 ge.append(np.column_stack([p,n,np.zeros(len(n)),np.broadcast_to(m,(len(n),))]))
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


def lathe(q,m=0,n=120):
 loft([(0,y,0,x,x) for x,y in q],m,n,1)
def frame(a,t=0):
 v=np.array([sin(a),0,-cos(a)])
 u=np.array([cos(a),0,sin(a)])
 j=np.array([0.,1.,0.])
 return v*cos(t)+j*sin(t),u,j*cos(t)-v*sin(t)
def skin(a,x,t,h=0):
 R,U,J=frame(a+x,t)
 return (1+h)*R+np.array([0,.18,0])
def belt(a,x,y,h=0):return (1+h)*frame(a+x)[0]+np.array([0,y,0])
def lace(a,rows,m=1,n=6,k=1,h=.021,f=skin):
 rod([(*f(a,x,t,h),r) for x,t,r in curve(rows,k)],m,n,1)
def leaf(a,rows,m=0,n=1,h=.021,f=skin):
 q=curve(rows,n);T=norm(np.gradient(q[:,:2],axis=0))
 p=[]
 for (x,y,r),(tx,ty) in zip(q,T):
  p.append([f(a,x+ty*w*r,y-tx*w*r,h+d*r) for w,d in ((-.967,.0),(-.56,.25),(0,.68),(.56,.25),(.967,.0),(.75,-.23),(0,-.35),(-.75,-.23))][::-1])
 rings(p,m)
def jewel(a,t,w,h,deep=.026,m=3,f=skin,base=.023,n=12,wire=True):
 R,U,J=frame(a,t if f==skin else 0);o=f(a,0,t,base)
 # Raised milgrain bezel
 def g(s,d):return [o+s*(U*w*cos(b)-J*h*sin(b))+R*d for b in np.arange(n)*tau/n]
 if wire:rings([g(.98,-.016),g(1.08,.001),g(.965,.009),g(.728,.011),g(.68,.004)],1)
 rings([g(.78,.003),g(.75,deep*.705),g(.47,deep),g(.011,deep*1.003)],m)
N=12
glaze,bright,patina,gem,white,gold=5,1,2,3,4,0
def shell():
 # scalloped cobalt enamel
 p=[]
 for t in np.linspace(0,pi/2-.0001,28):
  p.append([skin(a,0,t,(.0042-.0042*cos(a*N))*cos(t)**2) for a in np.arange(144)*(-tau/144)])
 rings(p,glaze)
 lathe([(0.004,0),(.97,0),(.981,.008),(.981,.152),(.995,.18),(1.,.18)],glaze,144)
 lathe([(1.,.0),(1.029,.006),(1.034,.017),(1.028,.026),(1.009,.03),(1.005,.035),(.983,.039)],gold)
 lathe([(.98,.034),(1.009,.039),(1.004,.045),(.98,.047)],bright)
 lathe([(.98,.137),(1.009,.143),(1.008,.151),(.992,.154)],bright)
 lathe([(.988,.151),(1.013,.155),(1.025,.164),(1.026,.172),(1.019,.18),(1,.191)],gold)
 lathe([(.994,.184),(1.014,.189),(1.014,.198),(.999,.201)],bright)
 for i in range(N):
  a=i*tau/N
  # bronze plate, bevel & central raised ridge
  tlist=np.linspace(.0,1.456,24)
  for m,pts in [(patina,[(-.025,-.002),(-.025,.01),(0,.012),(.025,.01),(.025,-.002)]),
                   (gold,[(-.019,.009),(-.019,.017),(-.015,.022),(0,.023),(.015,.022),(.019,.017),(.019,.009)]),
                   (bright,[(-.009,.021),(-.006,.029),(0,.031),(.006,.029),(.009,.021)])]:
   rings([[skin(a,dx/(cos(t)**.61),t,dz) for dx,dz in pts[::-1]] for t in tlist],m)
  # drum diamonds and openwork
  for d in [0,.5]:
   z=a+d*tau/N
   jewel(z,.092,.043 if not d else .031,.061 if not d else .044,.029,gem if not d else white,belt,.019,n=10)
   for s in (-1,1):
    lace(z,[(s*x,y,r) for x,y,r in [(0,.143,.007),(.049,.121,.008),(.078,.092,.006),(.113,.068,.006),(.131,.066,.006)]],gold,6,1,.007,belt)
    lace(z,[(s*x,y,r) for x,y,r in [(0,.04,.007),(.049,.064,.008),(.078,.092,.006),(.113,.117,.006),(.131,.118,.006)]],bright,6,1,.003,belt)
  # 2 rib accents
  leaf(a,[(0,.015,.012),(0,.09,.053),(0,.148,.043),(0,.25,.013),(0,.302,.001)],gold,2,.028)
  jewel(a,.091,.034,.055,.022,gem,skin,.053,10)
  leaf(a,[(0,.98,.003),(0,1.05,.046),(0,1.18,.103),(0,1.32,.103),(0,1.39,.051),(0,1.44,.019)],gold,2,.026)
  rod([(*skin(a,0,t,h),r) for t,h,r in curve([(1.,.034,.003),(1.08,.066,.011),(1.16,.087,.013),(1.24,.101,.013),(1.31,.094,.012),(1.39,.061,.007)],2)],bright,6,1)

def fleur():
 for i in range(N):
  # ocean wave, lily, upper floret
  a=(i+.5)*tau/N
  for s in (-1,1):
   lace(a,[(s*x,y,r) for x,y,r in [(0,.302,.009),(.072,.29,.013),(.141,.236,.012),(.177,.157,.009),(.214,.114,.008),(.2618,.105,.011)]],gold,7,2,.018)
   lace(a,[(s*x,y,r) for x,y,r in [(.06,.045,.004),(.102,.097,.009),(.125,.157,.009),(.105,.195,.009),(.067,.194,.008),(.067,.168,.005),(.079,.16,.003)]],bright,6,2,.021)
   leaf(a,[(s*x,y,r) for x,y,r in [(.013,.13,.003),(.042,.081,.019),(.087,.047,.019),(.131,.041,.009),(.163,.064,.001)]],gold,2,.019)
   leaf(a,[(s*x,y,r) for x,y,r in [(.022,.353,.004),(.065,.448,.023),(.121,.485,.032),(.171,.467,.021),(.178,.428,.009),(.151,.416,.001)]],gold,2,.021)
   lace(a,[(s*x,y,r) for x,y,r in [(0,.25,.006),(.065,.325,.01),(.136,.372,.009),(.207,.409,.009),(.234,.472,.006),(.244,.516,.001)]],bright,6,2,.024)
   lace(a,[(s*x,y,r) for x,y,r in [(0,.99,.001),(.042,1.057,.011),(.11,1.119,.014),(.203,1.19,.012),(.248,1.279,.007)]],bright,7,2,.022)
   leaf(a,[(s*x,y,r) for x,y,r in [(0,1.44,.017),(.135,1.328,.07),(.135,1.222,.059),(.05,1.146,.011),(0,1.092,.001)]],gold,2,.02)
  jewel(a,.175,.056,.103,.035,gem,base=.018,n=12)
  leaf(a,[(0,.208,.008),(0,.291,.045),(0,.363,.033),(0,.469,.068),(0,.547,.049),(0,.64,.001)],gold,2,.02)
  rod([(*skin(a,0,t,h),r) for t,h,r in curve([(.35,.043,.002),(.418,.052,.009),(.469,.067,.01),(.546,.054,.007),(.593,.037,.001)],2)],bright,6,1)
  leaf(a,[(0,.326,.004),(0,.394,.018),(0,.469,.027),(0,.527,.017),(0,.576,.001)],white,2,.052)
  jewel(a,.313,.046,.045,.025,gem,base=.052,n=10)
  jewel(a,1.284,.034,.074,.024,gem,base=.022,n=10)

def apex():
 lathe([(.191,1.153),(.19,1.181),(.184,1.2),(.153,1.213),(.123,1.217),(.101,1.222),(.1,1.23),(.091,1.237),(.08,1.244),(.016,1.25)],gold,56)
 lathe([(.106,1.215),(.107,1.221),(.09,1.225)],bright,48)
 lathe([(.079,1.237),(.079,1.254),(.06,1.268),(.042,1.296),(.006,1.306)],gem,48)
 lathe([(.09,1.246),(.083,1.254),(.075,1.256)],bright,48)
 for i in range(12):
  a=i*tau/12

  rod([(sin(a)*r,y,-cos(a)*r,d) for r,y,d in [(.083,1.246,.009),(.061,1.28,.008),(.052,1.318,.001)]],bright,6,1)
 lathe([(.043,1.27),(.047,1.307),(.035,1.315),(.023,1.336),(.016,1.365)],gold,32)
 cy=1.408
 rod([(.092*cos(t),cy+.092*sin(t),.002,.009) for t in np.linspace(0,tau,41)],bright,8,1)
 for i in range(12):
  b=i*tau/12
  d=.123 if i%3==0 else .108
  if i==3:d=.156
  if i==9:continue
  rod([(r*cos(b),cy+r*sin(b),.002,w) for r,w in [(.081,.004),(.096,.012),(d,.001)]],gold,6,1)
 tri=[(0,cy+.08,-.007),(.081,cy-.051,-.007),(-.081,cy-.051,-.007)]
 for a,b in zip(tri,tri[1:]+tri[:1]):
  line(a,b,.01,gold,10)
  oval(*a,.011,.011,.012,bright,8)
 line((-.088,cy+.015,.002),(.088,cy+.015,.002),.004,bright,6)
 oval(0,cy+.014,.001,.028,.028,.02,white,14)
 oval(0,cy+.014,-.015,.022,.022,.011,gold,12)

shell();fleur();apex();v=np.vstack(ge).astype('f4').reshape(-1,3,8)
P=v[:,:,:3];N0=v[:,:,3:6];tri=np.cross(P[:,1]-P[:,0],P[:,2]-P[:,0]);sign=(tri*N0.mean(1)).sum(1);mask=np.linalg.norm(tri,axis=-1)>1e-11
v[sign<0]=v[sign<0,::-1]
v=v[mask]

q=v.reshape(-1,8)
out={k:q[q[:,7]==i] for i,k in enumerate(['vgold','vchase','vpatina','vsapphire','velectrum','vglaze'])}
print(q.dtype,len(q)//3,q.min(0),q.max(0),np.isfinite(q).all(),(np.linalg.norm(q[:,3:6],axis=-1)<.99).sum(),(sign<0).sum(),{k:len(r)//3 for k,r in out.items()})
with open('build/scene/Garthra-v9-dome.npz','wb') as r:np.savez(r,**out)
