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
vocal=np.load('build/music/Garthra-v10-hymns.npy')

# isolate concert hall transients while keeping the continuous overtones
for t0,t1 in [(15.98,16.61),(38.19,38.9)]:
 a=int((t0-.66)*R);b=int((t1+.66)*R)
 for ch in [0,1]:
  x=vocal[ch,a:b];win=np.hanning(4096);hop=512
  mat=np.lib.stride_tricks.sliding_window_view(x,4096)[::hop]
  spec=np.fft.rfft(mat*win);amps=np.abs(spec)
  ti=(np.arange(len(amps))*hop+2048+a)/R
  pre=(ti<t0-.022)&(ti>t0-.42)
  post=(ti>t1+.022)&(ti<t1+.42)
  lo=np.percentile(amps[pre],59,axis=0)
  hi=np.percentile(amps[post],59,axis=0)
  target=np.maximum(lo,hi)*1.17
  freq=np.arange(len(target))*R/4096
  keep=np.minimum(1.,target/(amps+.000001))**.863
  keep*=1.-.72*ramp((freq-1550)/1250)
  gain=ramp((ti-t0+.06)/.14)*ramp((t1+.06-ti)/.15)
  m=np.fft.irfft(spec*(keep-1.)*gain[:,None])*win/2.999
  for j,q in enumerate(m):x[j*hop:j*hop+4096]+=q

t=np.arange(L)/R
def ride(points):return np.interp(t,*zip(*points)).astype('f')
def equalize(x,bands,cut=37,w=1.):
 for j in range(2):x[j]=filt(x[j],lambda f: np.minimum(1.,(f/cut)**2.41)*(1.+sum(db*np.exp(-((f-mid)/a)**2) for mid,a,db in bands)))
 return x*w
def savepart(name,x):np.save("build/music/Garthra-v11-"+name+"-room.npy",x)
# keep natural female entries, give the lower choir space in the processional
cho=cathedral(vocal,.225,5.57)
cho=equalize(cho,[(175,126,.11),(525,220,-.127),(2290,1200,.061)],72)
savepart('cho',cho)
