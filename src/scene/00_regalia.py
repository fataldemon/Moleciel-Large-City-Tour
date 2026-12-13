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

# 0 satin gilding,1 polish raised,2 aged bronze,3 sapphire,4 white gold,5 oxblood gold
def feather(a,b,d,e,w,z,m=0,kind=0):
 a,b,d,e=[np.array(q,float) for q in (a,b,d,e)]
 def point(t,u):
  s=1-t;v=np.abs(u)
  P=s**3*a+3*s*s*t*b+3*s*t*t*d+t**3*e
  T=norm(3*s*s*(b-a)+6*s*t*(d-b)+3*t*t*(e-d))
  N=np.array([-T[1],T[0]])
  taper=.03+sin(pi*(.017+.981*t))**(.52 if kind==0 else .68)*(1.13-.23*t)
  W=w*taper*(1+.13*u)
  pp=P+W*u*N
  h=z-.07*sin(t*5.5)-.08*t+w*.126*u
  h-=W*(.126+.32*(1-v)**1.52+.095*(1-v**5))
  return np.array([pp[0],pp[1],h])
 def back(t,u):
  a=point(t,u);v=abs(u)
  a[2]+=.041+w*(1.-v**3)*.57*max(.0,sin(pi*t))**.54
  return a
 uu=[1.,.9,.73,.43,.16,.046,0,-.046,-.16,-.43,-.73,-.9,-1.]
 axis=np.linspace(0.,1.,25 if kind<2 else 14)
 rings([([point(t,u) for u in uu]+[back(t,u) for u in [-1.,-.46,0,.46,1.]])[::-1] for t in axis],m)
 rod([(*point(t,0),w*(.09*(1.-t)+.011)) for t in axis[:-1]],1,7,1)
 for s in (-1,1):
  if kind!=2:rod([(*point(t,s*.944),w*.021+(.013 if kind==0 else .004)) for t in axis[1:-1]],1,5,1)
  for i,t in enumerate(np.linspace(.26,.844,(12,6,3)[kind])):
   pts=[]
   for v in [.089,.35,.74,.902]:
    u=v*s
    dt=(.09*v+.045*v*v)*(1.14-.36*t)
    p=point(t+dt,u)
    p[2]-=.003
    pts.append((*p,.018*(1.03-.65*v)*(1. if kind<2 else .83)))
   rod(pts,2 if i%2==0 else 1,4,1)
def decor():
 # coverts and primary feathers
 tips=[(18,17.9),(15.55,17.65),(13.2,17.49),(10.95,17.05),(8.75,16.52),(6.62,15.85),(4.79,14.74),(3.23,13.42),(1.65,11.36)]
 for j,(x,y) in enumerate(tips):
  t=j/8;S=1.-t
  feather((3.2+.29*S,4.11+.48*t),(5.2+6.83*S-.426*j,5.19+2.77*t),(x-1.99*S-.74,y-3.+.24*t),(x,y),1.02-.28*t,-.08-.042*j,0)
 # lower fan of long trailing tails
 for j,(x,y) in enumerate([(16.76,13.21),(15.29,10.94),(13.74,8.88),(12.27,7.26),(10.27,5.87),(8.24,4.72)]):
  t=j/5
  feather((3.6,4.0),(5.22,5.19),(x-2.8,y-3.42+3.28*t),(x,y),.87-.27*t,-.17-.056*j,0,1)
 for j,(x,y) in enumerate([(13.86,12.93),(12.02,13.11),(10.42,13.062),(8.64,12.83),(6.82,12.45),(5.30,11.89),(3.91,11.03),(2.6,9.99),(1.53,8.83)]):
  t=j/8
  feather((3.41,4.46),(8.15-7.4*t,6.76),(x-1.5+1.45*t,y-3.),(x,y),.75-.23*t,-.635-.034*j,4,1)
 # gold mantle
 for j,(x,y) in enumerate([(11.05,9.80),(9.48,9.99),(7.98,10.43),(6.48,10.16),(5.04,9.76),(3.74,9.28),(2.51,8.47),(1.78,7.64)]):
  t=j/7
  feather((3.55,4.37),(5.84-4.2*t,6.38),(x-1.18+1.18*t,y-1.89),(x,y),.718-.17*t,-1.02-.04*j,0,2)

decor()
cx,cy=3.41,4.14
# mount and chased double rim
oval(cx,cy,-.56,1.87,1.84,1.13,2,32)
oval(cx,cy,-1.623,1.888,2.064,.394,0,28)
def cord(x,y,z,w,h,r,m,N=41):
 rod([(x+w*cos(t),y+h*sin(t),z,r) for t in np.linspace(0,tau,N)],m,8,1)
for r,z,e,mat in [(1.83,-1.76,.146,1),(1.61,-1.92,.071,2),(1.4,-1.99,.102,4),(1.216,-2.026,.107,1),(1.022,-2.17,.115,2),(.966,-2.21,.066,1)]:
 cord(cx,cy,z,r,r*1.098,e,mat)
for i in range(28):
 a=tau*i/28
 oval(cx+1.595*cos(a),cy+1.758*sin(a),-1.97,.095,.107,.098,4,8)
oval(cx,cy,-2.16,1.,1.168,.81,3,28)
# jewel crown prongs
for j in range(8):
 a=tau*j/8
 x,y=cx+cos(a)*1.07,cy+sin(a)*1.20
 rod([(cx+1.35*cos(a),cy+1.49*sin(a),-2,.088),(x,y,-2.2,.13),(cx+.845*cos(a),cy+.98*sin(a),-2.50,.062)],1,8,3)
# fan crown
for j in range(-3,4):
 a=j*.41
 x,y=sin(a),cos(a)
 w=1.1 if j==0 else .85-.094*abs(j)
 u,v=cx+x*1.82,cy+y*2.0
 feather((u,v),(u+x*.9,v+y*.88),(u+x*1.55*w,v+y*1.75*w),(u+2.43*x*w,v+2.69*y*w),.382,-1.71,4 if j%2 else 1,2)
 oval(u+.51*x,v+.51*y,-1.916,.157,.181,.146,3,10)
 cord(u+.51*x,v+.51*y,-1.91,.181,.209,.035,1,13)
# foliage scrolls
for s in [-1,1]:
 def vine(spots,z=-1.71,m=1):rod([(cx+s*xx,cy+yy,z,r) for xx,yy,r in spots],m,9,4)
 vine([(1.35,-1.57,.139),(2.05,-1.,.136),(2.64,.16,.114),(2.56,.87,.112),(2.115,1.04,.094),(1.925,.739,.07),(2.17,.529,.099)])
 vine([(1.04,-1.77,.092),(1.68,-1.64,.061),(2.44,-1.16,.073),(2.74,-.57,.058),(2.55,-.32,.079)])
 vine([(.12,-2.01,.10),(.745,-2.33,.09),(1.204,-2.305,.074),(1.351,-2.025,.067),(1.03,-1.906,.045)])
 for j in range(3):
  u,v=cx+s*(2.23+.143*j),cy-.72+.279*j
  feather((u,v),(u+.335*s,v-.028),(u+.6*s,v+.17),(u+.735*s,v+.421),.146,-1.687,1 if j%2 else 0,2)
 # chains
 for j in range(2):
  x=cx+s*(1.09+j*1.07)
  y=cy-2.274+j*1.21
  for k in range(4):
   oval(x,y-k*.154,-1.764,.073,.091,.083,1,8)
  oval(x,y-.766,-1.762,.129,.279,.134,4,12)
  cord(x,y-.76,-1.757,.153,.298,.034,1,17)
# central hanging pearl
cord(cx,1.988,-1.756,.295,.32,.097,1,18)
for y,w,m in [(1.625,.239,1),(1.463,.175,4),(1.301,.165,1)]:
 oval(cx,y,-1.756,w,.169,w,m)
loft([(cx,.029,-1.762,.01,.01),(cx,.22,-1.762,.314,.329),(cx,.497,-1.762,.33,.343),(cx,1.21,-1.762,.1,.106)],3,20,3)
cord(cx,.677,-1.784,.359,.626,.051,1,25)
# arabesque and anthemion
vine=lambda r,m=1:rod([(x,y,-1.401,v) for x,y,v in r],m,8,4)
vine([(4.75,2.57,.145),(5.82,3.28,.171),(6.84,3.9,.161),(8.23,4.34,.14),(9.22,5.49,.112),(8.99,6.14,.097),(8.47,6.18,.08),(8.24,5.72,.076),(8.63,5.58,.118)])
vine([(7.43,4.08,.13),(8.135,3.67,.095),(9.246,3.976,.078),(9.452,4.322,.102)])
for j in range(5):
 u=6.291+j*.573;v=3.65+j*.32
 feather((u,v),(u+.38,v+.245),(u+.127,v+1.07),(u+.88,v+1.63),.206,-1.383,4 if j%2 else 0,2)

for j in range(4):
 a=tau*j/4+.401
 t=1.83+(.11 if j%2 else 0)
 u,v=cx+t*cos(a),cy+t*1.102*sin(a)
 oval(u,v,-1.864,.080,.098,.077,4,8)
for j in range(4):
 x=8.95+.423*j;y=3.827+.253*j
 feather((x,y),(x+.41,y+.233),(x+.62,y+.213),(x+1.43,y+.83+.317*j),.205,-1.416,0 if j%2 else 1,2)
vine([(9.2,4.05,.079),(10.16,4.437,.064),(10.91,4.85,.051),(10.68,5.074,.074)])

q=np.vstack(ge).astype('f')
# compress depth to improve wall fit
q[:,2]=q[:,2]*.846-.485
q[:,5]/=.846
q[:,3:6]=norm(q[:,3:6])
q[:,0]*=.994
print(q.shape,q.min(0),q.max(0),np.sum(np.linalg.norm(q[:,3:6],axis=1)<.99))
out={}
for k,key in enumerate(['vfeather','vchase','vpatina','vsapphire','velectrum']):
 out[key]=q[q[:,7]==k]
 print(key,len(out[key])//3,np.all(np.isfinite(out[key])))
with open('build/scene/Garthra-v9-regalia.npz','wb') as r:np.savez(r,**out)
