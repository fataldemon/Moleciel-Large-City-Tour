import numpy as np,collections
from math import sin,cos,tau,pi
Y=np.array([0.,1.,0.]); X=np.array([1.,0.,0.])
unit=lambda a:a/(np.linalg.norm(a)+1.e-16)
def polar(r,t,y):return np.array([r*cos(t),y,r*sin(t)])
def clump(R,poles,damp=.61):
 # Each body made of capped rings, with coherent winding and per-vertex normals
 m=len(R[0]);n=len(R)
 pts=np.vstack((poles[0],np.vstack(R),poles[1]))
 I=np.arange(1,m*n+1).reshape(n,m)
 J=np.roll(I,-1,axis=1)
 F=[(0,I[0,j],J[0,j]) for j in range(m)]+[(len(pts)-1,J[-1,j],I[-1,j]) for j in range(m)]
 for i in range(n-1):
  for j in range(m):
   a,b,c,d=I[i,j],J[i,j],I[i+1,j],J[i+1,j]
   F+=([(a,c,b),(b,c,d)] if (i+j)%2 else [(a,c,d),(a,d,b)])
 F=np.array(F)
 def face_normals():
  a,b,c=pts[F].transpose(1,0,2)
  return np.cross(b-a,c-a)
 fn=face_normals()
 if (fn*pts[F[:,0]]).sum()<0:F=F[:,::-1];fn=-fn
 ns=np.zeros_like(pts)
 for i in range(3):np.add.at(ns,F[:,i],fn/np.maximum(1.e-7,np.linalg.norm(fn,axis=1)[:,None]**damp))
 ns/=np.linalg.norm(ns,axis=1)[:,None]
 return pts,ns,F
def branch(start,end,r0,r1,m=4):
 # closed frustum with low-cost end caps
 W=unit(end-start);A=unit(np.cross(X,W));B=unit(np.cross(A,W))
 pts=np.vstack([[base+r*(A*cos(a*tau/m)+B*sin(a*tau/m)) for a in range(m)] for base,r in ((start,r0),(end,r1))])
 F=[]
 for j in range(m):
  k=(j+1)%m
  F+=[(j,m+j,k),(k,m+j,m+k)]
 for j in range(1,m-1):F+=[(0,j,j+1),(m,m+j+1,m+j)]
 F=np.asarray(F)
 a,b,c=pts[F].transpose(1,0,2)
 if (np.cross(b-a,c-a)*a).sum()<0:F=F[:,::-1]
 ns=np.vstack([[unit(A*cos(a*tau/m)+B*sin(a*tau/m)+W*(r0-r1)/np.linalg.norm(end-start)) for a in range(m)]]*2)
 return np.column_stack([pts,ns,np.array([[.5+.4*cos(a*tau/m),.1+.8*y]for y in range(2) for a in range(m)])])[F].reshape(-1,8)
def surface(i,rs,centers,radii):
 name=['cypress','olive','pine','bloom'][i]
 N=[7,10,10,10][i]
 freq=[3,4,5,4][i]
 ring=[]
 for k,(h,r) in enumerate(zip(centers,radii)):
  R=[]
  for j in range(N):
   a=tau*(j+.13*sin(1.2*k)+.092*cos(2*j))/N
   fr=.73*cos(freq*a+.27*k)+.42*sin(3*a+i*.517)+.29*sin(2*a+1.85*k)
   ri=r*(1+fr*[.107,.174,.168,.174][i])
   y=h+fr*[.019,.052,.034,.061][i]+.01*sin(3*j+k)
   p=polar(ri,a,y)
   p[0]+=.019*sin(3*h+i)
   p[2]=p[2]*(1+.046*sin(k))+.014*cos(6*h+.7*i)
   if i==2:p[1]+=.042*p[0]
   R.append(p)
  ring.append(R)
 p,ns,F=clump(ring,[polar(0,0,rs),polar(.018,.4,1.)])
 vn=unit(Y)
 ns=ns+Y*.164
 ns=ns/np.linalg.norm(ns,axis=1)[:,None]
 # density-preserving tangent UV ranges measured on the V2 four-crown atlas
 uv=np.array([[.488,.412,.049,.178],[.575,.735,.106,.094],[.485,.825,.119,.043],[.488,.53,.103,.09]])[i]
 tex=[]
 for j,f in enumerate(F):
  a,b,c=p[f]
  e1=unit(b-a);e2=unit(np.cross(unit(np.cross(b-a,c-a)),e1))
  axes=np.stack([e1,e2],1)
  q=p[f]@axes
  q=2.*(q-q.min(0))/np.maximum(.016,np.ptp(q,0))-1.
  uv2=uv[:2]+uv[2:]*q*(.92+.064*cos(j+4))
  tex.append(np.column_stack([p[f],ns[f],uv2]))
 out[name+'_L_'+str(i+50)]=np.vstack(tex).astype('f')
 if i==0:trunk=branch(Y*(-.023),Y*.494,.031,.012,5)
 elif i==1:
  base=polar(.019,.77,.319)
  trunk=np.vstack([branch(-.028*Y,base,.061,.043,5)]+[branch(base-.06*Y,polar(.301,t,.542),.033,.018,3) for t in (.15,2.17,4.12)])
 elif i==2:
  base=polar(.022,.31,.575)
  trunk=np.vstack([branch(-.019*Y,base,.043,.024,5)]+[branch(base-.137*Y,polar(.324,t,.692),.019,.009,3) for t in (.22,2.42,4.64)])
 else:
  trunk=np.vstack([branch(polar(.014,t,-.02),polar(.16,t,.294),.029,.018,3) for t in (.71,2.666,4.892)])
 out[name+'_L_1']=trunk.astype('f')
out={}
surface(0,.071,[.14,.25,.44,.637,.81,.91],[.068,.094,.104,.083,.053,.031])
surface(1,.404,[.442,.527,.635,.799,.912],[.257,.449,.514,.396,.218])
surface(2,.608,[.648,.711,.813,.91],[.412,.531,.43,.255])
surface(3,.097,[.216,.387,.625,.793,.892],[.25,.411,.482,.401,.234])
for k,a in out.items():
 print(k,len(a)//3,a[:,:3].min(0).round(3),a[:,:3].max(0).round(3))
 facets=a[:,:3].reshape(-1,3,3)
 points,idx=np.unique(a[:,:3],axis=0,return_inverse=True)
 idx=idx.reshape(-1,3)
 pairs=collections.Counter(zip(idx.ravel(),np.roll(idx,-1,axis=1).ravel()))
 assert all(v==1 and pairs[b,a0]==1 for (a0,b),v in pairs.items())
 assert np.isfinite(a).all()
 assert np.linalg.norm(np.cross(facets[:,1]-facets[:,0],facets[:,2]-facets[:,0]),axis=1).min()>1.e-7
 assert np.abs(np.linalg.norm(a[:,3:6],axis=1)-1).max()<1.e-5

with open('build/scene/Garthra-v9-groves.npz','wb') as f:np.savez(f,**out)
with np.load('build/scene/Garthra-v9-groves.npz') as f:
 for k in out:
  assert np.array_equal(out[k],f[k])
print("triangles",7080*100+6537*140+3108*120+4597*124, "extra",7080*100+6537*140+3108*120+4597*124-42644*2)
