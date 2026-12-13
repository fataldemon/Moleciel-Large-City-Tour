outputs={}
name='arabian'
import numpy as np, cv2, base64, json, struct
def parse(path):
 a=open(path,'rb').read();print(len(a),a[:32])
 n=int.from_bytes(a[12:16],'little')
 j=json.loads(a[20:20+n])
 return j,a[n+28:]
j,b=parse('scene/components/Garthra-v8-'+name+'.glb')
def load(k):
 a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];n={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
 r=np.frombuffer(b,{5126:'f',5123:'H',5125:'I'}[a['componentType']],a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0))
 return r.reshape(-1,n) if n>1 else r
parts=[]
for mesh in j['meshes']:
 p=mesh['primitives'][0];a=p['attributes'];parts.append((load(a['POSITION']),load(a['NORMAL']),load(p['indices'])))

p,n,f=parts[0]
p=p[:,[2,1,0]]*[.69,.555,-.64]+[0,.5249 if name=='arabian' else .49,0]
n=n[:,[2,1,0]]*[1,1,-1]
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
def horse():
 A=name=='arabian'
 x,y,z=p.T
 if A:
  t=np.clip((.465-y)/.161,0,1)*np.clip((x-.047)/.069,0,1)*np.clip((z-.008)/.04,0,1)
  angle=np.clip((.284-y)/.121,0,1)*-1.64*t
  def pivot(a,b,theta):
   xx=x-a;yy=y-b
   x[:]=a+xx*np.cos(theta)-yy*np.sin(theta)
   y[:]=b+xx*np.sin(theta)+yy*np.cos(theta)
  pivot(.159,.221,angle);pivot(.183,.418,1.14*t)
  x[:]+=.092*np.clip((.35-y)/.35,0,1)*np.clip((-x-.09)/.1,0,1)*np.sign(z)*np.clip((x+.523)/.028,0,1)
 else:
  x[:]+=.075*np.clip((.36-y)/.36,0,1)*np.clip((x-.01)/.08,0,1)*np.sign(z)
 # area-weighted normal welding, incl. split UV seams
 idx=f.reshape(-1,3)
 nn=np.cross(p[idx[:,1]]-p[idx[:,0]],p[idx[:,2]]-p[idx[:,0]])
 _,l=np.unique(p.round(5),axis=0,return_inverse=True);l=l.reshape(-1)
 vn=np.zeros((int(l.max())+1,3));np.add.at(vn,l[f],np.repeat(nn,3,axis=0))
 out=norm(vn[l])
 m=np.zeros(len(idx));cent=p[idx].mean(1)
 m[cent[:,1]<.045]=4
 m[(cent[:,0]<-.048- .456)&(cent[:,1]<.641)]=2
 push(p[f],out[f],np.repeat(m,3))

def rider(A):
 # Saddle, panels and legs
 oval(-.075,.735,0,.182,.057,.158,4,14)
 for s in (-1,1):
  oval(-.076,.634,s*.14,.17,.108,.041,2,16)
  for u in [0,1]:
   pts=[]
   for t in np.linspace(0,pi,12):
    pts.append((-.076+(.174-.014*u)*cos(t),.64-(.114-.014*u)*sin(t),s*(.16+.016*u),.005))
   rod(pts,1,6,1)
  for i in range(9):
   x=-.212+i*.033
   oval(x,.53+.036*((x+.076)/.136)**2,s*.161,.008,.013,.008,1)
  rod([(-.099,.776,s*.039,.067),(-.026,.717,s*.122,.059),(.061,.636,s*.163,.047),(.065,.602,s*.184,.033)],4,14,3)
  rod([(.068,.627,s*.183,.034),(.046,.568,s*.192,.039),(.008,.488,s*.197,.024),(.002,.429,s*.192,.021)],2,12,3)
  oval(.026,.423,s*.191,.062,.026,.031,4,12)
  oval(.067,.633,s*.191,.041,.041,.023,1)
  for off in [-1,1]:line((.02,.693,s*.161),(.025+off*.043,.397,s*.208),.0049,1)
  line((-.024,.394,s*.201),(.071,.394,s*.201),.007,1)
  for i in range(6):
   x=.023-i*.028;h=.706+.021*sin(i*.54)
   rod([(x-.039,.809,s*.081,.016),(x,.726,s*.138,.018),(x+.017,h-.047,s*.161,.012)],0,8,1)
   oval(x+.016,h-.048,s*.166,.006,.008,.004,1,6)
 # torso tunic
 loft([(-.086,.73,0,.055,.094),(-.086,.795,0,.083,.085),(-.08,.872,0,.069,.072),(-.079,.956,0,.096,.118),(-.078,1.022,0,.092,.126),(-.074,1.067,0,.053,.082),(-.071,1.092,0,.036,.041)],0,20,3)
 for y,a,d in [(.837,.078,.087),(.862,.078,.082),(.88,.078,.082),(1.055,.075,.104),(1.071,.063,.088)]:
  loft([(-.08,y,0,a,d),(-.08,y+.007,0,a+.002,d+.002),(-.08,y+.009,0,a,d)],1,20,1)
 oval(.001,.854,0,.007,.025,.023,1)
 for s in [-1,1]:
  # cloaked upper sleeves
  rod([(-.082,1.016,s*.075,.047),(-.046,1.014,s*.137,.045),(.026,1.021,s*.157,.037) if A and s==1 else (-.008,.939,s*.162,.037)],2,12,3)
  for k in range(3):oval(-.048+k*.013,1.031-k*.017,s*(.126+.011*k),.062,.028,.059,1 if k==0 else 0,12)
  # both arms
  raised=A and s==1
  if raised:
   elbow=(.047,1.033,.171);wrist=(.193,1.133,.131)
  else:
   elbow=(-.005,.917,s*.159);wrist=(.127,.957,s*.065)
  ex,ey,ez=elbow;wx,wy,wz=wrist
  rod([(-.051,1.015,s*.127,.043),(ex,ey,ez,.035),((ex+wx)*.5,(ey+wy)*.5,(ez+wz)*.5,.029),(wx,wy,wz,.019)],0,12,3)
  rod([(*np.array(elbow)*.35+np.array(wrist)*.65,.028),(*np.array(elbow)*.1+np.array(wrist)*.9,.022)],2,10,1)
  oval(wx,wy,wz,.024,.024,.024,1)
  if raised:
   oval(wx+.021,wy+.014,wz,.032,.024,.015,0)
   for i in range(4):
    rod([(wx+.035,wy+.003+i*.007,wz,.0055),(wx+.063,wy+.01+i*.008,wz-.008,.005),(wx+.073-.001*(i-1)**2,wy+.01+i*.009,wz-.015,.003)],0,6)
   line((wx+.014,wy+.021,wz),(wx+.048,wy+.044,wz-.012),.0065)
  else:
   oval(.144,.965,wz,.023,.025,.022,0)
   for i in range(4):oval(.158,.951+.009*i,wz,.011,.006,.017,1,7)
   oval(.149,.98,wz-.015*s,.014,.008,.011,0,7)
  # brooch
  oval(-.012,1.022,s*.079,.012,.028,.028,1)
  oval(-.001,1.022,s*.079,.012,.017,.017,3)
 # cloak 
 for j in range(2):
  rows=[]
  for t in np.linspace(0,1,19):
   row=[]
   for u in np.linspace(-1,1,33):
    fl=(.009+.011*t)*cos(21*u+t*3)
    row.append((-.089-.471*t**1.3+u*u*.093-.011*j+fl,1.07-.294*t-.043*u*u-.045*sin(t*pi*1.6)+.034*u*t+.025*t*sin(3*u)+.008*j,(.126+.074*t)*u+.056*t*t+fl*.46))
   rows.append(row)
  rings(rows,2 if A else 4)
  if j==1:
   rod([(*p,.0062) for p in row],1,7,1)
   for t in [0,-1]:rod([(*row[t],.005) for row in rows],1,7,1)
 # face
 oval(-.07,1.082,0,.037,.078,.039,0,12)
 loft([(-.034,1.089,0,.024,.012),(-.054,1.101,0,.047,.042),(-.056,1.125,0,.055,.048),(-.063,1.159,0,.061,.054),(-.066,1.185,0,.061,.053),(-.068,1.22,0,.051,.052),(-.071,1.25,0,.004,.004)],0,20,3)
 rod([(-.006,1.172,0,.006),(.003,1.149,0,.008),(.01,1.137,0,.009),(.002,1.131,0,.007)],1)
 oval(-.0004,1.119,0,.004,.004,.017,2)
 for s in [-1,1]:
  oval(-.069,1.139,.053*s,.013,.021,.008)
  oval(-.005,1.151,.021*s,.004,.006,.013,2)
  oval(-.001,1.151,.021*s,.003,.004,.004,3)
  rod([(0,1.16,.008*s,.004),(-.005,1.165,.026*s,.005),(-.019,1.16,.038*s,.003)],1)
  for i in range(6):
   rod([(-.077-.008*i,1.166,.047*s,.014),(-.094-.009*i,1.118,.054*s,.017),(-.112-.012*i,1.077+s*.004,.068*s,.014),(-.104-.016*i,1.043,.074*s,.004)],2,7,2)
  if not A:
   for i in range(7):
    t=i/6
    rod([(-.064*t,1.11+.047*t,.045*t*s,.01),(-.04*t,1.073+.036*t,.036*t*s,.012),(.013-.06*t,1.024+.045*t,.024*t*s,.003)],2,7,2)
 # circlet and laurel
 oval(-.07,1.214,0,.074,.061,.07,1 if A else 2,18)
 for y in [1.178,1.189]:
  loft([(-.066,y,0,.071,.07),(-.066,y+.008,0,.074,.072),(-.066,y+.012,0,.069,.068)],1,22,1)
 for j in range(14):
  t=tau*j/14
  x=-.066+.068*cos(t);z=.067*sin(t)
  oval(x,1.19,z,.007,.011,.007,4,7)
  if not A:rod([(x,1.2,z,.009),(x,1.236,z,.012),(x+.009*cos(t),1.275+.026*cos(7*t),z+.009*sin(t),.001)],1,7,2)
 if A:
  oval(-.068,1.272,0,.023,.022,.024,2)
  for j in range(10):
   t=j/9
   rod([(-.064,1.279,.018*cos(j),.009),(-.057-.05*t,1.36-.039*t,.021*cos(j),.011),(-.129-.044*t,1.391-.058*t,.018*sin(j),.014),(-.22,1.321-.07*t,.017*cos(j),.012),(-.27-.019*t,1.28-.03*t,.019*sin(j),.003)],1 if j%3==0 else 2,7,3)

def tack(A):
 b=0 if A else -.047
 for s in (-1,1):
  def strap(path,m=2,r=.0058):
   rod([(x,y+b,z*s*(1. if A or y<.756 else 1.35),r) for x,y,z in path],m,8,3)
  xm=.589 if A else .579;ym=.831 if A else .798
  eye=.927 if A else .897
  oval(.493,eye+b,s*(.063 if A else .077),.016,.011,.009,3)
  oval(.495,eye+.002+b,s*(.07 if A else .084),.005,.005,.005,1)
  strap([(.473,eye,.068),(.492,eye+.014,.069),(.51,eye+.006,.059)],1,.003)
  strap([(.395,.988,.006),(.389,.944,.062),(.422,.866,.076),(xm,ym,.051)],2,.011)
  strap([(.412,.99,.016),(.454,.956,.058),(.43,.866,.081),(xm,ym,.058)],1,.004)
  strap([(.543,.907,.005),(.552,.856,.049),(.58,ym-.01,.055),(.605,ym-.048,.017)],2,.009)
  strap([(.549,.907,.002),(.559,.856,.049),(.587,ym-.01,.055),(.612,ym-.048,.017)],1,.0032)
  for x,y,z in [(.423,.866,.077),(xm,ym,.058)]:
   oval(x,y+b,s*z,.021,.021,.008,1);oval(x,y+b,s*(z+.006),.011,.011,.005,4)
  # reins
  strap([(xm,ym,.061),(.412,.756,.105),(.26,.812,.132),(.14,.963,.063 if not A else -.056 if s>0 else .063)],2,.0054)
  strap([(xm,ym,.065),(.397,.726,.117),(.242,.788,.145),(.139,.958,.061 if not A else -.056 if s>0 else .061)],1,.0032)
  strap([(.076,.73,.065),(.107,.693,.157),(.254,.633,.158),(.309,.611,.078),(.324,.605,0)],2,.017)
  strap([(.076,.717,.065),(.107,.68,.157),(.254,.62,.158),(.309,.598,.078),(.324,.592,0)],1,.005)
  for j in range(6):
   x=.14+j*.024;y=.669-j*.01+b
   oval(x,y,s*.177,.008,.011,.008,1)
   oval(x,y-.022,s*.17,.006,.012,.006,1)
  # mane
  for i in range(18):
   t=i/17
   x=.39-.26*t;y=.991-.144*t**1.57;w=.069+.058*t
   rod([(x,y+b,.007*s,.013),(x-.019,y+.012+b,s*w*.62,.014),(x-.027,y-.049+b,s*w,.016),(x-.024-.006*sin(i),y-.108+b,s*w*1.18,.014),(x-.048,y-.148+b-.025*cos(.71*i),s*w*1.23,.001)],2 if i%4 else 1,6,2)
  # tail strands
  for i in range(8):
   v=.031*sin(i*.64);z=s*(i*.0056+.011)
   rod([(-.426,.683+b,.017*s,.009),(-.523,.64+b,z,.009),(-.576+v,.501+b,z,.013),(-.587+v,.392+b,z*1.4,.014),(-.622+v,.246+b,z*1.26,.011),(-.67+v,.179+b+.059*sin(i*.8),z,.001)],2 if i!=2 else 0,6,2)
  # saddle rosette
  for i in range(8):
   t=i*pi/4
   rod([(-.134,.621,.181*s,.006),(-.134+.021*cos(t),.621+.021*sin(t),.184*s,.009),(-.134+.048*cos(t),.621+.048*sin(t),.181*s,.001)],1,6)
  oval(-.134,.621,.185*s,.013,.013,.008,1)
  oval(.323,.601+b,.011*s,.024,.038,.029,1)

def vision(q,sz=652):
 A=np.zeros((sz,sz,3),np.uint8);A[:,:]=[63,52,39];p=q[:,:3]
 xy=p[:,:2]*[.59,-.59]*sz+np.array([.513,.91])*sz
 z=p[:,2].reshape(-1,3).mean(1);n=q[:,3:6].reshape(-1,3,3).mean(1)
 norm=abs(n[:,2])*.23+np.maximum(0,n@np.array([.52,.77,.41]))*.69+.19
 f=np.array([[60,143,214],[112,200,248],[33,61,106],[8,15,28],[30,37,43],[104,144,51],[140,140,131],[38,73,109]])
 c=np.minimum(norm[:,None]*f[q[::3,7].astype(int)],255).astype(int)
 xy=np.int32(xy.reshape(-1,3,2))
 for i in np.argsort(z):cv2.fillConvexPoly(A,xy[i],c[i].tolist())
 print(base64.b64encode(cv2.imencode('.jpg',A)[1]).decode())
horse();g=len(ge);rider(name=='arabian');q=np.vstack(ge[g:]);q[:,1]-=(0 if name=='arabian' else .046);Q=np.vstack([*ge[:g],q]);ge=[];tack(name=='arabian');Q=np.vstack([Q,*ge]);print(len(Q)//3,Q.min(0),Q.max(0))
outputs['vhorseA']=Q.astype('f')
name='friesian'
import numpy as np, cv2, base64, json, struct
def parse(path):
 a=open(path,'rb').read();print(len(a),a[:32])
 n=int.from_bytes(a[12:16],'little')
 j=json.loads(a[20:20+n])
 return j,a[n+28:]
j,b=parse('scene/components/Garthra-v8-'+name+'.glb')
def load(k):
 a=j['accessors'][k];v=j['bufferViews'][a['bufferView']];n={'VEC3':3,'VEC2':2,'SCALAR':1}[a['type']]
 r=np.frombuffer(b,{5126:'f',5123:'H',5125:'I'}[a['componentType']],a['count']*n,offset=v.get('byteOffset',0)+a.get('byteOffset',0))
 return r.reshape(-1,n) if n>1 else r
parts=[]
for mesh in j['meshes']:
 p=mesh['primitives'][0];a=p['attributes'];parts.append((load(a['POSITION']),load(a['NORMAL']),load(p['indices'])))

p,n,f=parts[0]
p=p[:,[2,1,0]]*[.69,.555,-.64]+[0,.5249 if name=='arabian' else .49,0]
n=n[:,[2,1,0]]*[1,1,-1]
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
def horse():
 A=name=='arabian'
 x,y,z=p.T
 if A:
  t=np.clip((.465-y)/.161,0,1)*np.clip((x-.047)/.069,0,1)*np.clip((z-.008)/.04,0,1)
  angle=np.clip((.284-y)/.121,0,1)*-1.64*t
  def pivot(a,b,theta):
   xx=x-a;yy=y-b
   x[:]=a+xx*np.cos(theta)-yy*np.sin(theta)
   y[:]=b+xx*np.sin(theta)+yy*np.cos(theta)
  pivot(.159,.221,angle);pivot(.183,.418,1.14*t)
  x[:]+=.092*np.clip((.35-y)/.35,0,1)*np.clip((-x-.09)/.1,0,1)*np.sign(z)*np.clip((x+.523)/.028,0,1)
 else:
  x[:]+=.075*np.clip((.36-y)/.36,0,1)*np.clip((x-.01)/.08,0,1)*np.sign(z)
 # area-weighted normal welding, incl. split UV seams
 idx=f.reshape(-1,3)
 nn=np.cross(p[idx[:,1]]-p[idx[:,0]],p[idx[:,2]]-p[idx[:,0]])
 _,l=np.unique(p.round(5),axis=0,return_inverse=True);l=l.reshape(-1)
 vn=np.zeros((int(l.max())+1,3));np.add.at(vn,l[f],np.repeat(nn,3,axis=0))
 out=norm(vn[l])
 m=np.zeros(len(idx));cent=p[idx].mean(1)
 m[cent[:,1]<.045]=4
 m[(cent[:,0]<-.048- .456)&(cent[:,1]<.641)]=2
 push(p[f],out[f],np.repeat(m,3))

def rider(A):
 # Saddle, panels and legs
 oval(-.075,.735,0,.182,.057,.158,4,14)
 for s in (-1,1):
  oval(-.076,.634,s*.14,.17,.108,.041,2,16)
  for u in [0,1]:
   pts=[]
   for t in np.linspace(0,pi,12):
    pts.append((-.076+(.174-.014*u)*cos(t),.64-(.114-.014*u)*sin(t),s*(.16+.016*u),.005))
   rod(pts,1,6,1)
  for i in range(9):
   x=-.212+i*.033
   oval(x,.53+.036*((x+.076)/.136)**2,s*.161,.008,.013,.008,1)
  rod([(-.099,.776,s*.039,.067),(-.026,.717,s*.122,.059),(.061,.636,s*.163,.047),(.065,.602,s*.184,.033)],4,14,3)
  rod([(.068,.627,s*.183,.034),(.046,.568,s*.192,.039),(.008,.488,s*.197,.024),(.002,.429,s*.192,.021)],2,12,3)
  oval(.026,.423,s*.191,.062,.026,.031,4,12)
  oval(.067,.633,s*.191,.041,.041,.023,1)
  for off in [-1,1]:line((.02,.693,s*.161),(.025+off*.043,.397,s*.208),.0049,1)
  line((-.024,.394,s*.201),(.071,.394,s*.201),.007,1)
  for i in range(6):
   x=.023-i*.028;h=.706+.021*sin(i*.54)
   rod([(x-.039,.809,s*.081,.016),(x,.726,s*.138,.018),(x+.017,h-.047,s*.161,.012)],0,8,1)
   oval(x+.016,h-.048,s*.166,.006,.008,.004,1,6)
 # torso tunic
 loft([(-.086,.73,0,.055,.094),(-.086,.795,0,.083,.085),(-.08,.872,0,.069,.072),(-.079,.956,0,.096,.118),(-.078,1.022,0,.092,.126),(-.074,1.067,0,.053,.082),(-.071,1.092,0,.036,.041)],0,20,3)
 for y,a,d in [(.837,.078,.087),(.862,.078,.082),(.88,.078,.082),(1.055,.075,.104),(1.071,.063,.088)]:
  loft([(-.08,y,0,a,d),(-.08,y+.007,0,a+.002,d+.002),(-.08,y+.009,0,a,d)],1,20,1)
 oval(.001,.854,0,.007,.025,.023,1)
 for s in [-1,1]:
  # cloaked upper sleeves
  rod([(-.082,1.016,s*.075,.047),(-.046,1.014,s*.137,.045),(.026,1.021,s*.157,.037) if A and s==1 else (-.008,.939,s*.162,.037)],2,12,3)
  for k in range(3):oval(-.048+k*.013,1.031-k*.017,s*(.126+.011*k),.062,.028,.059,1 if k==0 else 0,12)
  # both arms
  raised=A and s==1
  if raised:
   elbow=(.047,1.033,.171);wrist=(.193,1.133,.131)
  else:
   elbow=(-.005,.917,s*.159);wrist=(.127,.957,s*.065)
  ex,ey,ez=elbow;wx,wy,wz=wrist
  rod([(-.051,1.015,s*.127,.043),(ex,ey,ez,.035),((ex+wx)*.5,(ey+wy)*.5,(ez+wz)*.5,.029),(wx,wy,wz,.019)],0,12,3)
  rod([(*np.array(elbow)*.35+np.array(wrist)*.65,.028),(*np.array(elbow)*.1+np.array(wrist)*.9,.022)],2,10,1)
  oval(wx,wy,wz,.024,.024,.024,1)
  if raised:
   oval(wx+.021,wy+.014,wz,.032,.024,.015,0)
   for i in range(4):
    rod([(wx+.035,wy+.003+i*.007,wz,.0055),(wx+.063,wy+.01+i*.008,wz-.008,.005),(wx+.073-.001*(i-1)**2,wy+.01+i*.009,wz-.015,.003)],0,6)
   line((wx+.014,wy+.021,wz),(wx+.048,wy+.044,wz-.012),.0065)
  else:
   oval(.144,.965,wz,.023,.025,.022,0)
   for i in range(4):oval(.158,.951+.009*i,wz,.011,.006,.017,1,7)
   oval(.149,.98,wz-.015*s,.014,.008,.011,0,7)
  # brooch
  oval(-.012,1.022,s*.079,.012,.028,.028,1)
  oval(-.001,1.022,s*.079,.012,.017,.017,3)
 # cloak 
 for j in range(2):
  rows=[]
  for t in np.linspace(0,1,19):
   row=[]
   for u in np.linspace(-1,1,33):
    fl=(.009+.011*t)*cos(21*u+t*3)
    row.append((-.089-.471*t**1.3+u*u*.093-.011*j+fl,1.07-.294*t-.043*u*u-.045*sin(t*pi*1.6)+.034*u*t+.025*t*sin(3*u)+.008*j,(.126+.074*t)*u+.056*t*t+fl*.46))
   rows.append(row)
  rings(rows,2 if A else 4)
  if j==1:
   rod([(*p,.0062) for p in row],1,7,1)
   for t in [0,-1]:rod([(*row[t],.005) for row in rows],1,7,1)
 # face
 oval(-.07,1.082,0,.037,.078,.039,0,12)
 loft([(-.034,1.089,0,.024,.012),(-.054,1.101,0,.047,.042),(-.056,1.125,0,.055,.048),(-.063,1.159,0,.061,.054),(-.066,1.185,0,.061,.053),(-.068,1.22,0,.051,.052),(-.071,1.25,0,.004,.004)],0,20,3)
 rod([(-.006,1.172,0,.006),(.003,1.149,0,.008),(.01,1.137,0,.009),(.002,1.131,0,.007)],1)
 oval(-.0004,1.119,0,.004,.004,.017,2)
 for s in [-1,1]:
  oval(-.069,1.139,.053*s,.013,.021,.008)
  oval(-.005,1.151,.021*s,.004,.006,.013,2)
  oval(-.001,1.151,.021*s,.003,.004,.004,3)
  rod([(0,1.16,.008*s,.004),(-.005,1.165,.026*s,.005),(-.019,1.16,.038*s,.003)],1)
  for i in range(6):
   rod([(-.077-.008*i,1.166,.047*s,.014),(-.094-.009*i,1.118,.054*s,.017),(-.112-.012*i,1.077+s*.004,.068*s,.014),(-.104-.016*i,1.043,.074*s,.004)],2,7,2)
  if not A:
   for i in range(7):
    t=i/6
    rod([(-.064*t,1.11+.047*t,.045*t*s,.01),(-.04*t,1.073+.036*t,.036*t*s,.012),(.013-.06*t,1.024+.045*t,.024*t*s,.003)],2,7,2)
 # circlet and laurel
 oval(-.07,1.214,0,.074,.061,.07,1 if A else 2,18)
 for y in [1.178,1.189]:
  loft([(-.066,y,0,.071,.07),(-.066,y+.008,0,.074,.072),(-.066,y+.012,0,.069,.068)],1,22,1)
 for j in range(14):
  t=tau*j/14
  x=-.066+.068*cos(t);z=.067*sin(t)
  oval(x,1.19,z,.007,.011,.007,4,7)
  if not A:rod([(x,1.2,z,.009),(x,1.236,z,.012),(x+.009*cos(t),1.275+.026*cos(7*t),z+.009*sin(t),.001)],1,7,2)
 if A:
  oval(-.068,1.272,0,.023,.022,.024,2)
  for j in range(10):
   t=j/9
   rod([(-.064,1.279,.018*cos(j),.009),(-.057-.05*t,1.36-.039*t,.021*cos(j),.011),(-.129-.044*t,1.391-.058*t,.018*sin(j),.014),(-.22,1.321-.07*t,.017*cos(j),.012),(-.27-.019*t,1.28-.03*t,.019*sin(j),.003)],1 if j%3==0 else 2,7,3)

def tack(A):
 b=0 if A else -.047
 for s in (-1,1):
  def strap(path,m=2,r=.0058):
   rod([(x,y+b,z*s*(1. if A or y<.756 else 1.35),r) for x,y,z in path],m,8,3)
  xm=.589 if A else .579;ym=.831 if A else .798
  eye=.927 if A else .897
  oval(.493,eye+b,s*(.063 if A else .077),.016,.011,.009,3)
  oval(.495,eye+.002+b,s*(.07 if A else .084),.005,.005,.005,1)
  strap([(.473,eye,.068),(.492,eye+.014,.069),(.51,eye+.006,.059)],1,.003)
  strap([(.395,.988,.006),(.389,.944,.062),(.422,.866,.076),(xm,ym,.051)],2,.011)
  strap([(.412,.99,.016),(.454,.956,.058),(.43,.866,.081),(xm,ym,.058)],1,.004)
  strap([(.543,.907,.005),(.552,.856,.049),(.58,ym-.01,.055),(.605,ym-.048,.017)],2,.009)
  strap([(.549,.907,.002),(.559,.856,.049),(.587,ym-.01,.055),(.612,ym-.048,.017)],1,.0032)
  for x,y,z in [(.423,.866,.077),(xm,ym,.058)]:
   oval(x,y+b,s*z,.021,.021,.008,1);oval(x,y+b,s*(z+.006),.011,.011,.005,4)
  # reins
  strap([(xm,ym,.061),(.412,.756,.105),(.26,.812,.132),(.14,.963,.063 if not A else -.056 if s>0 else .063)],2,.0054)
  strap([(xm,ym,.065),(.397,.726,.117),(.242,.788,.145),(.139,.958,.061 if not A else -.056 if s>0 else .061)],1,.0032)
  strap([(.076,.73,.065),(.107,.693,.157),(.254,.633,.158),(.309,.611,.078),(.324,.605,0)],2,.017)
  strap([(.076,.717,.065),(.107,.68,.157),(.254,.62,.158),(.309,.598,.078),(.324,.592,0)],1,.005)
  for j in range(6):
   x=.14+j*.024;y=.669-j*.01+b
   oval(x,y,s*.177,.008,.011,.008,1)
   oval(x,y-.022,s*.17,.006,.012,.006,1)
  # mane
  for i in range(18):
   t=i/17
   x=.39-.26*t;y=.991-.144*t**1.57;w=.069+.058*t
   rod([(x,y+b,.007*s,.013),(x-.019,y+.012+b,s*w*.62,.014),(x-.027,y-.049+b,s*w,.016),(x-.024-.006*sin(i),y-.108+b,s*w*1.18,.014),(x-.048,y-.148+b-.025*cos(.71*i),s*w*1.23,.001)],2 if i%4 else 1,6,2)
  # tail strands
  for i in range(8):
   v=.031*sin(i*.64);z=s*(i*.0056+.011)
   rod([(-.426,.683+b,.017*s,.009),(-.523,.64+b,z,.009),(-.576+v,.501+b,z,.013),(-.587+v,.392+b,z*1.4,.014),(-.622+v,.246+b,z*1.26,.011),(-.67+v,.179+b+.059*sin(i*.8),z,.001)],2 if i!=2 else 0,6,2)
  # saddle rosette
  for i in range(8):
   t=i*pi/4
   rod([(-.134,.621,.181*s,.006),(-.134+.021*cos(t),.621+.021*sin(t),.184*s,.009),(-.134+.048*cos(t),.621+.048*sin(t),.181*s,.001)],1,6)
  oval(-.134,.621,.185*s,.013,.013,.008,1)
  oval(.323,.601+b,.011*s,.024,.038,.029,1)

def vision(q,sz=652):
 A=np.zeros((sz,sz,3),np.uint8);A[:,:]=[63,52,39];p=q[:,:3]
 xy=p[:,:2]*[.59,-.59]*sz+np.array([.513,.91])*sz
 z=p[:,2].reshape(-1,3).mean(1);n=q[:,3:6].reshape(-1,3,3).mean(1)
 norm=abs(n[:,2])*.23+np.maximum(0,n@np.array([.52,.77,.41]))*.69+.19
 f=np.array([[60,143,214],[112,200,248],[33,61,106],[8,15,28],[30,37,43],[104,144,51],[140,140,131],[38,73,109]])
 c=np.minimum(norm[:,None]*f[q[::3,7].astype(int)],255).astype(int)
 xy=np.int32(xy.reshape(-1,3,2))
 for i in np.argsort(z):cv2.fillConvexPoly(A,xy[i],c[i].tolist())
 print(base64.b64encode(cv2.imencode('.jpg',A)[1]).decode())
horse();g=len(ge);rider(name=='arabian');q=np.vstack(ge[g:]);q[:,1]-=(0 if name=='arabian' else .046);Q=np.vstack([*ge[:g],q]);ge=[];tack(name=='arabian');Q=np.vstack([Q,*ge]);print(len(Q)//3,Q.min(0),Q.max(0))
outputs['vhorseB']=Q.astype('f')
with open('build/scene/Garthra-v8-statues.npz','wb') as stream:np.savez(stream,**outputs)
for k,t in outputs.items(): print(k,t.shape,np.isfinite(t).all(),np.sum(np.linalg.norm(t[:,3:6],axis=1)<.7))