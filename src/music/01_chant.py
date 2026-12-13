import numpy as np, math, glob, os, io, base64, soundfile as sf,time
rng=np.random.default_rng(91072);U=rng.uniform
R=44100
T=180
L=R*T
vocal=np.zeros((2,L),'f');orch=np.zeros_like(vocal);amb=np.zeros_like(vocal)
def put(buf,x,t,g,p):
 i=int(t*R);a=max(0,-i);b=min(L-i,len(x))
 if a>=b:return
 for channel,w in enumerate([(1-p)**.5,(1+p)**.5]):buf[channel,i+a:i+b]+=x[a:b]*(g*w)
def norm(x):return x/(np.sqrt(np.mean(x*x))+.00000001)
def hz(n):return 440*2**((n-69)/12)
def ramp(u):
 s=np.clip(u,0,1)
 return s*s*(3.-2*s)
def filt(x,f):
 n=len(x);return np.fft.irfft(np.fft.rfft(x)*f(np.fft.rfftfreq(n,1/R)),n)
def air(d,h=4500,b=1900):
 return norm(filt(rng.normal(0,1,int(d*R)),lambda f:np.exp(-((f-h)/b)**2)*np.minimum(f/500,1)))

def cathedral(X,wet=.34,rt=4.9):
 # decorrelated early reflections and diffuse tails
 a=X.shape[1]
 out=X.copy()
 for j in range(2):
  N=int(R*rt*1.12)
  t=np.arange(N)/R
  h=filt(rng.normal(0.,1.,N)*np.exp(-6.91*t/rt),lambda f:np.minimum(1.,(f/156)**1.7)/np.sqrt(1+(f/5100)**3.4))
  h*=ramp((t-.036)/.075)
  h/=np.linalg.norm(h)
  for dt in [.034,.054,.075,.109,.163,.197]:h[int((dt+U(-.005,.005))*R)]+=U(-.37,.37)
  n=2**int(np.ceil(np.log2(N+a)))
  out[j]+=wet*np.fft.irfft(np.fft.rfft(X[j]*.67+X[1-j]*.33,n)*np.fft.rfft(h,n),n)[:a].astype('f')
 return out
import subprocess as sp
def repair(x,s,width=.014,blend=1.):
 # preserve a running choir tone through a non-musical transient
 i=int(R*s);L=int(width*R)
 q=int(.072*R);start=i-L-q;end=i+L+q
 w=np.hanning(2*(q+L))
 for ch in range(2):
  a=x[ch];z=a[start:end]
  Z=np.fft.rfft(z*w);A=np.fft.rfft(a[start-q:end-q]*w);B=np.fft.rfft(a[start+q:end+q]*w)
  amp=np.minimum(abs(Z),.48*(abs(A)+abs(B))) 
  y=np.fft.irfft(Z*(amp/(1e-6+abs(Z))),len(z))
  g=ramp((q*.71+L-abs(np.arange(len(w))-(q+L)))/(.71*q))*blend
  a[start:end]=z*(1-g)+g*y/np.maximum(.34,w)
def take(name,offset,duration,transpose,fadein,fadeout,level):
 a,sr=sf.read('audio/choir/Garthra-v10-'+name+'.ogg',frames=int(R*duration),dtype='float32',always_2d=True)
 x=a.T.copy()
 if name=='sanctus':
  for c,d in [(5.726,.044),(12.533,.024),(13.05,.033),(15.24,.032),(20.136,.052)]:
   i=int(R*c);n=int(d*R);h=int(.023*R)
   se=x[:,i-n-h:i+n+h]
   u=se.mean(0)
   v=np.r_[u[:h],u[-h:]]
   shifts=np.r_[np.arange(-int(.34*R),-2*n-2*h),np.arange(2*n+2*h,int(.34*R))]
   J=np.r_[np.arange(0,h,6),np.arange(len(u)-h,len(u),6)]
   hist=x.mean(0)[i-n-h+shifts[:,None]+J[None,:]]
   delta=shifts[np.argmin(((hist-u[J])**2).mean(1))]
   mix=ramp(np.minimum(np.arange(len(u)),np.arange(len(u))[::-1])/h)
   se[:]=se*(1-mix)+mix*x[:,i-n-h+delta:i+n+h+delta]
  for sec in [12.87,13.04,34.74,35.05,35.18,35.31]:repair(x,sec,.034,.74)
  for ch in [0,1]:
   # Dampen intermittent mechanical clicks and audience noise outside the tonal spectrum
   y=x[ch];win=np.hanning(2048)
   out=np.zeros_like(y);hop=512
   A=np.lib.stride_tricks.sliding_window_view(y,2048)[::hop]
   M=np.fft.rfft(A*win)
   ab=np.abs(M)
   segments=np.array_split(ab,30)
   floor=np.percentile(ab,9,axis=0)
   weights=1.-.67/(1.+(ab/(.0005+2.15*floor))**2)
   for at in [5.725,8.98,12.52,12.82,13.21,20.135,34.95,35.1,35.3]:
    center=int(at*R/hop)-2
    n=3 if at in [5.725,20.135] else 10
    near=ab[center-2*n-7:center+2*n+7]
    cap=np.percentile(near,36,axis=0)*1.34
    sel=slice(center-n,center+n+1)
    weights[sel]*=np.minimum(1,cap/(ab[sel]+1e-6))**(.86 if n==3 else .51)
   frames=np.fft.irfft(M*weights)*win/1.4993
   for j,v in enumerate(frames):out[j*hop:j*hop+2048]+=v
   x[ch]=out
 if name=='pascha':x[:,:int(.52*R)]=0
 if name=='amen':repair(x,39.144,.026,.74)
 ratio=2**(transpose/12.)
 if abs(transpose)>.002:
  raw=sp.check_output(['ffmpeg','-v','error','-f','f32le','-ar',str(int(R*ratio)),'-ac','2','-i','-','-af','aresample=44100:filter_size=64','-f','f32le','-'],input=x.T.astype('f').tobytes())
  x=np.frombuffer(raw,'f').reshape(-1,2).T.copy()
 t=np.arange(x.shape[1])/R
 env=ramp(t/fadein)*ramp((t[-1]-t)/fadeout)
 mix=x.mean(0)
 x=mix[None,:]+(x-mix[None,:])*dict(sanctus=1.22,pascha=.78,amen=.83)[name]
 for ch in [0,1]:
  def shape(f):
   hp=np.minimum(1.,(f/(155 if name=='sanctus' else 70))**2.62)
   return hp*(1.-.141*np.exp(-((f-460)/240)**2)+.14*np.exp(-((f-2910)/1320)**2))/(1+(f/11200)**6)**.5
  x[ch]=filt(x[ch],shape)
 x=x/np.std(x)*level
 # soft phrase levelling
 n=x.shape[1]//4410
 e=(np.mean(x[:,:n*4410].reshape(2,n,4410)**2,(0,2)))**.5
 rms=np.interp(t,np.arange(n)*.1,np.convolve(e,np.hanning(23)/11,'same'))
 x*=env*(.55+.45*rms/level)**(-.675)
 i=round(offset*R);vocal[:,i:i+x.shape[1]]+=x[:,:L-i]
 print(name,offset,t[-1]+offset,np.max(abs(x)),np.std(x))
take('sanctus',.64,39.67,-.55,.27,3.8,.421)
take('pascha',46.58,40.71,.17,1.48,2.37,.459)
take('amen',89.45,89.56,.0,.092,1.36,.565)
np.save('build/music/Garthra-v10-hymns.npy',vocal)
