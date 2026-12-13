import numpy as np,math,os
from math import sin,cos,pi,tau
import random
import collections
Y=np.array([0.,1.,0.]);X=np.array([1.,0.,0.]);Z=np.array([0.,0.,1.])
def polar(r,a,h=0.):return np.array([cos(a)*r,h,sin(a)*r])
def unit(v):return v/(np.linalg.norm(v)+1e-12)
def frame(v):
 v=unit(v);b=unit(np.cross(v,X if abs(v[0])<.87 else Z));a=np.cross(b,v)
 return a,b,v
def vertex(p,n,uv):return np.array([*p,*n,*uv])
def face(a,b,c,m):
 tri= [a,b,c] if np.dot(np.cross(b[:3]-a[:3],c[:3]-a[:3]),a[3:6]+b[3:6]+c[3:6])>0 else [a,c,b]
 if globals().get('surface'):
  # tangent projections on deformed lobe faces
  ctr=(a[:3]+b[:3]+c[:3])/3.
  ax=unit((b[:3]-a[:3]) if abs(b[1]-a[1])<abs(c[1]-a[1]) else c[:3]-a[:3])
  up=unit(np.cross(ax,np.cross(b[:3]-a[:3],c[:3]-a[:3])))
  cen,du,V0,V1=surface
  verts=np.asarray(tri)
  U=(verts[:,:3]-ctr)@ax
  V=(verts[:,:3]-ctr)@up
  U=(U-U.min())/max(.055,np.ptp(U));V=(V-V.min())/max(.039,np.ptp(V))
  verts[:,6]=cen+du*(2*U-1)
  verts[:,7]=V0+(V1-V0)*V
  tri=verts
 mats[m].extend(tri)
def skin(grid,m,loop=True):
 for row,nxt in zip(grid,grid[1:]):
  for j in range(len(row) if loop else len(row)-1):
   k=(j+1)%len(row)
   a,b,c,d=row[j],row[k],nxt[k],nxt[j]
   if np.any(a[:3]!=b[:3]):face(a,b,d,m)
   if np.any(c[:3]!=d[:3]):face(b,c,d,m)
def stem(path,widths,rays,skip=False):
 if skip and not near:return
 if not near and len(path)>3:
  path=[path[0],path[len(path)//2],path[-1]];widths=[widths[0],widths[len(widths)//2],widths[-1]]
 frames=[]
 for i,(p,r) in enumerate(zip(path,widths)):
  line=path[min(len(path)-1,i+1)]-path[max(0,i-1)]
  A,B,W=frame(line)
  if i>0:B=unit(np.cross(W,oldA));A=np.cross(B,W)
  oldA=A
  ring=[]
  for j in range(rays):
   a=tau*j/rays+.09*i
   k=1+.11*cos(4*a+i*.37)+.068*sin(3*a-.7*i)
   n=A*cos(a)+B*sin(a)
   taper=(widths[max(0,i-1)]-widths[min(len(path)-1,i+1)])/(np.linalg.norm(line)+1e-6)
   ring.append(vertex(p+n*r*k,unit(n+W*taper),(j/rays,i/len(path))))
  frames.append(ring)
 skin(frames,1)
def cluster(o,axis,a,b,h,m,high=True,n0=7,rings=4,angle=0.):
 n=n0 if near else 5
 rows=rings if near else (3 if high else 2)
 A,B,W=frame(axis)
 A,B=cos(angle)*A+sin(angle)*B,cos(angle)*B-sin(angle)*A
 p0=lush.random()*tau
 c,u,v0,v1={50:(.488,.057,.156,.602),51:(.51,.119,.542,.806),52:(.423,.245,.781,.909),53:(.507,.174,.294,.739)}[m]
 if m==52:v0+=lush.uniform(.00,.03)
 if m==51:c+=lush.uniform(-.03,.04)
 grid=[]
 for i in range(rows+1):
  f=i/rows;z=-cos(f*pi);r=sin(f*pi);ring=[]
  for j in range(n):
   th=tau*(j+((i%2)*.37))/n
   rip=1+.123*cos(3*th+z*2+p0)+.092*sin(5*th-3*z+p0)
   if i==0 or i==rows:r=0;th=0
   off=(A*a*cos(th)+B*b*sin(th))*r*rip+W*(h*(z+.094*r*cos(2*th-p0)))
   N=unit(A*cos(th)*r/a+B*sin(th)*r/b+W*z/h)
   vec=unit(off+Y*.22*h)
   normal=unit(.55*N+.45*vec+Y*.25)
   uv=(c+u*r*cos(th*1.999+p0), v0+(v1-v0)*(.5+z*.5))
   ring.append(vertex(o+off,normal,uv))
  grid.append(ring)
 global surface
 surface=(c,u,v0,v1)
 skin(grid,m)
 surface=None
def spray(base,dir,span,l,m,twist=0.,head=None):
 # bent 3D terminal shoot
 A,B,W=frame(dir)
 A,B=A*cos(twist)+B*sin(twist),B*cos(twist)-A*sin(twist)
 grid=[]
 uv={50:(.352,.643,.334,.892),51:(.071,.705,.59,.997),52:(.073,.85,.73,.993),53:(.075,.925,.401,.997),77:(0.,1.,0.,1.),78:(0.,1.,0.,1.),79:(0.,1.,0.,1.),80:(0.,1.,0.,1.)}[m]
 for i in ([0,.51,1] if near else [0.,1.]):
  ring=[]
  for j in ([-1,0,1] if near else [-1,1]):
   tip=base+W*l*i+A*j*span*.5+B*(l*.147*sin(i*pi)+.073*l*j*j)
   N=unit(W*.63+B*.44+A*.55*j+Y*.42)
   if head is not None:N=unit(N*.25+unit(tip-head)+Y*.28)
   u0,u1,v0,v1=uv
   u=u0+(u1-u0)*(j*.5+.5)
   v=v0+(v1-v0)*(1-i if m in (79,80) else i)
   ring.append(vertex(tip,N,(u,v)))
  grid.append(ring)
 skin(grid,m,False)
def roots(r):
 for j in range(5):
  t=tau*j/5+.25*cos(3*j)
  stem([Y*.088,polar(r*1.1,t,.031),polar(1.72*r,t+.13,-.011)],[r*.46,r*.39,r*.072],5,True)
def bough(P,T,r):
 d=T-P
 t=math.atan2(d[2],d[0])
 hor=polar(np.linalg.norm(d[[0,2]]),t)
 bend=polar(r*2.6,t+pi*.46)
 path=[P,P+.3*d+bend-.052*Y,P+.64*d+.36*bend+hor*.048-.048*Y,T]
 stem(path,[r,r*.813,r*.61,r*.21],6 if near else 3)
 return path[2]
def cypress():
 roots(.022)
 def center(y):return np.array([.012*sin(y*6.)*y,y,.005*sin(y*5.)+y*y*.015])
 stem([center(y) for y in [-.012,.03,.16,.41,.71,.93]],[.028,.023,.018,.013,.009,.002],8 if near else 4)
 # taper, branching out in whorls
 r0=[.035,.075,.094,.092,.083,.071,.061,.049,.039,.026,.014,.0025]
 F=[];N=13 if near else 8
 for i,r in enumerate(r0):
  t=.082+i*.084;ring=[]
  for j in range(N):
   a=tau*j/N+.20*i
   b=polar(r*(1+.081*sin(4*a+1.55*i)+.06*cos(3*a+.36*i)),a)
   p=center(t)+.83*b
   ring.append(vertex(p,unit(polar(1.,a,.052*i-.08)),(.486+.062*sin(2*a),.139+.454*i/11)))
  F.append(ring)
 skin(F,50)
 for k in range(10):
  for j in range(5):
   a=tau*(j+.135*k+.071*g.uniform(-1,1))/5
   y=.105+k*.075+g.uniform(-.018,.018)
   r=r0[k+1]
   p=center(y)+polar(.8*r,a)
   tip=p+polar(.104*r,a,.095+.018*cos(k))
   if not near and j%2:continue
   stem([center(y-.039),p,tip],[.005,.003,.0008],4,True)
   if near or (j==0 or j==2 and k%2==0):cluster(p+.033*Y,tip-p,r*.425,r*.404,.079,50,False,5,3,a)
   for i in range(5 if near else 2):
    d=a+tau*i/5+.31
    tilt=polar(.40*r,d,.122)
    spray(p-.036*Y,tilt,r*.524,.137+g.uniform(-.025,.025),50,d,center(y))
 cluster(center(.884),Y,.032,.031,.127,50,True,7,4)
 for j in range(5):
  a=tau*j/5
  spray(center(.757),polar(.004,a,.296),.023,.203,50,a)
def olive():
 roots(.066)
 trunk=[Y*(-.018),Y*.036,polar(.026,.94,.136),polar(.014,.38,.259),polar(.062,-.32,.366),polar(.081,.32,.525)]
 stem(trunk,[.074,.063,.049,.055,.034,.019],12 if near else 5)
 for j in range(5):
  a=j*tau/5
  stem([trunk[k]+polar(r,a+.29*k) for k,r in enumerate([.049,.053,.045,.038,.023])],[.021,.016,.01,.013,.008],5,True)
 for j in range(8):
  a=2.396*j+g.uniform(-.2,.2)
  tier=[.526,.563,.58,.652,.646,.764,.767,.814][j]
  width=[.34,.347,.327,.273,.246,.176,.19,.091][j]
  p=trunk[2 if j==0 else 3 if j<4 else 4 if j<7 else 5]
  t=polar(width,a,tier)
  e=bough(p,t,.033 if j<4 else .028)
  for k in [-1,1]:
   leaf=t+polar(.121,a+1.41*k,g.uniform(-.045,.061))
   stem([e,e+.41*(leaf-e)-.027*Y,leaf],[.012,.008,.003],4 if near else 3,True)
   if not near:leaf=t+polar(.09,a+1.41*k,.01)
   cluster(leaf,Y+polar(.57,a+1.84*k),.154 if near else .171,.143 if near else .157,.15,51,k==1,7,4,1.39*k)
   for b in range(15 if near else 6):
    b0=b*2.4+a
    q=(b+.5)/(15 if near else 6)
    dr=polar(.128*sin(pi*q)**.56,b0,.283*(q-.36))
    spray(leaf+dr*.64-Y*.049,dr+Y*.084,.187+lush.uniform(-.063,.043),.146+lush.uniform(-.034,.041),77 if b%5 else 78,b0,leaf)
   if near:
    thin=leaf+.027*polar(1,a+k,-.31)
    stem([e,e*.36+.64*thin+polar(.055,a-2.*k,-.016),thin],[.011,.005,.001],4,True)
    small=leaf+polar(.113,a+1.12*k,.073*math.cos(a+k))
    cluster(small,Y,.07,.083,.094,51,False,5,3)
def pine():
 roots(.038)
 trunk=[Y*(-.01),Y*.027,polar(.009,.52,.23),polar(.018,.93,.457),polar(.02,2.24,.605),polar(.011,2.34,.764),Y*.912]
 stem(trunk,[.054,.042,.031,.026,.023,.014,.011],10 if near else 5)
 for j in range(14):
  a=2.39996*j+g.uniform(-.19,.19)
  h=.621+.021*j+.032*sin(j*3.2)
  w=.363-(j/14)**1.33*.344+.031*cos(3*j)
  p=trunk[3 if j<4 else 4 if j<9 else 5]
  t=polar(w,a,h)
  e=bough(p,t,.023 if j<5 else .016)
  cluster(t,Y+polar(.26,a),.176 if near else .219,.19,.093 if near else .109,52,j>7,8,4,a)
  for k in [-1,1]:
   leaf=t+polar(.126,a+k*1.38,-.023+.041*sin(a+1.6*k))
   stem([e,e*.59+leaf*.41-Y*.028,leaf],[.011,.007,.002],4,True)
   if near:cluster(leaf,Y+polar(.4,a),.117,.127,.056,52,False,5,3)
   for j1 in range(11 if near else 3):
    th=j1*2.4+a
    dr=polar(.094,th,g.uniform(-.036,.032))
    spray(leaf+dr*.68-Y*.04,dr+Y*.084,.16,.12+lush.random()*.052,52 if j1%3==1 else 77,th,leaf)
def bloom():
 roots(.035)
 for j in range(17):
  a=2.4*j+g.uniform(-.2,.2)
  k=j/16
  y=.32+.512*k+.057*cos(4*j)
  w=.362-.35*k**3
  target=polar(w,a,y)
  p=polar(.04,a,.003)
  L=[p,p+.24*(target-p)+polar(.039,a,.006),.36*p+.64*target+polar(.021,a),target]
  stem(L,[.015,.009,.007,.0021],5 if near else 3)
  cluster(target,Y+polar(.36,a),.18,.162,.172,53,j%2,6,4,a)
  for b in range(15 if near else 3):
   angle=b*2.3989+a
   q=(b+.5)/(15 if near else 3)
   dr=polar(.161*sin(pi*q)**.53,angle,.295*(q-.57))
   spray(target+dr*.637-.042*Y,dr+Y*.119,.185,.162+lush.random()*.068,53 if b%4 else 77,angle,target)
  dr=polar(.158,a,.056)
  for b in range(6 if near else 1):
   angle=a+b*1.98
   dr=polar((.174 if near else .13),angle,.11)
   f=target+dr+.044*Y
   spray(f,polar(.069,angle,-.195),.269,(.28 if near else .216),80 if j%3>0 else 79,angle,target)
def model(name,build,detail,variant=0):
 global g,lush,near,mats
 g=random.Random(738+variant*97);lush=random.Random(2633)
 near=detail=='H';mats=collections.defaultdict(list)
 build()
 maxY=max(np.amax(np.asarray(v)[:,1]) for v in mats.values())
 count=0
 for mat,v in mats.items():
  arr=np.asarray(v,'f');arr[:,:3]/=maxY
  if name=="bloom":arr[:,[0,2]]*=.86
  if name=="cypress":arr[:,[0,2]]*=.916
  out[name+'_'+detail+'_'+str(mat)]=arr
  count+=len(v)//3
 print(name,detail,count,np.ptp(np.concatenate([np.asarray(q) for q in mats.values()])[:,:3],0)/maxY)
out={}
for name,fun in [('cypress',cypress),('olive',olive),('pine',pine),('bloom',bloom)]:
 for detail in 'HM':model(name,fun,detail)

for key,a in out.items():
 assert np.isfinite(a).all() and a.shape[1]==8 and len(a)%3==0
 assert np.abs(np.linalg.norm(a[:,3:6],axis=1)-1).max()<1.e-5
 assert a[:,6:].min()>-.0001 and a[:,6:].max()<1.0001
for n in ('cypress','olive','pine','bloom'):
 p=np.concatenate([v for k,v in out.items() if k.startswith(n+'_H')])
 print(n,np.round(np.ptp(p[:,:3],0),3))
print(list(out))
with open('build/scene/Garthra-v8-trees.npz','wb') as f:np.savez(f,**out)
