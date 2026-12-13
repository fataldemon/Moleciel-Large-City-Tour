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
# single sampled notes
S={}
for path in sorted(glob.glob("audio/samples/Garthra-v9-*.wav")):
 name=os.path.basename(path).removeprefix('Garthra-v9-')[:-4]
 k=name.split('_')[0]
 if k.startswith('Timpani'):k='tim'
 pitch={'VlnEns':[57,69,72,62,76,66,79],'susvib':[57,36,60,50,43,67],'MOHorn':[46,57,60,50,74,53],'LDFlute':[69,81,84,84,76],'KSHarp':[45,69,48,72,62,55,79],'tim':[46.9,49.4],'susp':[60,60]}
 if k not in pitch:continue
 S.setdefault(k,[])
 n=pitch[k][len(S[k])]
 a,sr=sf.read(path,dtype="float32")
 if a.ndim==2:a=a.mean(1)
 idx=max(0,np.argmax(abs(a)>np.max(abs(a))*.037)-int(.012*sr))
 a=a[idx:]
 a=a/(.0001+np.sqrt(np.mean(a[:sr]**2)))
 S[k].append((n,a,sr))
def inst(k,t,n,d,g,pan=0.,st=.14,rel=.27):
 if g<.001:return
 sam=S[k]
 pn,a,r=min(sam,key=lambda w:abs(n-w[0])) if k!='susp' else sam[int(n)]
 u=np.arange(int(R*(d+rel)))/R
 ratio=1. if k=='susp' else 2**((n-pn+U(-.022,.022))/12.)
 x=np.interp(u*(ratio*r),np.arange(len(a)),a,right=0.)
 bend=.837+.182*np.sin(3.14*u/d)
 x*=ramp(u/st)*ramp((d+rel-u)/rel)*bend
 put(orch,x,t+U(-.015,.012),g,pan+U(-.059,.059))
def bell(t,n,g):
 u=np.arange(int(R*8))/R
 y=0
 for ratio,weight,tau in [(.5,.37,2.32),(1,.94,3.38),(1.189,.231,1.98),(1.502,.19,1.91),(2,.56,1.06),(2.676,.119,.893),(3.141,.17,.65),(4.14,.185,.62),(5.342,.04,.35)]:
  f=hz(n)*ratio
  y+=weight*np.cos(2*np.pi*u*f)*np.exp(-u/tau)*(.89+.13*np.sin(u*5.12))
 y*=ramp(u/.009)*ramp((8-u)/1.25)
 put(orch,y,t,g,-.355);put(orch,y,t+.023,g*.64,.54)
def pedal(t,n,d,g):
 u=np.arange(int(R*(d+.9)))/R
 p=u*hz(n)*6.283185
 a=sum(np.sin(p*j+U(0,6.28))*w for j,w in [(1,.8),(2,.48),(3,.16),(4,.06),(5,.035),(6,.051)])
 a*=ramp(u/.18)*ramp((d+.86-u)/1.14)
 put(orch,a,t,g,.02)
def harp(t,n,g,pan=-.48):inst('KSHarp',t,n,2.07,g,pan,.003,.981)
def strings(t,n,d,g):inst("VlnEns" if n>=61 else "susvib",t-.093,n,d+.069,g,-.382 if n>=61 else .318,.164,.394)
def horn(t,n,d,g):inst('MOHorn',t-.034,n,d,g,.32,.096,.291)
def flute(t,n,d,g):inst('LDFlute',t-.047,n,d,g,-.115,.107,.213)
def drum(t,n,g):inst('tim',t,n,1.29,g,.19,.005,.575)

import re
# chamber section sample pairs; set pitch according to the SFZ instrument map
bank={}
for f in sorted(glob.glob('audio/samples/Garthra-v11-*.wav')):
 name=os.path.basename(f).removeprefix('Garthra-v11-')[:-4]
 if name in ('crown','test'):continue
 a,s=sf.read(f,always_2d=True,dtype='float32');a=a.mean(1)
 if name.startswith('bdrum'):
  if 'long1' in name: continue
  tag=name[6:];note=60
 else:
  tok=re.search(r'_([A-G])([0-9])_',name)
  note=24+12*int(tok[2])+dict(C=0,D=2,E=4,F=5,G=7,A=9,B=11)[tok[1]]
  tag=name[:tok.start()]
 idx=max(0,int(np.argmax(abs(a)>.039*max(abs(a))))-int(.005*s))
 a=a[idx:]
 if len(a)<2000:continue
 # local short-time RMS of individual sounds
 mx=np.mean(a[:len(a)//1500*1500].reshape(-1,1500)**2,axis=1)
 x=a/max(.0001,np.sqrt(np.max(np.convolve(mx,np.ones(3)/3,'same'))))
 bank.setdefault(tag,{}).setdefault(note,[]).append((x,s))
extra=np.zeros((2,L),'f')
beats=np.zeros_like(extra)
lead=np.zeros_like(extra)
count={}
def shot(k,t,n,d,g,pan,attack=.005,decay=.19,detune=.06,out=extra):
 if g<.0001:return
 base=min(bank[k],key=lambda i:abs(i-n))
 pairs=bank[k][base]
 i=count.get((k,base),0)
 a,s=pairs[i%len(pairs)]
 count[k,base]=i+1
 v=2**((n-base+U(-detune,detune))/12)*s
 u=np.arange(min(int(R*(d+decay)),int(R*len(a)/v)))/R
 x=np.interp(u*v,np.arange(len(a)),a)
 x*=ramp(u/attack)*ramp((d+decay-u)/decay)
 put(out,x,t+U(-.009,.009),g,pan+U(-.071,.071))
def brass(t,n,d,g,solo=False):
 if d<=.52:
  shot("tenortbn_stac",t-.023,n,d,g*.772,.23,.018,.16,.04,lead)
 else:
  shot("tenortbn_sus",t-.048,n,d,g,.183,min(.146,d*.168),.372,.032,lead)
 if not solo:
  horn(t,n,d*.97,g*.564)
def upper(t,n,d,g):
 inst('VlnEns',t-.129,n,d+.106,g,-.474,.243,.36)
def brasslow(t,n,d,g):
 shot("Tuba3_sus",t-.051,n,d,g,.152,min(.136,d*.2),.27,.036,lead)
def hit(t,g=1.,b=0,tone=1.):
 name=['fff_1','fff_2','ff_1','muted_ff_1','f_1'][b]
 shot(name,t,60+12*math.log2(tone),1.63,g*.82,.003,.004,1.175,.64,beats)
 if b in [0,1,2]:
  shot('muted_ff_1',t+.013,67.6,.69,g*.29,-.211,.003,.775,.97,beats)
  u=np.arange(int(R*1.8))/R
  low=np.sin(6.283*(41.*tone*u+3.58*(1.-np.exp(-u*19.))))*np.exp(-3.7*u)*ramp(u/.015)
  put(beats,low,t+.008,g*.797,.017)
def crash(t,g):
 inst('susp',t,0,1.585,g*.034,.482,.004,1.645)
def rise(t,g=1.):
 inst('susp',t-4.02,1,4.16,g*.0147,-.41,.41,.563)
 shot("roll_short_1",t-2.83,60.,2.792,.18*g,.068,.76,.201,.09,beats)
def swell(t,g):rise(t,g);crash(t,g)
def rumble(t,n,d,g):
 u=np.arange(int(R*(d+.8)))/R
 a=np.sin(hz(n)*u*6.283185)+.216*np.sin(hz(n)*u*12.56637+.09)
 put(beats,a*ramp(u/.141)*ramp((d+.766-u)/1.03),t,g,0.)
print('bank',','.join(bank))


def key(t):
 return np.interp(t,[0,9,16,27,40,49,64,82,90,117,135,159,174],[.26,.147,.079,-.064,-.168,.01,-.074,-.045,-.105,-.09,-.122,-.145,-.16])
def base(t,n,d,g,fifth=0.,air=0.,fade=.23,tail=.385):
 q=n+key(t)
 inst('susvib',t-.08,q,d+.08,g,.125,min(d*.383,fade),tail)
 if fifth:inst('susvib',t-.096,q+7,d+.044,g*fifth,-.29,min(d*.44,fade*1.16),tail)
 if air:inst('VlnEns',t+.023,q+24 if n>36 else q+31,d*.952,g*air,-.46,.381,.536)
def low(t,n,d,g):
 x=n+key(t)
 inst('MOHorn',t-.065,x+12,d,g*.63,.26,.161,.375)
 shot('Tuba3_sus',t-.013,x,d,g,.076,.18,.334,.022,lead)
def chime(t,n,g):
 harp(t,n+key(t),g*(1.73 if t>50 else 1.07),-.358)
def bow(t,n,g,s=.16):
 shot('spic',t-.018,n+key(t),s,g,-.213,.009,.183,.025)
def bass(t,n,g,s=.187):
 shot('BKCtbss_Spic',t-.012,n+key(t),s,g,.217,.013,.224,.023)
def pair(t,n,g):
 bass(t,n,g*.73,.243);bow(t+.01,n+12,g,.213)
# The unaccompanied opening. A held fifth, one soft toll and a first outbreath.
base(3.98,41,2.13,.056,.45,fade=.85)
base(6.6,37,1.03,.068,.30)
base(7.86,41,1.73,.091,.51)
base(9.83,34,1.19,.085,.53)
base(11.28,37,2.21,.129,.53,.23,.55)
hit(12.67,.47,1,.88)
low(12.67,37,.762,.099)
base(13.93,41,1.982,.124,.466)
base(16.1,34,.90,.113,.46)
base(17.14,41,1.77,.105,.46)
base(19.0,37,1.9,.149,.499,.22)
base(20.99,44,2.28,.119,.49)
base(23.54,39,1.09,.10,.48)
base(24.82,34,1.92,.083,.29)
base(27.12,41,1.19,.077,.36)
base(28.55,34,1.83,.094,.34)
base(30.82,41,2.275,.116,.44)
base(33.49,34,1.232,.083,.32)
base(35.25,41,2.41,.117,.41)
base(37.97,34,1.61,.121,.487)
# short 8-second interlude along the fields; a single cantus on horn
for t,n,d,g in [(39.87,41,2.06,.147),(42.13,37,1.91,.135),(44.25,44,1.80,.122),(46.32,39,1.99,.135)]:base(t,n,d,g,.493,.30,.31)
for t,n,d,g in [(40.16,53,1.27,.087),(41.68,60,1.21,.102),(43.1,61,.97,.109),(44.25,60,1.80,.092),(46.29,58,1.69,.081)]:
 inst('MOHorn',t-.096,n+key(t),d,g,.231,.29,.416)
for t,n,g in [(40.15,53,.079),(41.22,60,.084),(42.22,61,.065),(43.28,65,.067),(44.32,63,.084),(45.4,60,.043),(46.34,58,.065),(47.33,51,.054)]:chime(t,n,g)
# Antiphon, open spaces around the unison
for t,n,d,g in [(49.,39,3.91,.071),(54.66,39,1.24,.082),(56.21,41,.93,.089),(57.28,44,2.09,.121),(59.89,39,2.53,.107),(62.78,44,1.64,.129),(64.71,41,1.18,.089),(66.14,39,.65,.06),(67.85,34,3.31,.085),(71.48,44,1.29,.086),(73.08,41,1.84,.073),(75.12,39,.432,.049),(76.82,39,2.72,.085),(80.08,41,2.42,.103),(82.88,39,2.21,.095)]:
 base(t,n,d,g,.387,fade=.444)
for t,n,g in [(52.11,63,.044),(57.41,63,.056),(60.44,58,.052),(62.77,63,.063),(64.66,65,.051),(66.32,63,.044),(67.88,58,.051),(69.64,65,.043),(71.47,63,.058),(73.11,60,.037),(74.86,58,.04),(76.87,58,.046),(78.14,63,.043),(80.,65,.045),(81.54,60,.031)]:chime(t,n,g)
hit(60.29,.313,4,1.14)
bell(62.82,63+key(63),.041)
# Bowed response. The gallop emerges from the pulse of the choral bars.
for bar,(n,g) in enumerate([(39,.118),(39,.155),(32,.202),(31,.238)]):
 t=84.81+bar*1.003
 pair(t,n,g)
 bow(t+.332,n+7,g*.61)
 bow(t+.667,n+12,g*.79)
 if bar==2:hit(t,.227,2,.993)
base(85.86,39,.87,.134,.473)
base(86.81,32,.87,.175,.533)
base(87.78,31,.713,.189,.634)
low(87.81,31,.711,.124)
# Amen. Unaccompanied entrance and the bass line of the choir in thirds of a beat
for t,n,d,g in [(91.31,43,1.,.068),(92.42,41,.8,.065),(93.42,43,1.54,.076),(95.19,36,.73,.066),(96.17,44,.83,.06),(97.08,41,.63,.068),(98.13,43,1.309,.126)]:base(t,n,d,g,.21,fade=.29)
for j,n in enumerate([36,36,38,34,39,32,34,36,34,36,34,38,39,34,36,31]):
 t=99.54+.953*j
 g=.143 if j%4==0 else .106
 pair(t,n,g*1.21)
 if j<8:bow(t+.639,n+7,.073)
 if j%4==0:hit(t,.253 if j==0 else .181,2 if j==0 else 3,.912)
 base(t,n,.732,.091 if j%2==0 else .067,.34,tail=.245)
for t,n,d,g in [(114.95,32,1.79,.122),(117.13,41,1.65,.103),(118.98,34,.725,.149),(119.9,39,1.01,.128),(121.04,36,.71,.114),(121.87,41,.974,.114),(123.12,34,1.27,.097),(124.76,39,.89,.062)]:
 base(t,n,d,g,.44)
# The second vocal exchange stands alone at the upper gate
for t,n,d,g in [(127.42,39,.704,.04),(128.33,41,.723,.041),(129.33,34,.735,.044),(130.19,43,.804,.042),(131.24,36,1.718,.057),(133.14,32,.703,.05),(134.01,39,.702,.046),(134.96,41,.698,.053),(135.879,36,2.77,.093),(138.87,31,1.58,.106),(140.84,36,.75,.129),(141.89,31,.69,.122),(142.81,36,.78,.138),(143.83,41,.735,.105),(144.956,39,.76,.103),(145.95,36,.678,.113),(146.81,31,.71,.077)]:
 base(t,n,d,g,.339,fade=.261)
# Sunlight. Let the choir's consonants set the time, instruments answer only in the gaps.
for j,t in enumerate([148.5,150.41,152.27,157.85,159.70,161.59]):
 amp=[.129,.161,.219,.154,.19,.253][j]
 pair(t,31,amp*.74);pair(t+.324,36,amp)
 base(t+.316,36,.85 if j%3<2 else .493,amp*.782,.568,.237,.116)
 if j%3==2:
  hit(t+.323,.365 if j<3 else .427,1,.953)
  low(t+.326,36,.574,amp*1.15)
for t,n,d in [(153.53,32,.583),(154.21,31,.50),(154.86,36,.486),(155.46,31,.532),(156.115,36,.623),(162.9,32,.493),(163.58,31,.524),(164.2,36,.544),(164.87,31,.487),(165.54,36,.394),(166.17,31,.426),(166.88,36,.387)]:
 base(t,n,d,.159 if t<160 else .177,.64,fade=.13,tail=.197)
 if t>160:bow(t,n+12,.135)
# Final unison breath followed by a long two-chord cadence
for t,n,d,g in [(168.55,31,3.578,.211),(172.38,36,4.981,.271)]:
 base(t,n,d,g,.711,.309,fade=.452,tail=.55)
 low(t,n,d-.11,g*.817)
 inst('VlnEns',t+.173,n+36+key(t),d-.181,g*.368,-.462,.524,.615)
 hit(t,g*1.927,0 if n==36 else 1,.88)
 drum(t+.036,n+12+key(t),g*.394)
inst('VlnEns',172.645,75.822,4.623,.061,.25,.852,.64)
bell(172.4,59.825,.046)

for t,n,d,g in [(12.62,37,1.04,.118),(17.11,41,1.76,.115),(20.97,44,2.02,.087),(60.35,39,2.15,.074),(62.86,44,1.34,.083),(99.59,36,1.53,.079),(103.42,39,.677,.095),(114.9,32,1.63,.072),(119.88,39,.91,.127),(135.94,36,2.53,.096),(138.9,31,1.61,.117),(140.85,36,.722,.11),(142.8,36,.689,.09),(145.92,36,.583,.082)]:
 low(t,n,d,g)
for t,n,g in [(99.53,36,.328),(119.93,39,.25),(135.97,36,.295),(140.82,36,.28)]:
 hit(t,g,2,.85)
for t in (148.50,150.41,152.27,157.85,159.70,161.59):
 g=.118 if t<157 else .144
 inst("MOHorn",t-.022,42.86,.214,g*.59,.309,.051,.136)
 inst("MOHorn",t+.286,47.848,.589,g,.309,.067,.189)
 if t in (148.50,157.85):hit(t+.318,.229,4,.91)
for t in [153.47,162.83]:
 for i,n in enumerate((44,43,48,43,48)):
  inst("MOHorn",t+i*.643,n-.15,.496,.089 if t<160 else .119,.34,.122,.16)
full=orch+extra+lead+beats
print('section RMS',np.round(full.reshape(2,18,-1).std(axis=(0,2)),3))
room=cathedral(full,.279,3.32)
for j in range(2):
 room[j]=filt(room[j],lambda f:np.minimum(1,(f/27)**2.8)*(1.-.27*np.exp(-((f-2350)/1550)**2.)-.125*np.exp(-((f-346)/180)**2.)))
np.save("build/music/Garthra-v12-noon.npy",room)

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


def take(k):return np.load("build/music/Garthra-v11-"+k+"-room.npy")
t=np.arange(L)/R
def ride(points):return np.interp(t,*zip(*points)).astype("f")
v=take('cho')
o=np.load("build/music/Garthra-v12-noon.npy")
v*=ride([(0,1.17),(5,1.08),(14,.978),(26,.86),(37,.954),(41,1.03),(48,1.18),(51,1.094),(57,.928),(66,.91),(74,.857),(84,.993),(89.5,.93),(98,.94),(105,.87),(118,.925),(126,.888),(133,1.02),(141,.98),(151,.955),(157,1.036),(165,.989),(167,1.05),(172,1.065),(180,1.)])
o*=ride([(0,1.12),(8,1.07),(17,1.04),(25,1.15),(40,1.),(50,1.11),(57,1.13),(70,1.16),(83,1.),(86,1.),(88,1.),(95,1.09),(100,1.35),(106,1.29),(114,1.13),(124,1.),(132,1.),(136,1.13),(142,1.28),(147,1.22),(152,1.34),(161,1.39),(166,1.27),(167.42,1.02),(168.56,1.08),(172,1.16),(179,1.)])
o*=ride([(0,1.02),(7,1.),(10,.85),(13,.787),(17,.735),(23,.755),(31,.783),(37,.821),(40,1.066),(42,1.39),(47,1.21),(48.92,.562),(52,.685),(59,.972),(64,.798),(73,.76),(81,.903),(84,1.035),(85,1.395),(87,1.65),(88.2,1.397),(89.3,.658),(92,.725),(96,.923),(99.4,1.28),(105,1.34),(111,1.07),(118,.974),(124,.914),(127,.753),(133,.77),(135,1.03),(138,1.091),(143,1.115),(148,1.309),(152,1.476),(155,1.46),(158,1.23),(164,1.394),(166.3,1.202),(167.65,.788),(168.4,.38),(172.17,.358),(172.76,.317),(177.2,.326),(179,0.)])
music=v+o
e=np.mean(music.reshape(2,-1,2205)**2,(0,2))
def follow(a,k):return np.interp(t,np.arange(len(a))*.05,np.convolve(a,np.hanning(k)*2/(k-1),'same'))**.5
r=.27*follow(e,12)+.73*follow(e,53)
dynamics=ride([(0,.71),(4,.79),(11,.901),(13,1.02),(21,.967),(26,.911),(37,.848),(42,.858),(48,.788),(54,.828),(61,.947),(67,.834),(76,.84),(81,.796),(86,.914),(89,.929),(95,.96),(101,1.03),(113,.905),(118,.99),(126,.89),(133,.834),(136,.93),(141,1.02),(147,.945),(149,1.012),(159,1.065),(166,1.075),(168,.966),(170,1.078),(172.48,1.117),(175,1.077),(179,.864)])
y=music*.174*dynamics*(.186+.724*r)**(-.666)
y=.909*np.tanh(y/.909)*ramp(t/.343)*ramp((179.988-t)/1.77)
print('rms',np.round(np.std(y.reshape(2,18,-1),axis=(0,2)),3),np.max(abs(y)))
sf.write("build/music/Garthra-v12-noon.wav",y.T,R,subtype='PCM_24')