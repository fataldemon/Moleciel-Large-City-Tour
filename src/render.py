import ctypes as c, numpy as np, math, os, time, random, subprocess as sp, glob, sys, base64
from math import sin,cos,pi,sqrt,atan2
from PIL import Image
U=c.windll.user32; G=c.windll.gdi32; L=c.windll.opengl32
P=c.c_void_p; I=c.c_int; F=c.c_float; S=c.c_char_p
def api(fn,r,*a):
 fn.argtypes=a;fn.restype=r;return fn
hw=api(U.CreateWindowExW,P,I,c.c_wchar_p,c.c_wchar_p,I,I,I,I,I,P,P,P,P)(0,'STATIC','Offscreen',0x80000000,0,0,16,16,None,None,None,None)
dc=api(U.GetDC,P,P)(hw)
pf=(c.c_ubyte*40)(40,0,1,0,36,0,0,0,0,32)
pf[23]=24
ind=api(G.ChoosePixelFormat,I,P,P)(dc,pf)
assert api(G.SetPixelFormat,I,P,I,P)(dc,ind,pf)
rc=api(L.wglCreateContext,P,P)(dc)
assert api(L.wglMakeCurrent,I,P,P)(dc,rc)
def gl(s,r,*a):
 try:return api(getattr(L,'gl'+s),r,*a)
 except AttributeError:
  f=api(L.wglGetProcAddress,P,S)(('gl'+s).encode());assert f,s
  return c.WINFUNCTYPE(r,*a)(f)
print(gl('GetString',S,I)(7937),flush=True)

import cv2
rng=np.random.default_rng(31)
with np.load(sys.argv[1]) as g:objs={k[1:]:(g[k],g['i'+k[1:]]) for k in g.files if k[0]=='v'}
m13=objs["b"][1]
m13[33228:33238:2,4]+=.117
m13[23646,0]+=.146
m13[23805,4]-=.122
for kind in ['b','c']:
 v,i=objs[kind]
 _,sel=np.unique(i,axis=0,return_index=True)
 objs[kind]=v,i[np.sort(sel)]


vert="""#version 450
layout(location=0)in vec3 p;
layout(location=1)in vec3 n;
layout(location=2)in vec2 uv;
layout(location=3)in mat3 m;
layout(location=6)in vec3 pos;
layout(location=7)in vec4 color;
uniform mat4 vp,ls;
uniform float clockt;
out vec3 P,N,C,shadow,local;
flat out vec3 scale;
out vec2 U;
flat out int id;
void main(){
 scale=vec3(length(m[0]),length(m[1]),length(m[2]));P=m*p+pos;N=normalize(m*(n/vec3(dot(m[0],m[0]),dot(m[1],m[1]),dot(m[2],m[2]))));
 local=p;
 
 C=color.rgb;U=uv;id=int(color.a);int role=id;
 bool social=(id>=88&&id<=93)||id==95||id==96;
 if(social)id=60;
 if(id==60){
 float seed=pos.x*184.+pos.z*13.,dir=sign(m[0][0]);
 float speed=1.35+.174*sin(floor(abs(pos.x))+.35*dir);
 float z0=pos.z<0.?-162.:32.;
 float track=pos.z<0.?177.:311.;
 float z=pos.z+dir*speed*(clockt-(pos.z<0.?60.:77.));
 if(pos.z>700.){speed=.841+.032*sin(seed);z=pos.z+speed*(clamp(clockt,111.,130.)-125.);}
 if(z< -186.)z=-186.+(-186.-z);float phase=clockt*speed*4.55+seed;
 vec3 q=p;
 if(uv.x>0.){
  float side=uv.x==1.||uv.x==3.?1.:-1.;
  bool leg=uv.x<2.5;
  float hinge=leg?.87:1.30;
  float a=side*sin(phase)*(leg?.399:-.378);
  if(leg&&q.y<.46){
   float bend=.49*max(0.,side*cos(phase));
   q.y-=.46;q.yz=mat2(cos(bend),sin(bend),-sin(bend),cos(bend))*q.yz;q.y+=.46;
  }
  q.y-=hinge;
  q.yz=mat2(cos(a),sin(a),-sin(a),cos(a))*q.yz;
  q.y+=hinge;
  if(leg)q.y+=max(0.,side*cos(phase))*.044;
  N=normalize(m*vec3(n.x,mat2(cos(a),sin(a),-sin(a),cos(a))*n.yz));
 }
 if(uv.x==0.){
  if(q.y<.94){float hem=(.94-q.y);q.z+=hem*(q.x*.28*sin(phase)+.071*sin(2.*phase));q.y+=.021*hem*cos(phase*2.+q.x*7.);}
  if(q.y>1.447){float look=.23*sin(seed+clockt*.86);q.xz=mat2(cos(look),sin(look),-sin(look),cos(look))*q.xz;}
 }
 q.y+=.024*cos(2.*phase)-.014;
 P=m*q+vec3(pos.x+.055*sin(clockt*.7+seed)+.021*sin(phase),pos.y,z);
 if(pos.z>700.){
 float zz=clamp((z-761.)/.805,0.,95.);
 P.x+=.84*sin(seed)+1.3*sin(pos.z*.36);P.z+=.33*sin(seed*.3);P.y+=.21*sin(seed*.3);P.y+=360.35+.51*mix(zz,floor(zz+.5),.35)+.048;
 }
  if(social){
 q=p;
 z=pos.z;
 float tick=clockt*(1.31+.22*sin(seed))+seed;
 float greet=.5+.5*sin(tick*1.48);
 float nod=sin(tick*1.24);
 float pulse=.5+.5*cos(tick*.683);
 float yaw=.26*sin(tick*.88);
 if(uv.x==3.||uv.x==4.){
  bool raised=uv.x==3.;
  float e=.165+.112*nod;float r=.044;float lift=.027;
  if(role==88){if(raised){e=.68+greet*.57;r=.17+.54*pulse;lift=.11+.31*greet;}else e=.39+.36*pulse;}
  if(role==89){e=raised?.39+.27*pulse:.12;r=.02+.02*nod;}
  if(role==90){e=.35+.62*pulse;r=.86-pulse*.31;lift=.054;if(raised){e=1.14-.82*pulse;r=.43+1.42*pulse;lift=.225;}}
  if(role==91){e=raised?.22+.6*pulse:.217;r=raised?.14+.37*pulse:.056;}
  if(role==92){e=.19+.41*pulse;r=.49;lift=.043;}
  if(role==93&&raised){float wave=smoothstep(.34,.92,pulse);e=.27+wave*.90;r=.05+1.76*wave;lift=wave*(.37+.23*sin(3.8*tick));}
  if(role==95){float hit=.5+.5*sin(clockt*10.65+pos.z*2.03+(raised?3.1416:0.));e=.315+hit*.66;r=.318+hit*.196;}
  if(role==96){r=.636;e=1.103;}
  if(q.y<1.055){
   float bend=-e*smoothstep(.0,.076,1.058-q.y);
   q.yz=mat2(cos(bend),sin(bend),-sin(bend),cos(bend))*(q.yz-vec2(1.045,.011))+vec2(1.045,.011);
  }
  q.yz=mat2(cos(r),-sin(r),sin(r),cos(r))*(q.yz-vec2(1.302,.0))+vec2(1.302,.0);
  if(role==96)q.x*=(1.-smoothstep(.0,.299,1.31-p.y)*(.57+.296*cos(clockt*7.1+.4*pos.z)));
  q.x+=(raised?-1.:1.)*lift*max(0.,1.31-p.y);
  N=normalize(m*vec3(n.x,mat2(cos(r),-sin(r),sin(r),cos(r))*n.yz));
 }
 if(uv.x==0.&&q.y>1.448){
  float pitch=(role==89?.126*nod:role==91?.14+.17*pulse:.068*nod);
  if(role==92)yaw*=2.4;
  q.yz=mat2(cos(pitch),-sin(pitch),sin(pitch),cos(pitch))*(q.yz-vec2(1.45,0.))+vec2(1.45,0.);
  q.xz=mat2(cos(yaw),sin(yaw),-sin(yaw),cos(yaw))*q.xz;
 }
 if(p.y>.89){
  float bow=(role==91?.21*pulse:role==90?.155*(1.-pulse):role==89?.082*pulse:.029*nod);
  q.yz=mat2(cos(bow),sin(bow),-sin(bow),cos(bow))*(q.yz-vec2(.89,0.))+vec2(.89,0.);
  q.x+=.021*(p.y-.89)*cos(tick);
 }else if(uv.x==0.)q.z+=.023*(.94-p.y)*nod;
 P=m*q+pos;
 }
 if(uv.y==1.)C=mix(vec3(.138,.069,.053),vec3(.62,.359,.165),smoothstep(.64,1.,sin(seed)));
 if(uv.y==2.||uv.y>=10.)C=mix(vec3(.559,.336,.217),vec3(.961,.714,.534),.59+.36*cos(seed));
 if(uv.y==3.)C=vec3(.89,.635,.25);
 if(uv.y==4.)C=vec3(.91,.851,.71);
 if(uv.y==5.)C=vec3(.025,.328,.36);
 if(uv.y==6.)C=mix(color.rgb*.34,vec3(.15,.065,.043),.51);
 if(uv.y==7.)C=vec3(.502,.152,.13);
 if(uv.y==8.)C=vec3(.9,.84,.77);
 }
 if(id>=77&&id<=80)P.xz+=vec2(.027,.016)*min(scale.y,3.)*sin(1.69*clockt+pos.z*2.+p.y)*((id>=79)?1.-p.y:p.y);
 if((id==45||id==49)&&scale.z>2.)P.y+=(abs(P.x)-abs(pos.x)+2.45)*.255;
 if(id==68){
 P.y=P.y*.58-16.+smoothstep(1190.,1650.,max(P.x,-P.z+310.))*(42.+6.*sin(P.x*.027)*cos(P.z*.015));
 }
 if(id==22)P.y-=352.*(1.-smoothstep(-3500.,-3430.,P.x))+max(0.,abs(P.z-1850.-143.*sin(P.x*.0033)-175.*cos(P.x*.0021))-610.)*.98;
 if(id<500&&id!=70&&id!=69&&id!=68&&id!=22&&id!=12&&pos.x>-4800.&&!(id==60&&pos.z>700.)){
 vec3 ref=(id==11||id==60||id==46||scale.z>350.||id==19)?P:pos;
 float x=ref.x,z=ref.z;
 float grade=max(z-24.,0.)*.185+max(z-340.,0.)*.155;
 grade=mix(min(grade,248.86),248.86,smoothstep(810.,885.,z));
 grade*=smoothstep(0.,92.,z-.00025*x*x-34.*pow(abs(sin(x*.008)),3.)+22.+75.*(1.-smoothstep(56.,195.,abs(x))));
 grade*=1.-smoothstep(913.,1540.,z)*(1.-smoothstep(-894.,-509.,x));grade*=smoothstep(-1585.,-1142.,x);
 vec2 delta=abs(ref.xz-vec2(361.,303.))-vec2(265.,64.);
 float dist=length(max(delta,0.));
 float terrace=1.-smoothstep(43.,93.,dist);
 grade=mix(grade,52.355,terrace);
 P.y+=grade; if(id==46)P.y+=smoothstep(273.,316.,P.z)*.212;
 }
 bool parade=id==702||id==703;
 if(parade)id-=628;
 if(id==74||id==75){
 float t=clamp(clockt-100.,-10.,14.4);
 float phase=parade?clockt*7.9+pos.z*2.:t*14.1+pos.z*2.;
 vec3 q=p;
 if(id==74){
 if(p.y<.545&&abs(p.x)>.108&&p.x>-.532){
 float k=phase+sign(p.x)*1.58+sign(p.z)*.69;
 float flex=(1.-smoothstep(.075,.538,p.y));
 q.x+=.227*flex*sin(k);
 q.y+=flex*max(.0,cos(k))*.179;
 }else if(p.x<-.53&&p.y<.77)q.z+=.08*sin(phase+p.x*4.);
 q.y+=.034*(.93+cos(phase*2.))+.014*sin(phase)*p.x;
 if(uv.y==1.)C=vec3(.94,.667,.244);
 if(uv.y==2.)C=vec3(.115,.065,.038);
 if(uv.y==3.)C=vec3(.063,.046,.025);
 if(uv.y==4.)C=pos.x<317.?vec3(.73,.126,.067):vec3(.96,.946,.893);
 }else{
 if(uv.x>.5){
 float a=parade?-clockt*5.65:-t*18.94;
 q.xy=mat2(cos(a),sin(a),-sin(a),cos(a))*(q.xy-vec2(-2.93,.716))+vec2(-2.93,.716);
 }
 if(uv.y==1.)C=vec3(.977,.679,.294);
 if(uv.y==2.)C=vec3(.28,.145,.068);
 if(uv.y==3.)C=vec3(.73,.454,.285);
 q.y+=.012*sin(t*31.);
 }
 P=m*q+pos+vec3(t*13.42+sin(t*1.16+pos.x)*1.52,52.355,0.);
 if(parade){
 float dx=clamp(clockt-106.,-13.,8.4)*5.;
 P=m*q+pos+vec3(dx,147.-(pos.x+dx-132.+(m*q).x)*.1875+.04,0.);
 }
 }
 
if(id==97||(id>=310&&id<=319)){
 bool launch=id==97;
 float seed=pos.x*2.654+pos.z*.797+pos.y*.653;
 float start[10]=float[10](9.,23.,43.,58.,73.,86.,117.,138.,152.,167.);
 float t=launch?max(.0,clockt-(pos.z>0.?79.95:62.34)-.51*sin(seed)):clockt-start[clamp(id-310,0,9)];
 float cycle=seed+t*(15.926+1.89*cos(seed));
 float air=launch?smoothstep(.0,.27,t):1.;
 float pulse=.14+.86*smoothstep(-.6,.35,sin(t*1.64+seed)+.81*(1.-smoothstep(.4,1.8,t))*(launch?1.:0.));
 float w=uv.x;
 vec3 q=p,nn=n;
 float bank=.231*sin(seed+t*1.18)+.114*cos(t*1.61);
 float up=.835*sin(cycle)*pulse+.089;
 float curl=-.54*cos(cycle-.43)*pulse-.153;
 float phi=mix(-1.42,up,air);
 float wingZ=sign(p.x);
 if(w>0.){
  vec2 base=vec2(wingZ*.46,.123);
  float a=wingZ*mix(.13,curl,air)*smoothstep(.39,.58,w);
  mat2 rot=mat2(cos(a),sin(a),-sin(a),cos(a));
  q.xy=rot*(q.xy-base)+base;nn.xy=rot*nn.xy;
  base=vec2(wingZ*.055,.033);
  a=wingZ*phi*smoothstep(.0,.053,w);
  rot=mat2(cos(a),sin(a),-sin(a),cos(a));
  q.xy=rot*(q.xy-base)+base;nn.xy=rot*nn.xy;
  q.z-=w*w*.112*cos(cycle-.2)*pulse*air;
  if(launch&&air<1.)q.y=max(-.091,q.y+(1.-air)*w*.32);
 }else{
  q.y+=max(.0,-q.z-.18)*(.047+.261*sin(seed+t*3.4));
 }
 float a=air*bank;mat2 rot=mat2(cos(a),sin(a),-sin(a),cos(a));
 q.xy=rot*q.xy;nn.xy=rot*nn.xy;
 float pitch=launch?.437*air:(.112*sin(t*.74+seed)+.059);
 rot=mat2(cos(pitch),-sin(pitch),sin(pitch),cos(pitch));
 q.yz=rot*q.yz;nn.yz=rot*nn.yz;
 float yaw=launch?.14*sin(t+.91*seed):1.36+.28*sin(.8*t+seed);
 if(id==317||id==318)yaw+=3.141592;
 rot=mat2(cos(yaw),-sin(yaw),sin(yaw),cos(yaw));
 q.xz=rot*q.xz;nn.xz=rot*nn.xz;
 float dir=(id==317||id==318)?-1.:1.;
 vec3 drift=launch?vec3(.38*sin(t*1.21),min(34.,t*(1.88+.64*sin(seed))),t*(3.55+.59*cos(seed))):
 vec3(dir*(6.96+.538*sin(seed))*t,1.41*sin(t*.78+seed)+.326*t,dir*(t*1.36+2.11*cos(t*.81+seed)));
 q.y-=air*.034*pulse*sin(cycle-.6);
 P=m*(q+(launch?drift:vec3(.0)))+pos+(launch?vec3(0.):drift);
 N=normalize(m*nn);
 C=uv.y==0.?vec3(.973,.961,.925):uv.y==1.?vec3(.874,.902,.931):uv.y==2.?vec3(.89,.61,.25):uv.y==3.?vec3(.086,.059,.037):uv.y==4.?vec3(.97,.86,.77):uv.y==5.?vec3(.647,.331,.188):vec3(1.);
 C*=.93+.067*sin(seed);
 id=317;
}
 if(id==587){
 float seed=pos.x*1.713+pos.z*3.54;
 float lead=fract(seed*.11);
 float t=clamp(clockt-43.,-2.,7.);
 float pace=.88+.46*fract(seed*4.3);
 float elapsed=max(0.,t+1.5-2.9*lead);
 float run=lead<.67?min(elapsed,2.3+3.62*fract(seed*.39)):0.;
 float ph=seed+run*8.74*pace;
 float move=step(.005,run)*smoothstep(0.,.16,elapsed)*(1.-smoothstep(2.1+3.62*fract(seed*.39),2.3+3.62*fract(seed*.39),elapsed));
 vec3 q=p;
 if(uv.y==1.)C=vec3(.271,.196,.133);
 if(uv.y==2.)C=vec3(.113,.071,.054);
 if(uv.x==5.){
  float k=(.68+.525*sin(seed+t*1.44))*(1.-.78*move)+.05*sin(ph);
  vec3 t=p-vec3(.348,.688,0.);
  t.xy=mat2(cos(k),-sin(k),sin(k),cos(k))*t.xy;
  t.z+=sin(seed+clockt*1.28)*.085;
  q=t+vec3(.348,.688,0.);
 }else if(uv.x>0.){
  float a=ph+(uv.x==2.||uv.x==3.?3.14159:0.)+.26*sign(p.x);
  float w=move*(1.-smoothstep(.06,.64,p.y));
  q.x+=w*sin(a)*.151;q.y+=w*.159*max(0.,cos(a));
 }
 q.x+=pace*run*.759;
 q.y+=move*.032*(1.-cos(ph*2.))*(.39+.61*smoothstep(.1,.5,p.y));
 q.z+=.13*sin(.76*run+seed);
 P=m*q+pos;
 }
 if(id==225){
 float f=pow(1.-uv.y,1.3);
 P.z+=f*(.193*sin(uv.x*7.8+clockt*1.69+pos.x)+.138*cos(uv.y*13.5+uv.x*3.8+clockt*2.25));
 P.x+=.364*f*sin(uv.y*8.+clockt*1.3);
 P.y+=.075*f*sin(uv.x*12.+clockt*2.);
 }
 if(id%500==10)C.r=mod(floor(abs(pos.x)*.094+pos.z*.046+pos.y*.016),4.);
 if((id%500>=50&&id%500<=53||id>=77&&id<=80)&&scale.z>1.15){
 P.xz+=vec2(.0049,.0027)*scale.y*p.y*p.y*sin(clockt*1.41+pos.x*.052+pos.z*.029+1.94*p.x);
 }
 if(id>=705&&id<=708){
 float dx=clamp(clockt-106.,-13.,8.4)*5.;
 P.x+=dx;P.y+=147.-(P.x-132.)*.1875+.04;
 id=id==705?1:id==706?2:id==708?8:71;
 }
 if(id>=500)id-=500;
 gl_Position=vp*vec4(P,1);shadow=(ls*vec4(P,1)).xyz*.5+.5;
}
"""
std="""
layout(binding=27)uniform sampler2D fresco;
layout(binding=28)uniform sampler2D silk;
layout(binding=29)uniform sampler2D rock;
layout(binding=30)uniform sampler2D crag;
layout(binding=31)uniform sampler2D calacatta;
layout(binding=24)uniform sampler2D imperial;
layout(binding=16)uniform sampler2D market;
layout(binding=17)uniform sampler2D stones;
layout(binding=12)uniform sampler2D grove;
layout(binding=13)uniform sampler2D skyline;
layout(binding=14)uniform sampler2D palace;
layout(binding=15)uniform sampler2DArrayShadow envShadow;
uniform mat4 proj[16];
uniform vec3 S[16];
layout(binding=9)uniform sampler2D griff;
layout(binding=10)uniform sampler2D trini;
layout(binding=11)uniform sampler2D holy;
layout(binding=0)uniform sampler2D atlas;
layout(binding=1)uniform sampler2D murals;
layout(binding=2)uniform sampler2DShadow sh;
layout(binding=3)uniform sampler2D noiseTex;
layout(binding=4)uniform sampler2D frame;
layout(binding=5)uniform sampler2D dep;
layout(binding=6)uniform sampler2D refl;
uniform vec3 cam,sun;
uniform float clockt;
uniform vec2 res;
uniform mat3 IV;

layout(binding=22)uniform sampler2DShadow shEast;
uniform mat4 eastVP;

float zenith(){return smoothstep(198.,487.,cam.y);}
float sat(float v){return clamp(v,0.,1.);}
float no(vec2 v){return textureLod(noiseTex,v/256.,0).x;}
float fb(vec2 p){return no(p)*.49+no(p*2.32)*.26+no(p*5.13)*.14+no(p*11.)*.073+no(p*25.)*.036;}
vec3 sky(vec3 rd){
 float h=max(0.,rd.y),sc=sat(dot(rd,sun));
 vec2 xy=vec2(1.-abs(2.*fract(atan(rd.x,rd.z)*.318309886+.365)-1.),clamp(.90-.204*smoothstep(430.,730.,cam.y)-asin(clamp(rd.y,-1.,1.))*1.535,.015,.985));
 vec3 c=textureLod(skyline,clamp(xy,.001,.999),.1).rgb;
 c=mix(c,vec3(.663,.762,.86),.117+.259*smoothstep(.652,.87,xy.y));
 float puff=fb(rd.xz/(h+.12)*3.15+vec2(clockt*.012,9.97));
 c=mix(c,vec3(1.11,1.04,.93),smoothstep(.52,.78,puff)*smoothstep(.18,.45,h)*.67);
 c=mix(c,vec3(.92,.856,.72),.2*smoothstep(.02,.18,1.-xy.y)*smoothstep(.66,.88,xy.y));
 c=mix(c,vec3(.8,.843,.91),smoothstep(.905,.984,xy.y));
 return c+vec3(1,.82,.542)*(.152*pow(sc,12.)+.264*pow(sc,178.)+.69*pow(sc,1850.)+4.6*smoothstep(.9999,.999982,sc));
}
"""
frag='#version 450\n'+std+"""
in vec3 P,N,C,shadow,local;
 layout(binding=25)uniform sampler2D faceAtlas;
 layout(binding=26)uniform sampler2D branches;
flat in vec3 scale;
in vec2 U;
flat in int id;
out vec4 O;
uniform int mir;
layout(binding=18)uniform sampler2DShadow moving;
uniform mat4 walkLS;
layout(binding=20)uniform sampler2DArray environs;
vec4 sampleView(vec3 r,float layer,float level){
 vec3 b=abs(r);vec2 q;
 if(b.x>b.z && b.x>b.y){q=vec2(-r.z*sign(r.x),r.y)/b.x;layer+=r.x>0.?0.:1.;}
 else if(b.y>b.z){q=vec2(r.x,-r.z*sign(r.y))/b.y;layer+=r.y>0.?2.:3.;}
 else {q=vec2(r.x*sign(r.z),r.y)/b.z;layer+=r.z>0.?4.:5.;}
 vec4 f=textureLod(environs,vec3(q*.5+.5,layer),level);
 return f;
}
vec3 citySky(vec3 rd,vec3 bg,float level){
 if(mir==2)return bg;
 vec3 dir=vec3(rd.x*sign(P.x),rd.y,rd.z);
 float x=abs(P.x);
 vec3 localHit=vec3(abs(P.x),P.y,P.z);
 vec4 s0=sampleView(normalize(dir+clamp((localHit-vec3(0,523,931))/564.,vec3(-.48),vec3(.48))),0.,level);
 vec4 s1=sampleView(normalize(dir+clamp((localHit-vec3(309,607,985))/518.,vec3(-.48),vec3(.48))),6.,level);
 vec4 s2=sampleView(normalize(dir+clamp((localHit-vec3(606,749,1082))/553.,vec3(-.48),vec3(.48))),12.,level);
 vec4 sm=mix(mix(s0,s1,smoothstep(135.,320.,x)),s2,smoothstep(445.,624.,x));
 return mix(bg,sm.rgb/max(.1,sm.a),clamp(sm.a,0.,1.));
}
float lighting(float dp){
 if(max(abs(shadow.x-.5),abs(shadow.y-.5))>.499||shadow.z>1.)return 1.;
 vec3 z=shadow-vec3(0,0,.000042+.000095*(1.-dp));
 vec2 r=vec2(.000087,.00004);
 return .25*(texture(sh,z+vec3(r,0))+texture(sh,z-vec3(r,0))+texture(sh,z+vec3(r.y,-r.x,0))+texture(sh,z+vec3(-r.y,r.x,0)));
}
vec3 tile(sampler2D t,vec2 tileN,vec2 uv){
 vec2 v=vec2(uv.x,1.-uv.y);
 return textureGrad(t,(tileN+.009+.982*fract(v))*.5,dFdx(v)*.50,dFdy(v)*.50).rgb;
}
void main(){
 if(mir==1&&(P.y<.02||id==12))discard; if(mir==3&&(P.z>1096.93||id==12))discard;
 vec3 v=cam-P;float l=length(v);v/=l;
 vec3 n=normalize(N);
 if((id==46||id==19||id==11||id==201)&&abs(n.y)>.68){
  vec3 geom=normalize(cross(dFdx(P),dFdy(P)));
  if(id==46) geom=normalize(vec3(0.,1.,-(.185*smoothstep(23.7,24.35,P.z)+.155*smoothstep(339.8,340.25,P.z))));
  n=geom.y<0.?-geom:geom;
 }else if(dot(n,v)<0.)n=-n;
 float h=sat(n.y);
 vec2 u=abs(n.y)>.72?P.xz:(abs(n.x)>.72?P.zy:P.xy);
 vec3 c=C;float spec=0.,emit=0.;
 if(id==60){
  if(U.y>9.5&&local.y>1.425&&local.z>.008){
   int s=int(U.y+.1)-10;
   vec2 q=vec2(local.x*4.51+.5,(local.y-1.46)*5.59);
   vec3 skin=tile(faceAtlas,vec2(s%2,s/2),clamp(q,.013,.985));
   c=mix(c,skin*(.827+.267*c),smoothstep(.019,.065,local.z)*smoothstep(1.44,1.481,local.y));
   emit=.089;
  }
  if(U.y==0.||U.y==4.||U.y==6.){
   float t=atan(local.z,local.x);
   vec3 brocade=tile(imperial,vec2(0,1),vec2(t*.54,local.y*1.65));
   float border=1.-smoothstep(.005,.026,min(abs(local.y-.914),abs(local.y-1.33)));
   c*=.753+.77*brocade.b+.097*fb(local.xy*162.);
   c=mix(c,vec3(.978,.71,.336),smoothstep(.21,.558,brocade.r)*.61+border*.21);
   spec=.10;
  }
  if(U.y==1.&&local.y>1.24)c*=.725+.592*fb(vec2(atan(local.z,local.x)*27.,local.y*25.));
 }
 if(id==76)c*=.657+.66*fb(vec2(u.x*2.41,u.y*.45));
 if(id==71)c*=tile(imperial,vec2(1,0),U)*1.08;
 if(id==72&&U.x>.49)c=mix(vec3(.28,.16,.09),vec3(.77,.501,.31),.5+.5*sin(P.x*444.1));
 if(id==73){
 vec3 f=tile(imperial,vec2(0,1),U);
 c=mix(c*(.5+f.b*1.45),f,smoothstep(.16,.51,f.r));
 if(U.y<.099)c=vec3(.96,.684,.266);
 }
 bool metal=id==2;
 
 if(id==317){emit=.215;spec=.029;}
 bool twig=id>=77&&id<=80;
 bool leaf=id>=50&&id<=53;
 if(id>=220&&id<=223){
   vec3 f=tile(grove,vec2((id-220)%2,(id-220)/2),U);
   if(min(f.r,f.b)-f.g>.127)f=vec3(.221,.318,.114);
   f.b=min(f.b,f.g*.81);
   c=C*f*(.68+.55*local.y);
   n=normalize(n+vec3(.0,.36,.0));
   emit=.043;
 }
 if(id==225){
  vec2 st=vec2(P.x<0.?U.x:1.-U.x,1.-U.y);
  c=texture(silk,vec2(.002+.245*st.x,.003+.994*st.y)).rgb;
  c*=vec3(1.28,1.364,1.52)*(.879+.13*cos(st.x*31.4+sin(U.y*3.14))+.113*fb(u*4.25));
  if(min(st.x,1.-st.x)<.018||U.y<.009)c=vec3(1.03,.713,.283);
  spec=.069+.193*c.r;
 }
 if(leaf){
 vec3 f=tile(grove,vec2((id-50)%2,(id-50)/2),U);
 float a=min(f.r,f.b)-f.g;
 if(a>.22)discard;
 f.b=min(f.b,f.g*.84);f.r=min(f.r,f.g*1.31);
 c=f*C*(.54+.62*U.y);
 n=scale.z>1.15?normalize(n*.65+vec3(0,.54,0)+v*.25):normalize(vec3((U.x-.5)*1.48,.73,.13)+v*.36);
 }
 if(twig){
 vec2 t=vec2(U.x,1.-U.y);
 vec2 qt=vec2((float((id-77)%2)+.017+.966*t.x)*.5,id<79?.011+.428*t.y:.458+.529*t.y);
 vec3 f=texture(branches,qt).rgb;
 float mag=min(f.r,f.b)-f.g;
 if(mag>.53||f.r>.81&&f.b>.88&&f.g<.52)discard;
 if(id<=78){if(mag>.15)discard;f.b=min(f.b,f.g*.765);f.r=min(f.r,f.g*1.18);}
 else if(mag>.26)f.b=min(f.b,f.r*.622);
 c=f*C;
 n=scale.z>1.15?normalize(n*.63+vec3(0,.57,0)+v*.19):normalize(vec3((U.x-.5)*1.04,.37+.66*U.y,.156)+v*.39);
 }
 if(id>=32&&id<=35){
 if(id==34)c*=.44+.77*fb(u*.95);
 else c*=tile(palace,id==32?vec2(1,0):id==33?vec2(1):vec2(0,1),U)*1.09;
 }
 if(id>=42&&id<=49){
 if(id==42)c=tile(market,vec2(0,0),U);
 if(id==43)c=tile(market,vec2(1,0),U);
 if(id==44)c=tile(market,vec2(0,1),U);
 if(id==45)c=tile(market,vec2(1,1),U);
 if(id==49)c=tile(stones,vec2(1,1),U);
 if(id==49||id==45){
 float lace=abs(fract(19.*U.x)-.5);
 float trim=abs(U.y-.18-.11*cos(119.38*U.x));
 c=mix(c,vec3(.984,.731,.314),.82*(1.-smoothstep(.018,.041+fwidth(trim),trim))*(1.-smoothstep(.011,.095,fwidth(U.x))));
 }
 if(id==47)c=tile(stones,vec2(1,0),vec2(U.x*3.,U.y));
 if(id==46){
  c=mix(tile(stones,vec2(0,1),P.xz*.22),tile(imperial,vec2(1),P.xz*.132),.42);
  float d=abs(P.x);
  float medallion=mod(P.z-8.,30.9)-15.45;
  if(d<5.15&&abs(medallion)<5.15&&P.z<245.)c=mix(c,tile(stones,vec2(0),vec2(P.x/10.3+.5,medallion/10.3+.5)),.78);
  if(abs(d-5.67)<.48)c=tile(stones,vec2(1,0),P.xz*.64);
 float carr=texture(calacatta,P.xz*.127).r;
  float slab=no(floor(P.xz*vec2(1.03,.87))*.475);
  c*=.780+.164*carr+.103*slab;
  spec=.118+.155*carr;
 }
 c*=1.12;
 }
 if(id>=210&&id<=218){
 int which=id-210;
 vec2 cell=vec2(which%3,which/3);
 vec2 coord=(cell+.084+.832*vec2(U.x,1.-U.y))/3.;
 if(which>=3)coord.y-=.014;
 c=texture(fresco,coord).rgb*1.106;
 float edge=min(.5-abs(U.x-.5),.5-abs(U.y-.5));
 c*=.914+.145*fb(u*5.);
 if(edge<.035)c=mix(vec3(.102,.191,.284),vec3(1.12,.88,.422),step(.019,edge));
 spec=.093;
 }
 if(id==201||id==0||id==19){
 vec3 m=texture(calacatta,u*.117+vec2(.168,.0)).rgb;
 if(id==201){
  if(P.z>414.&&P.z<436.&&P.x>124.&&P.x<319.&&n.y>.79){
    float edge=abs(P.z-425.);
    if(abs(edge-5.96)<.11||abs(edge-5.02)<.08)c=vec3(.744,.454,.134);
    if(abs(edge-5.48)<.363)c=tile(imperial,vec2(1,0),vec2(P.x*.185,(edge-5.1)*1.32));
  }
  vec2 s=u*vec2(.377,.624);s.x+=floor(s.y)*.47;
  vec2 q=abs(fract(s)-.5);
  c*=.59+.56*m;
  c*=1.-.194*smoothstep(.477,.496,max(q.x,q.y))*(1.-smoothstep(.15,.85,fwidth(s.y)));
  spec=.17;
 }else c*=.849+.201*m;
 }
 if(id==54||id==55){
 c=vec3(.84,.834,.75);
 }
 if(id==62){
 vec2 q=vec2(U.x*max(8.,round(scale.x*.44)),U.y);
 vec2 m=vec2(fract(q.x)-.5,(q.y-.5)*.36);
 float band=abs(length(m)-.118);
 float lozenge=abs(abs(m.x)+abs(m.y)-.167);
 float aa=max(.007,fwidth(q.x)*.7);
 float deco=1.-smoothstep(.008,.008+aa,min(band,lozenge));
 deco=max(deco,1.-smoothstep(.016,.049,abs(m.x)*.24+abs(m.y)));
 deco*=1.-smoothstep(.1,.42,aa);
 c=mix(vec3(.071,.197,.348),vec3(.973,.705,.31),deco);
 emit=.09;spec=.21;
 }
 if(id==66||id==67){
 vec2 block=u*vec2(.246,.438);
 block.x+=.5*mod(floor(block.y),2.);
 vec2 dd=abs(fract(block)-.5);
 vec2 g=max(fwidth(block),vec2(.001));
 float b=min((.5-dd.x)/g.x,(.5-dd.y)/g.y);
 float grout=1.-smoothstep(.17,1.11,b);
 c*=.914+.148*fb(u*.78)+.171*(no(floor(block))-.5);
 c*=1.-.284*grout*(1.-smoothstep(.16,.66,g.y));
 c*=mix(vec3(1.),tile(atlas,vec2(0),u*.074)*vec3(1.13,1.21,1.28),.52);
 spec=.054;
 if(id==67){spec=.244;emit=.118;}
 }
 if(id==98){spec=.235;c*=.87+.29*fb(u*68.);emit=.045;}
 if(id==99){
 float y=U.y;vec2 t=vec2(fract(12.*U.x)-.5,(y-.539)*1.21);
 float petal=abs(length(t)-.186-.05*cos(atan(t.x,t.y)*6.));
 c=mix(vec3(.033,.134,.347),vec3(.994,.722,.217),1.-smoothstep(.012,.039,min(petal,abs(abs(y-.533)-.254))));
 c*=.86+.26*fb(u*36.);spec=.33;
 }
 if(id==94){c=mix(vec3(.01,.114,.182),vec3(.081,.711,.763),sat(dot(n,vec3(.4,.83,.13))));emit=.19;spec=.79;}
 if(id==65){emit=1.65;spec=.16;}
 if(id==56){
 vec2 cells=u*vec2(.117,.229);
 cells.x+=.5*mod(floor(cells.y),2.);
 vec2 line=abs(fract(cells)-.5);
 float m=1.-smoothstep(.455,.5,max(line.x,line.y));
 c*=.77+.16*m+.1*fb(u*.16);
 vec2 uv2=vec2(u.x/27.,u.y/42.);
 if(n.y<.6)c=mix(c,tile(palace,vec2(1,0),uv2),.37);
 }
 if(id==0){
 vec2 st=u/12.72;
 vec3 stone=mix(tile(atlas,vec2(0),u*.119),tile(imperial,vec2(0),st)*vec3(1.024,1.11,1.235),.73);
 float val=dot(stone,vec3(.27,.59,.14));
 vec2 tilt=clamp(vec2(dFdx(val),dFdy(val)),vec2(-.043),vec2(.043));
 n=normalize(n+vec3(tilt.x,tilt.y,tilt.x)*.91*(1.-smoothstep(45.,169.,l)));
 c*=.964+.086*fb(P.xz*.144+P.y*.171);
 c*=mix(vec3(1.),stone*vec3(1.11,1.2,1.31),.73);
 c*=.89+.19*fb(u*.16);spec=.095;
 if(abs(n.y)<.32 && abs(scale.x-scale.z)<.003 && scale.y>scale.x*2.4 && scale.x>.4){
 float freq=16.+8.*step(2.,scale.x);
 float p1=U.x*freq, groove=sin(p1*6.283185);
 float taper=smoothstep(.065,.138,U.y)*(1.-smoothstep(.854,.955,U.y))*(1.-smoothstep(.134,.49,fwidth(p1)));
 c*=1.-.081*taper*(1.+groove);
 n=normalize(n+vec3(-n.z,0.,n.x)*taper*cos(p1*6.283)*.225);
 }
 n=normalize(n+vec3(no(u*2.)-.5,no(u.yx*3.)-.5,no(u*2.)-.5)*.045);
 }
 if(id==3){
 c*=tile(atlas,vec2(1,0),U)*1.08;
 c*=.74+.26*smoothstep(0.,.39,U.y);
 }
 if(id==4){
 if(h>.5||n.y<-.5)c*=.86;else{vec3 f=tile(palace,vec2(0,0),vec2(U.x*round((abs(n.x)>.6?scale.z:scale.x)/23.),U.y));
 float a=smoothstep(.04,.26,f.b-f.r);spec=.38*a;c*=mix(f*1.16,sky(reflect(-v,n))*.85*vec3(.72,.96,1.16),a*.66);}
 }
 if(id==5){
 vec2 t=u*vec2(2.5,3.5);
 vec2 ts=vec2(u.x*2.84,u.y*1.91);ts.x+=.41*floor(ts.y);
 vec2 tileuv=fract(ts);
 float roofAA=1.-smoothstep(.22,.84,max(fwidth(ts.x),fwidth(ts.y)));
 c*=.952+roofAA*(.147*cos(tileuv.x*6.28)+.161*(no(floor(ts))-.52)-.209*smoothstep(.87,1.,tileuv.y));
 c*=.821+.28*texture(rock,u*.092).r;
 c*=.76+.264*fb(u*.171)+(.14*(no(floor(t))-.5)+.094*cos(t.x*6.283))*(1.-smoothstep(.18,.67,fwidth(t.x)));
 }
 if(id==24||id==25){
 vec3 f=texture(griff,vec2(id==24?1.-U.x:U.x,1.-U.y)).rgb;
 float m=max(max(f.r,f.g),f.b)-min(min(f.r,f.g),f.b);
 if(m<.068)discard;
 c=f*1.11;emit=.34;spec=.59;
 }
 if(id==26||id==27||id==30){
 vec3 f=id==27?texture(holy,vec2(U.x,.032+.70*(1.-U.y))).rgb:texture(trini,vec2(U.x,1.-U.y)).rgb;
 float a=abs(f.r-f.b);
 if(a<.081&&id!=30)discard;
 c=id==30?f*1.08:f*1.26;spec=.44;emit=.28;
 }
 if(id==28||id==29){
 if(length(vec2(U.x-.5,max(0.,U.y-.7)*1.66))>.5)discard;
 c=tile(atlas,vec2(0,1),vec2((U.x+.98)*.337,U.y));
 if(id==28)c=mix(c,vec3(1.,.65,.21),.52);
 else c*=.82;
 }
 
 if(id==7){
 float r=fb(P.xz*1.7+vec2(P.y*.35,P.y*1.4));
 c*=.27+1.47*r+.47*U.y;
 }
 if(id==8&&scale.x>10.&&scale.y<scale.x*.53){
 float row=U.y*39.,ic=U.x*98.+floor(row)*.5;
 vec2 g=abs(fract(vec2(ic,row))-.5);
 c*=1.-.193*smoothstep(.422,.493,max(g.x,g.y))*(1.-smoothstep(.2,.6,fwidth(ic)));
 }
 if(id==8){spec=.095;c=mix(c,sky(reflect(-v,n)),.19);c*=.81+.29*no(u*.82);}
 if(id==9){if(length(vec2(U.x-.5,max(0.,U.y-.76)*2.08))>.5)discard;}
 if(id==10){
 float hem=abs(U.x-.5)*.173;
 if(U.y<hem)discard;
 vec2 stripe=vec2(U.x,1.-(U.y-hem)/(1.-hem));
 vec3 embroidery=texture(silk,vec2((round(C.r)+.011+.978*stripe.x)*.25,.006+.988*stripe.y)).rgb;
 c=embroidery*vec3(1.24,1.29,1.33)*(.93+.103*cos(U.x*28.+sin(U.y*5.))+.083*fb(u*3.));
 spec=.056+.217*embroidery.r;
 if(abs(U.x-.5)>.488||U.y<hem+.012)c=vec3(.929,.659,.253);
 }
 if(id==11){ if(abs(P.x)<17.95&&P.z>288.&&P.z<369.1)discard;
 float turf=fb(P.xz*.13);
 c*=.55+.59*turf;
 float bank=.00025*P.x*P.x+34.*pow(abs(sin(P.x*.008)),3.)*sign(P.x)-P.z;
 if(bank>185.){
 float region=fb(.018*P.xz);float sprout=fb(.052*P.xz);
 vec3 grass=mix(vec3(.215,.285,.095),vec3(.648,.626,.283),smoothstep(.238,.778,.55*region+.34*sprout+.11*turf));
 grass*=.661+.412*turf+.186*fb(P.xz*.534);
 c=grass;
 if(P.x< -163.){
 

 vec2 q=mat2(.92,-.392,.392,.92)*P.xz;
 vec2 cell=floor(q/vec2(140.,110.));
 vec2 uv=fract(q/vec2(140.,110.));
 float grit=fb(q*.055);
 float stalk=fb(q*.59);
 float m=no(cell+20.);
 vec3 v1=mix(vec3(.263,.336,.089),vec3(.737,.618,.239),smoothstep(.07,.87,m));
 if(m>.84)v1=vec3(.47,.319,.171);
 float w=m<.56?q.x:q.y;
 float lined=(1.-smoothstep(.21,1.84,fwidth(w)))*sin(w*2.4)*.072;
 c=v1*(.57+grit*.49+.35*stalk+lined);
 float d=length(min(uv,1.-uv));
 float e=min(min(uv.x,uv.y),min(1.-uv.x,1.-uv.y));
 if(e<.029)c=mix(c,vec3(.185,.238,.064)*(.74+.54*grit),1.-smoothstep(.006,.029,e));
 if(min(mod(q.x,420.),mod(q.y,330.))<4.3)c=vec3(.863,.742,.565)*(.55+.63*stalk);
 
 c=mix(grass,c,smoothstep(189.,385.,-P.x+67.*(region-.5))*smoothstep(201.,354.,bank));
 }
 float track=P.x-18.*sin((P.z+189.)*.009);
 float edge=abs(track);
 float shoulder=1.-smoothstep(12.,19.,edge+4.*(region-.5));
 c=mix(c,vec3(.573,.526,.299)*(.78+.37*turf),shoulder);
 float road=1.-smoothstep(11.9,12.17+fwidth(edge),edge+.16*turf);
 vec3 pave=tile(imperial,vec2(1),vec2(track,P.z)*.058)*vec3(.993,.93,.843);
 pave*=.817+.205*turf+.148*sprout;
 if(abs(edge-10.81)<.38||edge>11.6)pave*=vec3(.482,.511,.564);
 c=mix(c,pave,road);
 }
 }
 if(id==36){
 float q=length(vec2(P.x-clamp(P.x,176.,545.),P.z-303.));
 c*=.833+.193*fb(P.xz*1.7)+.071*fb(P.xz*.086);
 float w=q+.08*fb(P.xz*.55);
 if(q>15.&&q<49.){
 float grit=fb(P.xz*.23);
 float track=w+sin(P.x*.039)*.52+grit*.84;
 c*=.80+.219*grit+.022*cos(track*2.94)+.012*cos(track*13.3);
 c*=.86+.265*fb(P.xz*.048)+.084*fb(P.xz*3.99);
 for(int j=0;j<2;j++){
 float t=clamp(clockt-100.,-10.,14.4),x=315.+float(j)*3.;
 vec2 a=P.xz-vec2(x+13.42*t+1.52*sin(t*1.16+x),270.+float(j)*8.);
 float mark=abs(abs(a.y-.13*sin(P.x*.19))-.78);
 c*=1.-.16*smoothstep(.0,24.,-a.x)*(1.-smoothstep(.022,.16,mark));
 float plume=exp(-abs(a.x+5.)*.157-.43*a.y*a.y)*smoothstep(.0,5.,-a.x)*fb(a*.64+clockt*.84);
 c=mix(c,vec3(1.0,.955,.829),plume*.94);
 }
 }
 if(abs(q-12.)<.33||abs(q-50.)<.34)c=vec3(.984,.942,.827);
 }
 if(id>=13&&id<=16){
 if(length(vec2(U.x-.5,max(0.,U.y-.475)*.953))>.5)discard;
 vec2 uu=U;if(P.x>0.)uu.x=1.-uu.x;c=tile(murals,vec2((id-13)%2,(id-13)/2),uu)*1.13;if(mod(round(abs(P.x)/60.),3.)==1.&&c.b>c.r)c.rgb=mix(c,c.brg,.34);emit=.24;spec=.21;
 }
 if(id==17){
 float stream=fb(vec2(P.x*.93+sin(P.y*.22+clockt*2.)*.054,P.y*.039+clockt*.78));
 float detail=fb(vec2(P.x*3.14,P.y*.215+clockt*2.82));
 float w=.69*stream+.31*detail+.19*(1.-smoothstep(.01,.28,U.y))+.125*smoothstep(.94,.99,U.y);
 c=mix(vec3(.107,.457,.612),vec3(.975,1.,1.03),smoothstep(.281,.747,w));
 emit=.236;spec=.207;
 }
 if(id==35)c*=.884+.19*fb(u*.26);
 if(id==19){
 vec2 t=abs(fract(P.xz/vec2(5,6))-.5);
 float r=max(t.x,t.y); c*=mix(vec3(.96),tile(imperial,vec2(1),P.xz*.084)*1.14,.46);
 c*=.86+.11*no(floor(P.xz/vec2(5,6)));
 if(r>.488)c*=.88;
 if(r>.454&&r<.47)c*=vec3(.94,.807,.62);
 if(P.y>200.&&length(t)<.25)c=mix(c,tile(atlas,vec2(1),fract(P.xz/vec2(5,6))),.32);
 spec=.24;
 }
 if(id==87){c*=.718+.421*fb(u*14.73);emit=.099;}if(id==85)c*=vec3(.973,.947,.901)*(.80+.31*fb(u*.106));if(id==86)c=vec3(.109,.224,.369);if(id==21){float w=no(floor(P.xz*1.55+P.y*1.4));c*=.32+.5*w;c*=mix(vec3(.55,.67,1.),vec3(1.,.71,.48),no(floor(P.xz*.26)));}
 if(id==69){
 float trees=fb(P.xz*.085);
 float brush=fb(P.xz*.009);
 c=mix(vec3(.082,.191,.138),vec3(.504,.524,.218),smoothstep(.25,.82,brush));
 c*=.55+.78*trees;
 }
 if(id==68){
 float wood=fb(P.xz*.014);
 float trees=fb(P.xz*.124);
 c=mix(vec3(.071,.177,.117),vec3(.283,.332,.149),wood);
 c*=.67+trees*.57+fb(u*.044)*.23;
 }
 if(id==84||id==22){
 vec2 rp=vec2(P.x+.39*P.z,P.z*.65+P.y*.69);
 float r=fb(rp*.017);
 float noise=fb(rp*.147)+.23*fb(rp*.79);
 float snow=smoothstep(518.,652.,P.y+196.*r+124.*h+44.*noise-116.);
 vec3 cliff=mix(vec3(.131,.197,.273),vec3(.469,.496,.51),smoothstep(.1,.88,r));
 vec3 woods=mix(vec3(.049,.128,.073),vec3(.303,.316,.111),r);
 c=mix(woods,cliff,smoothstep(147.,441.,P.y+134.*(r-.5)-64.*noise));
 c=mix(c,vec3(.933,.952,1.),snow);
 c*=.44+.58*r+.38*noise;
 vec2 xz=vec2(P.x+.317*P.z,.69*P.y-.783*P.z)*.0083;
 vec2 uv2=vec2(.0134*(P.x-P.z*.39),P.y*.0151+.0035*P.z);
 vec3 cliff0=texture(rock,xz).rgb,cliff1=texture(rock,uv2).rgb;
 vec3 D=texture(crag,xz).xyz*2.-1.,E=texture(crag,uv2).xyz*2.-1.;
 n=normalize(n+vec3(D.x,D.y,-D.y)*.41+vec3(E.x,E.y,E.x)*.31);
 float strata=smoothstep(.38,.81,n.y+noise*.34-.14)*snow;
 vec3 chisel=mix(cliff0,cliff1,r);
 vec3 exposed=mix(c*vec3(.72,.81,.96),chisel*vec3(.91,1.013,1.18),.59);
 c=mix(mix(c,exposed,smoothstep(161.,411.,P.y+noise*72.)),vec3(.864,.921,.994)*(.713+.461*chisel.g),strata);
 c*=.716+.68*cliff0.g;
 float shelf=smoothstep(.13,.88,noise);
 float frost=smoothstep(.48,.71,snow+.23*n.y-.13+(.5-chisel.r)*.8);
 c=mix(c,vec3(.92,.96,1.03)*(.69+.53*chisel.g),frost*.45);
 c*=.79+.31*shelf+.20*(fb(xz*4.)-.5);
 
 }
 if(id==11&&P.x<-1040.&&P.x>-1380.&&P.z<-128.&&P.z>-268.){
  float k=fb(P.xz*.32);
  c=mix(vec3(.114,.184,.043),vec3(.501,.535,.157),fb(P.xz*.041))*(.71+.57*k+.20*fb(P.xz*5.7));
 }
 
 if((id==0||id==201||id==19||id==35||id==5||id==46)&&l<376.){
  vec3 T=abs(n.y)>.86?vec3(0.,0.,1.):vec3(0.,1.,0.);
  vec3 ta=normalize(cross(T,n));vec3 tb=cross(n,ta);
  vec2 closeuv=vec2(dot(P,ta),dot(P,tb));
  if(abs(n.y)<.11)closeuv=u;
  float frac=1.-smoothstep(125.,376.,l);
  vec3 marble=texture(calacatta,u*.089).rgb;
  vec2 rough=texture(crag,closeuv*.154).rg-.5;
  float worn=fb(u*.53);
  float pitting=.038*(fb(u*4.16)-.51);
  c*=1.+frac*(.274*(marble.r-.839)+.159*(worn-.47)+pitting);
  n=normalize(n+(ta*rough.x+tb*rough.y)*(.122*frac));
  spec+=.047*frac*smoothstep(.263,.715,worn);
  if(id==0&&scale.y>13.&&abs(n.y)<.1&&scale.x<11.&&abs(scale.x-scale.z)<.01&&P.z>838.){
   float a=atan(local.x,local.z)*20.;
   float A=1.-smoothstep(.19,1.76,fwidth(a));
   float flute=cos(a);
   n=normalize(n+ta*.129*sin(a)*A);
   c*=1.-.089*A*smoothstep(.61,.99,flute);
  }
 }
 float dp=sat(dot(n,sun)),vis=id==22||id>=84&&id<=86?1.:lighting(dp);
 vec3 amb=mix(vec3(.263,.30,.375),vec3(.581,.689,.809),.5+.5*n.y);
 
 float corona=zenith(),rise=0.;
 float fromEast=dp;
 if(corona>.0&&mir!=2){
  vec3 shPos=(eastVP*vec4(P+n*.095,1.)).xyz*.5+.5;
  if(all(lessThan(abs(shPos-.5),vec3(.499)))){
   vec2 j=vec2(.000097,.000044);
   shPos.z-=.000037+.000046*(1.-fromEast);
   rise=corona*.25*(texture(shEast,shPos+vec3(j,0))+texture(shEast,shPos-vec3(j,0))+texture(shEast,shPos+vec3(j.y,-j.x,0))+texture(shEast,shPos-vec3(j.y,-j.x,0))); vis=mix(vis,rise/max(.00001,corona),corona*(1.-smoothstep(.455,.498,max(abs(shPos.x-.5),abs(shPos.y-.5)))));
  }
 }
 float shadeActor=1.;
 if((id==11&&clockt>42.97&&clockt<49.1&&P.x<-996.)||(id==201&&clockt>105.&&clockt<113.&&P.z>400.)||(id==36&&clockt>90.&&clockt<108.)||(abs(P.x)<25.&&id!=60&&((clockt>40.&&clockt<111.&&P.z<265.&&P.z>-160.)||(clockt>111.&&clockt<133.&&P.z>761.&&P.z<837.)))){
 vec3 lq=(walkLS*vec4(P,1.)).xyz*.5+.5;
 float ext=max(max(abs(lq.x-.5),abs(lq.y-.5)),abs(lq.z-.5));
 vec3 ax=vec3(.000193,.000079,0.);
 vec3 pc=lq-vec3(0,0,.000225);
 float actorVisibility=.25*(texture(moving,pc+ax)+texture(moving,pc-ax)+texture(moving,pc+vec3(-ax.y,ax.x,0.))+texture(moving,pc+vec3(ax.y,-ax.x,0.)));
 shadeActor=mix(actorVisibility,1.,smoothstep(.439,.495,ext));
 vis*=shadeActor;
 }
 float ao=1., total=.01, sum=.01;
 if(id!=22&&id!=12&&id!=17&&id!=20&&l<2280.){
 for(int i=0;i<16;i++){
 float w=clamp(dot(S[i],n)+.08,0.,1.);
 vec3 a=(proj[i]*vec4(P+n*.68,1.)).xyz*.5+.5;
 vec3 edge=abs(a-.5);
 float limit=smoothstep(.431,.495,max(edge.x,max(edge.y,edge.z)));
 sum+=w*mix(texture(envShadow,vec4(a.xy,float(i),a.z-.000094)),1.,limit);
 total+=w;
 }
 ao=mix(mix(.437,1.,pow(sum/total,1.04)),1.,smoothstep(1110.,2280.,l));
 }
 amb*=ao*mix(.88,1.05,sat((P.y-14.)*.16));
 float lane=(1.-smoothstep(15.,39.,abs(P.x)))*(1.-smoothstep(248.,360.,P.z));
 amb+=vec3(.312,.281,.224)*lane*(.52+.48*smoothstep(9.,30.,P.z))*(.78+.22*ao);
 amb*=.68+.32*shadeActor;
 if(id==60){amb+=vec3(.292,.252,.213);spec=U.y==3.?.36:.028;c*=.974+.024*cos(P.y*108.); }
 vec3 suncol=vec3(1.463,1.064,.749);amb+=vec3(.093,.081,.067)*(.45+.55*ao);
 float cloudshadow=.696+.349*smoothstep(.29,.61,fb((P.xz-P.y*sun.xz/sun.y)*.002+vec2(clockt*.01,0)));
 if(id==0||id==201||id==35||id==3){
 float stone=fb(vec2((P.x+P.z)*.196,P.y*.051));
 float soil=(1.-smoothstep(.0,.15,local.y))*(1.-smoothstep(80.,645.,l));
 float strata=fb(u*.681);
 c*=.834+.177*stone+.090*(strata-.5); if(P.z<762.&&P.z>382.&&abs(P.x)<16.1&&scale.z<.737&&n.z<-.51)c*=.702;
 c*=mix(vec3(1.),vec3(.76,.739,.69),soil*(.33+.59*stone));
 }
 
 vec3 gild=vec3(1.,.765,.453);
 vec3 eastDiffuse=vec3(0.);
 amb+=vec3(.033,.026,.016)*corona*ao;
 vec3 col=c*sqrt(amb*amb+suncol*dp*vis*cloudshadow+eastDiffuse+emit);
 float rim=pow(1.-sat(dot(n,v)),3.6)*smoothstep(.18,.85,dot(-v,sun));
 col+=gild*rise*rim*.205;
 if(leaf||twig){
 float sideLight=dot(n,sun)*.5+.5;
 col=c*(.461+.453*vis+.218*sideLight+.198*U.y)*(.61+.39*ao);
 col+=vec3(.274,.275,.065)*pow(sat(dot(-v,sun)),4.)*vis*c;
 col+=c*rise*vec3(1.,.829,.35)*(.108*fromEast+.294*pow(sat(dot(-v,sun)),5.));
 if(twig)col*=1.29;
 }
 float nh=sat(dot(normalize(sun+v),n));
 if(metal){
 col=c*(.19+.32*h*ao+.52*vis*dp)+sky(reflect(-v,n))*vec3(.38,.215,.047)+vec3(1,.74,.31)*(.45*pow(1.-sat(dot(v,n)),2.)+1.29*pow(nh,39.)*vis);spec=.55;
 }
 
 if(metal){
  float polish=sat(dot(reflect(-v,n),sun));
  float dross=fb(u*2.04+vec2(P.y*.036,0.));
  col*=vec3(.975,.959,.904)*(.827+.252*dross);
  col+=gild*rise*(.107*fromEast+.26*rim+1.83*pow(polish,138.)+.314*pow(polish,21.));
 }
 if(metal&&n.y>.81&&max(scale.x,scale.z)>10.){
 
 vec2 enamel=P.xz*.48;vec2 Sx=abs(fract(enamel)-.5);
 float suture=length(Sx)-(.376+.034*cos(8.*atan(Sx.y,Sx.x)));
 float clear=1.-smoothstep(.09,.31,fwidth(enamel.x));
 col*=1.-.213*(1.-smoothstep(.013,.024+fwidth(suture),abs(suture)))*clear;
 float m=texture(calacatta,P.xz*.066).r;
 col*=.647+.289*m;
 col=mix(col,vec3(.345,.208,.073),.15);
 }
 if(id==226){
 vec3 ref=sky(reflect(-v,n));
 col=c*(.252+.35*h+.49*vis*dp+.22*ao)*(.74+.285*ao);
 col+=c*ref*(.161+.24*pow(1.-sat(dot(v,n)),2.));
 col+=vec3(1.,.836,.529)*vis*(.35*pow(nh,25.)+.87*pow(nh,143.));
 col*=.88+.144*fb(u*3.8);spec=.27;
 }
 if(id==227){
 vec3 ref=sky(reflect(-v,n));
 col=vec3(.012,.086,.19)+vec3(.013,.211,.322)*pow(1.-sat(dot(v,n)),2.)+ref*vec3(.13,.36,.49)+vec3(1.,.875,.55)*pow(nh,84.);
 }
 if(id==228){
 vec3 ref=sky(reflect(-v,n));
 float glazing=.807+.264*fb(u*.49);
 col=vec3(.033,.133,.401)*glazing*(.63+.43*ao+.38*vis);
 col+=ref*vec3(.092,.21,.303)*(.36+.61*pow(1.-sat(dot(n,v)),3.))+.34*pow(nh,137.);
 }
 if(id==61){
 float m=U.y;
 vec3 g=m<.5?vec3(.84,.56,.246):m<1.5?vec3(1.,.795,.372):m<2.5?vec3(.536,.316,.112):m<3.5?vec3(.137,.076,.041):vec3(.226,.19,.133);
 vec3 reflected=sky(reflect(-v,n));
 col=g*(.335*ao+.29*h+.61*vis*dp+vec3(.5,.43,.3)*reflected)+g*pow(nh,12.)*.34;
 col*=.877+.191*fb(u*4.2);
 col*=mix(vec3(1.),C*vec3(1.16,1.41,1.97),.32);
 col+=g*(.29*pow(nh,57.)+.13*pow(1.-sat(dot(v,n)),3.))*vis;
 spec=.41;
 }
 if(P.z>810.&&P.z<868.&&abs(P.x)<49.&&P.y>389.&&P.y<471.){
 vec3 diff=vec3(mod(P.x+14.5,29.)-14.5,P.y-443.,P.z-859.);
 col+=vec3(1.,.542,.182)*.44*exp(-dot(diff,diff)*.007);
 }
 col+=suncol*vis*spec*pow(nh,metal?63.:76.)*(metal?1.19:1.435);
 if(metal){
  float patina=texture(crag,u*.241).r;
  col*=.929+.131*patina;
  col+=vec3(.087,.056,.018)*smoothstep(.591,.833,patina)*vis;
 }
 if(id==12||id==20){
 vec2 a=P.xz*vec2(.91,2.16);
 vec2 t=vec2(clockt*.85,clockt*.52);
 vec2 offset=vec2(fb(a*.33+t)-.5,fb(a*.7-t)-.5)*(1.-.72*smoothstep(58.,410.,l));
 vec3 wn=normalize(vec3(offset.x*.28,1.,offset.y*.42));
 vec3 rd=reflect(-v,wn);
 vec3 reflection=sky(rd);
 if(id==12&&mir==0){
 vec2 q=vec2(gl_FragCoord.x/res.x,1.-gl_FragCoord.y/res.y)+offset*vec2(.012,.048);
 vec4 r=texture(refl,clamp(q,.001,.999));
 reflection=mix(reflection,r.rgb,r.a);
 }
 col=mix(vec3(.034,.257,.397)*(.6+.4*vis),reflection,.21+.79*pow(1.-sat(dot(v,wn)),3.3));
 col+=suncol*vis*pow(sat(dot(rd,sun)),360.)*2.1;
 }
  if(id==81){
 vec2 q=vec2(dot(P.xz,vec2(-.645567,-.7637)),dot(P.xz,vec2(.7637,-.645567)));
 vec2 a=vec2(q.x*.58-clockt*2.46,q.y*1.83);
 float noise=fb(a)+.3*fb(a*2.3+clockt*.77);
 vec3 rd=reflect(-v,normalize(vec3(.15*(noise-.61),1.,.23*(fb(a*.79+123.)-.5))));
 vec3 ref=sky(rd);
 vec3 bed=mix(vec3(.008,.14,.238),vec3(.055,.507,.637),noise)*(.66+.41*vis);
 col=mix(bed,ref,.13+.56*pow(1.-sat(dot(v,n)),3.2));
 col+=vec3(.693,.973,1.)*smoothstep(.82,1.,noise)*.53+suncol*vis*pow(sat(dot(rd,sun)),275.)*1.8;
 }
 if(id==82){
 float f=fb(vec2((P.x+P.z*.39)*1.76,P.y*.126+clockt*2.31));
 col=mix(vec3(.134,.521,.699),vec3(.964,.994,1.08),smoothstep(.22,.71,f))*mix(.68,1.21,vis);
 }
 float code=1.; vec3 glassLight=vec3(0.);
 if(id==54||id==55){
 vec2 t=vec2(U.x*max(1.,round((abs(n.x)>.7?scale.z:scale.x)/24.)),U.y);
 float b=abs(fract(t.x)-.5);
 float sy=U.y;
 float ar=length(vec2(b,max(0.,sy-.768)*2.37));
 bool opening=id==55||((ar<.466&&sy>.05)&&abs(n.y)<.8);
 if(opening){
 if(id==54&&ar<.428&&sy>.084&&b>.029&&abs(n.y)<.31&&max(abs(n.x),abs(n.z))>.99)code=abs(n.x)>.7?.72:.86;
 float phaseG=fb(P.xz*.011+vec2(.0,P.y*.029));
 vec3 wn=normalize(n+vec3(sin(P.y*.052)*.013,.049+.025*sin(P.x*.123+P.z*.087)+.041*(phaseG-.51),.013*cos(P.y*.049)));
 vec3 r=reflect(-v,wn);
 vec2 w=P.xz+vec2(P.y*.08,P.y*.3);
 r.y+=.012*(fb(w*.19+clockt*.04)-.5);
 float skyY=r.y;
 vec3 origin=r;
 r.y=abs(r.y)*.36+.073;
 vec3 reflc=sky(normalize(r));
 float fres=pow(1.-abs(dot(n,v)),3.);
 vec3 azure=mix(vec3(.037,.224,.401),vec3(.34,.719,.836),smoothstep(-.46,.62,skyY));
 vec3 city=citySky(origin,reflc,1.42+1.84*smoothstep(104.,667.,l));
 reflc=mix(reflc,city,.72+.18*fres);
 if(mir==0&&clockt>143.&&clockt<159.&&id==54&&abs(n.z)>.99&&P.z>1088.&&P.z<1127.){
  vec2 ss=gl_FragCoord.xy/res;
  float ripples=fb(vec2(u.x*.11,u.y*.052)+vec2(clockt*.01,.0))-.5;
  vec4 mirrorCity=texture(refl,ss+vec2(.002*ripples,.006*ripples));
  float cameraWeight=smoothstep(143.,146.,clockt)*(1.-smoothstep(157.,159.,clockt));
  float exact=1.-smoothstep(.1,36.,abs(1097.-P.z));
  float rayWeight=cameraWeight*exact*smoothstep(.14,.94,mirrorCity.a);
  reflc=mix(reflc,mirrorCity.rgb,rayWeight*.722);

 }
 vec3 shadeG=vec3(.022,.111,.182)*pow(sat(1.-skyY),2.)+vec3(.023,.074,.101)*vis;
 col=mix(azure*.45+shadeG*.47,reflc*vec3(.71,.952,1.044),.641+.282*fres);
 col*=.656+.189*vis+.116*fres;
 float streak=fb(vec2((P.x+P.z)*.09,P.y*.018));
 float cloudR=fb((origin.xz/(abs(origin.y)+.16))*4.7+vec2(.016*clockt,.0));
 col=mix(col,vec3(1.019,1.034,.999),.52*smoothstep(.515,.773,cloudR)*smoothstep(-.089,.489,origin.y));
 col*=.914+.16*streak+.046*phaseG;
 col+=vec3(.016,.073,.087)*smoothstep(.56,.84,streak);
 
 vec2 plate=vec2(floor((P.x+P.z)*.155),floor(P.y*.068));float tilt12=no(plate*.93+39.)-.5; vec3 glN=normalize(wn+vec3(tilt12*.033,.018*tilt12,.0));float beam12=sat(dot(reflect(-v,glN),sun));
 col+=vec3(.28,.214,.167)*pow(beam12,11.)*vis;
 col+=vec3(.017,.032,.03)*sin(11.*sy+fb(w*.04)*5.);
 
 if(P.y>280.&&abs(n.y)<.55&&P.z>765.){
 float far=smoothstep(243.,815.,l);
 float face=abs(n.x)>.71?P.z:P.x;
 float rnd=no(vec2(floor((face+12.)/24.),floor(P.y/94.)));
 float skew=fb(vec2(P.x+P.z,P.y)*vec2(.0061,.0022));
 vec3 through=normalize(vec3((skew-.5)*.35+.23*(rnd-.5),.106+.081*(phaseG-.5),.05*(rnd-.5))+n);
 vec3 sight=normalize(reflect(-v,through));
 vec3 card=sun;
 float lit=pow(sat(dot(sight,card)),24.);
 float golddisk=pow(sat(dot(sight,sun)),318.);
 float flash=pow(sat(dot(sight,sun)),124.);
 float p=.33+.61*fb(vec2(face*.12,P.y*.01));
 float window=(id==55?1.:(smoothstep(.027,.072,b)*(1.-smoothstep(.39,.433,ar))*smoothstep(.067,.107,sy)));
 vec3 gleam=vec3(1.,.865,.617)*(golddisk*2.722+flash*.81)*(.063+.937*vis);
 glassLight=(gleam+vec3(.148,.193,.211)*lit)*window*far*p;
 vec3 vault=mix(vec3(.032,.19,.39),vec3(.239,.579,.793),smoothstep(-.15,.76,sight.y));
 float skyBand=fb(sight.xz*3.44+sight.y*4.77+clockt*.009);
 col=mix(col,vault*mix(.564,1.36,skyBand)+vec3(.46,.427,.354)*smoothstep(.514,.741,skyBand),far*.75);
 col*=mix(1.,.78+.335*skew+.158*rnd,far);
 col+=gleam*.12*(1.-far)*vis*window;
 }
 float cutout12=id==55?1.:smoothstep(.03,.068,b)*(1.-smoothstep(.395,.44,ar))*smoothstep(.071,.107,sy);float purity=.49+.96*streak+.27*tilt12; float mirror12=pow(beam12,684.)*1.572+pow(beam12,75.)*.516+pow(beam12,2048.)*4.22; glassLight+=vec3(1.,.79,.421)*vis*cutout12*purity*mirror12*(1.-.34*smoothstep(200.,880.,l));
 
 if(corona>.01){
  vec3 rr=reflect(-v,wn);
  float hot=sat(dot(rr,sun));
  float scatter=pow(sat(dot(-v,sun)),13.);
  
 float sunTrace=pow(beam12,210.);
 float skyPatch=pow(beam12,28.);
 float glassDist=(1.-smoothstep(250.,521.,l))*corona;
 float sheet=fb(vec2((P.x+P.z)*.23,P.y*.018));
 float edgeLight=pow(1.-sat(dot(n,v)),2.);
 col+=vec3(1.,.775,.416)*glassDist*(.28*sunTrace+.132*skyPatch)*(.258+1.13*sheet)*(.28+.72*vis);
 col+=vec3(.112,.126,.133)*glassDist*edgeLight;
 float transmission=pow(sat(dot(-v,sun)),224.);
  float tide=.48+.38*fb(vec2(P.x+P.z,P.y*.31)*.12)+.19*cos(14.*t.x);
  float vertical=fb(vec2((P.x+P.z)*.022,P.y*.019)+rr.xy*3.23);
  vec3 deepGlass=vec3(.019,.172,.35)+vec3(.061,.213,.269)*vertical;
  col=mix(col,deepGlass,.322*corona*(1.-fres));
  col+=vec3(.138,.209,.233)*corona*smoothstep(.489,.83,vertical);
 col+=gild*corona*(.213*pow(hot,22.)*vis+(.182*scatter+.346*transmission)*tide);
  col+=gild*rise*(.13+.303*rim)*tide;
  float prism=smoothstep(.36,.874,sheet);
  float edge=smoothstep(.48,.906,vertical);
  col+=glassDist*vec3(1.,.826,.537)*(.054+.17*prism)*(.29+edge)*(.28+scatter+.33*sunTrace);
 col+=gild*glassDist*.49*pow(beam12,258.)*prism*vis;
  vec2 pane=vec2(t.x*3.,sy*5.);
  vec2 bevel=abs(fract(pane)-.5);
  float fineGlass=(1.-smoothstep(.009,.014+fwidth(pane.x),min(bevel.x,bevel.y)))*(1.-smoothstep(.03,.122,fwidth(pane.x)));
  col+=corona*gild*(.11+.19*rise)*fineGlass;
 }
 float lattice=min(abs(fract(t.x*3.)-.5),abs(fract(t.y*5.)-.5));
 if(id==54){
 float fine=1.-smoothstep(.012,.018+fwidth(t.x)*2.,lattice);
 col=mix(col,vec3(.76,.732,.595),fine*.53);
 vec2 qi=vec2(fract(t.x)-.5,(sy-.768)*2.37);
 float rr=length(qi);
 float width=min(abs(rr-.159),abs(length(vec2(abs(qi.x)-.223,max(.0,qi.y+.096)))-.192));
 float rosette=abs(rr-.091-.024*cos(atan(qi.y,qi.x)*(6.+2.*mod(floor(t.x),3.))));
 float aa=clamp(fwidth(t.x),.002,.072);
 float ornament=(1.-smoothstep(.009,.009+aa,min(width,rosette)))*(1.-smoothstep(.025,.062,aa));
 if(sy>.077)col=mix(col,vec3(.923,.734,.469)*(.59+.48*vis),ornament*(.215+.28*step(.5,fract(scale.x*.092))));
 if(sy<.24&&sy>.079)col=mix(col,vec3(.054,.223,.341),.27*(1.-smoothstep(.079,.24,sy)));
 if(ar>.433||sy<.069||b<.022)col=mix(vec3(.66,.409,.106),vec3(1.32,1.09,.65),vis*.71+.29*pow(nh,3.));
 }
 }else{
 col=tile(palace,vec2(0,0),vec2(t.x*.25,sy))*sqrt(amb*amb+suncol*vis*dp+eastDiffuse);
 }
 }
 if(id==54&&abs(n.y)<.62&&P.z>830.){
 float q=abs(fract(U.x*max(1.,round(((abs(n.x)>.7?scale.z:scale.x)/24.))))-.5);
 float arc=length(vec2(q,max(.0,U.y-.768)*2.37));
 float border=abs(arc-.438);
 float vlen=1.-smoothstep(.004,.009+fwidth(arc),border);
 float lace=1.-smoothstep(.004,.009+fwidth(arc),abs(arc-.406-.012*cos(56.*atan(2.37*(U.y-.768),q))));
 float trim=1.-smoothstep(.005,.009+fwidth(U.y),abs(U.y-.078-.01*cos(38.*q)));
 float orn=max(max(vlen,trim),lace*smoothstep(.712,.769,U.y));
 col=mix(col,vec3(1.,.72,.289)*(.395+.768*vis),orn*(1.-smoothstep(.008,.032,fwidth(arc)))*.91);
 }
 if(id==8&&P.z>840.&&scale.x>17.){
 float f=atan(P.z,P.x);float t=U.x*32.;
 float m=abs(fract(t)-.5);
 float o=length(vec2(m,(U.y-.396)*3.23));
 float k=1.-smoothstep(.022,.025+fwidth(t),abs(o-.19-.034*cos(atan(U.y-.396,m*.3)*6.)));
 col=mix(col,vec3(.962,.737,.368)*(.44+.63*vis),k*.73*(1.-smoothstep(.046,.28,fwidth(t))));
 }
 float haze=1.-exp(-l*.000248*exp(-max(P.y-70.,0.)*.00043));
 float sunset=pow(sat(dot(-v,sun)),5.);
 vec3 air=mix(vec3(.518,.664,.798),vec3(.983,.843,.689),sunset*.58);
 bool ridge=id==22 || (id>=84 && id<=86) || P.z>1350.&&P.y>245.&&P.x< -475.&&id!=69&&id!=70&&!(id>=50&&id<=53);
 if(id==68||id==69||id==70){col*=.88;}
 if(ridge){
  float mist=smoothstep(.23,.74,fb(P.xz*.0042+vec2(clockt*.009,P.y*.008)))*exp(-abs(P.y-394.)*.0068);
  if(id==22||id==84)col*=vec3(.812,.89,.948);
  if(id==85||id==86||P.z>1320.&&id!=22&&id!=84)mist*=.24;
  col=mix(col,vec3(.859,.911,.957),.84*mist);
  air=mix(vec3(.414,.569,.73),vec3(.877,.82,.747),sunset*.65);
  float weight=(id==22||id==84)?smoothstep(101.,353.,P.y):1.;
  haze=mix(haze,1.-exp(-l*.000171),weight);
 }
 if(l>1000.){
 float bank=exp(-abs(P.y-109.)*.006)*smoothstep(1340.,3650.,l);
 haze+=.057*bank*(1.-haze);
 air=mix(air,vec3(.78,.827,.84),smoothstep(1600.,5350.,l)*.43);
 }
 col=mix(col,air,haze);
 if(l>1560.){
 float cloud=fb(P.xz*.0027+.002*P.y+vec2(clockt*.005,0.));
 float cloudline=302.+(cloud-.45)*517.;
 float vapor=exp(-abs(P.y-cloudline)*.0081)*smoothstep(1630.,3460.,l);
 col=mix(col,mix(vec3(.708,.786,.852),vec3(1.,.927,.838),sunset),vapor*.44);
 }
 if(id==55&&n.y>.94){
 vec3 rd=reflect(-v,vec3(0.,1.,0.));
 rd.y=.034+.36*rd.y;
 vec3 g=citySky(reflect(-v,vec3(0.,1.,0.)),sky(normalize(rd)),1.83);
 col=mix(vec3(.05,.29,.42),g*vec3(.72,.98,1.12),.74)*(.7+.3*vis);
 vec2 s=P.xz*.092;
 vec2 grid=abs(fract(s)-.5)/max(fwidth(s),vec2(.00001));
 float line=1.-smoothstep(.18,1.18,min(grid.x,grid.y));
 col=mix(col,vec3(.88,.688,.385),line*.375);
 }
 if(abs(P.z)<24.&&abs(P.x)<54.&&P.y>31.){
  col*=mix(vec3(1.),vec3(.883,.893,.908),smoothstep(31.,45.,P.y));
  if(metal&&abs(P.x)<6.) col*=vec3(.991,.905,.832);
 }
 if(id==55&&P.z>1046.&&P.z<1080.&&abs(P.x)<186.&&abs(n.y)<.2){
 float sector=floor(abs(P.x-55.)/7.221);
 float tint=no(vec2(sector,1.+floor(P.y/36.6)));
 col*=vec3(.79,.847,.902)*(.912+.115*tint);
 glassLight*=.66;
 }
 col+=glassLight;O=vec4(col,id==55&&n.y>.94?.51:(id==19&&P.y>355.&&n.y>.87?.62:code));
}
"""
quadV="""#version 450
out vec2 uv;
void main(){uv=vec2((gl_VertexID<<1)&2,gl_VertexID&2);gl_Position=vec4(uv*2.-1.,0.,1.);}
"""
post='#version 450\n'+std+"""
in vec2 uv;
uniform mat4 ls;
out vec4 O;
layout(binding=19)uniform sampler2D history;
layout(binding=23)uniform sampler2D aureole;
uniform mat4 oldVP;
uniform float blend;
float vapor3(vec3 q){
 float b=floor(q.y);float f=fract(q.y);
 vec2 p=q.xz+vec2(79.,53.)*b;
 return mix(no(p),no(p+vec2(79.,53.)),f*f*(3.-2.*f));
}
float vapormass(vec3 x,float h){
 vec3 q=(x+vec3(clockt*2.1,0.,clockt*1.2))*vec3(.0047,.006,.0052);
 float tufts=vapor3(q*2.83);
 float n=.41*vapor3(q)+.254*tufts+.186*vapor3(q*5.91)+.103*vapor3(q*11.4)+.047*vapor3(q*24.1);
 n+=.17*(no(q.xz*.56)-.52)+.075*(no(q.xz*19.)-.5);
 return smoothstep(.407,.657,n-.00284*(x.y-h));
}
float zd(vec2 u){return .90/(1.000075-texture(dep,u).r);}
void main(){
 vec2 p=uv*2.-1.;vec3 d=normalize(IV*vec3(p,1.));
 float z=zd(uv);
 vec3 c=texture(frame,uv).rgb;
 if(z>10000.)c=sky(d);
 else {
 float mask=texture(frame,uv).a;
 if(mask<.666&&mask>.49){
 bool flatRoof=mask<.67;
 vec3 plane=flatRoof?vec3(0.,1.,0.):(mask<.81?vec3(1.,0.,0.):vec3(0.,0.,1.));
 vec3 dir=reflect(d,plane);
 dir.xz+=.014*(vec2(fb((cam+d*z).xz*.095+clockt*.031),fb((cam+d*z).xz*.072-clockt*.053))-.5);
 vec3 slope=inverse(IV)*dir;
 float lo=.2;
 for(int k=0;k<35;k++){
 float hi=1.22+float(k)*(.73+.358*float(k));
 vec3 side=vec3(p,1.)*z+slope*hi;
 vec2 q=.5+.5*side.xy/side.z;
 if(side.z<0.||any(greaterThan(abs(q-.5),vec2(.5))))break;
 float err=side.z-zd(q);
 if(err>0.&&err<(flatRoof?1.63:.59)*hi+.3){
 for(int m=0;m<5;m++){
 float mid=(lo+hi)*.5;
 side=vec3(p,1.)*z+slope*mid;
 q=.5+.5*side.xy/side.z;
 if(side.z>zd(q))hi=mid;else lo=mid;
 }
 float strength=smoothstep(.0,.098,min(.5-abs(q.x-.5),.5-abs(q.y-.5)))*(1.-smoothstep(241.,442.,hi));
 c=mix(c,texture(frame,q).rgb*vec3(.69,.83,.957),strength*(flatRoof?(mask<.56?.228:.144):.54));
 break;
 }
 lo=hi;
 }
 }
 float oc=0.;
 for(int i=0;i<12;i++){
 float a=float(i)*2.4;
 vec2 q=vec2(cos(a),sin(a))/res*(.8+float(i)*.64);
 float aa=z-zd(uv+q),bb=z-zd(uv-q);
 oc+=sat(min(aa,aa+bb)/(.014*z))*sat(1.-abs(aa)/(.23*z));
 }
 c*=1.-oc*.037;
 float nearAO=0.;
 for(int j=0;j<8;j++){
 float w=2.4*float(j);
 vec2 v=vec2(cos(w),sin(w))/res*(8.+2.8*float(j));
 float a=z-zd(uv+v),b=z-zd(uv-v);
 nearAO+=sat(min(a,a+b)/(.057*z))*sat(1.-abs(a)/(.31*z));
 }
 c*=1.-nearAO*.025;
 float market=smoothstep(58.,68.,clockt)*(1.-smoothstep(84.,91.,clockt));
 float gate=smoothstep(113.,121.,clockt)*(1.-smoothstep(131.,136.,clockt));
 float focus=mix(58.,16.,market)+gate*56.;
 float blur=clamp(max(0.,focus/max(z,.51)-1.)*.62,0.,4.71)+smoothstep(900.,2100.,z)*.92;
 blur*=res.x/3350.;
 if(blur>.4){
 vec3 sum=vec3(0.);
 float weight=.0;
 for(int m=0;m<12;m++){
  float theta=float(m)*2.4;
  vec2 q=uv+vec2(cos(theta),sin(theta))*sqrt((float(m)+1.)/12.)*blur/res;
  vec4 tex=texture(frame,q);
  float k=smoothstep(.0,.9,tex.a)*(1.-smoothstep(.044,.31,abs(zd(q)-z)/max(z,.01)));
  sum+=k*tex.rgb;weight+=k;
 }
 if(weight>1.)c=mix(c,sum/weight,.81*smoothstep(.4,2.4,blur));
 }
 }
 float ss=sat(dot(d,sun));
 
 float rite=zenith();
 vec3 az=inverse(IV)*sun;
 vec2 solar=.5+.5*az.xy/max(.001,az.z);
 float glowSun=0.;
 if(az.z>0.&&all(lessThan(abs(solar-.5),vec2(.56)))){
  float disc=0.;
  for(int i=0;i<12;i++){
    float a=float(i)*2.4;
    vec2 testU=solar+vec2(.005*cos(a),.01*sin(a))*sqrt((float(i)+1.)/12.);
    disc+=smoothstep(3000.,8500.,zd(testU));
  }
  glowSun=disc/12.*(1.-smoothstep(.395,.525,max(abs(solar.x-.5),abs(solar.y-.5))));
  vec2 delta=vec2(2.,1.)*(uv-solar);
  float star=abs(cos(6.*atan(delta.y,delta.x)));
  float r=length(delta);
  vec3 shine=vec3(1.,.713,.348);
  c+=shine*glowSun*(1.+rite*.36)*(.089*exp(-r*6.)+.356*exp(-r*34.)+.336*pow(star,66.)*exp(-r*10.));
  c+=shine*glowSun*.084*exp(-abs(delta.y)*114.-abs(delta.x)*4.8);
  vec2 g=2.*solar-1.;
  vec2 q=vec2(p.x*2.,p.y);
  c+=vec3(.097,.069,.025)*glowSun*smoothstep(.01,.31,length(g))*exp(-39.*length(q+vec2(2.,1.)*g*.614));
 }
 
 c+=vec3(1.,.76,.49)*pow(ss,10.)*(.047+.016*sat(z/380.));
 float travel=min(850.,z*length(IV*vec3(p,1.)));
 vec3 q0=(ls*vec4(cam,1)).xyz*.5+.5;
 vec3 dq=(ls*vec4(d*travel,0)).xyz*.5;
 
 vec3 ebase=(eastVP*vec4(cam,1.)).xyz*.5+.5;
 vec3 eray=(eastVP*vec4(d*travel,.0)).xyz*.5;
 float shaft=0.,mass=0.;
 float density=0.,beam=0.;
 float jitter=no(gl_FragCoord.xy*1.281);
 float godRay=0.;
 float arcMist=(1.-smoothstep(22.,88.,abs(cam.x)))*(1.-smoothstep(170.,251.,cam.z))*smoothstep(-121.,-46.,cam.z);
 arcMist+=.71*(1.-smoothstep(23.,78.,abs(cam.x)))*smoothstep(752.,848.,cam.z)*(1.-smoothstep(947.,998.,cam.z));
 for(int i=0;i<40;i++){
 float k=(float(i)+jitter)/40.;
 vec3 Q=cam+d*(k*travel);
 float mist=exp(-abs(Q.y-22.)*.043)+.41*exp(-abs(Q.y-282.)*.026)+smoothstep(870.,1700.,Q.z)*4.*exp(-abs(Q.y-434.)*.017);
 float cloud=smoothstep(.28,.73,fb(Q.xz*.008+Q.y*.007+clockt*.021));
 float dt=(.192+mist*cloud*3.18);
 density+=dt;
 if(rite>.0){
  vec3 e=ebase+eray*k;
  float thin=(.23+.66*cloud)*exp(-abs(Q.y-637.)*.0048)*exp(-travel*k*.0036);
  float fx=smoothstep(.44,.497,max(abs(e.x-.5),abs(e.y-.5)));
  shaft+=mix(texture(shEast,e),.4,fx)*thin;
  mass+=thin;
 }
 vec3 ms=q0+dq*k;float sunlight=mix(texture(sh,ms),.77,smoothstep(.41,.499,max(abs(ms.x-.5),abs(ms.y-.5))));
 beam+=dt*sunlight;
 if(arcMist>.001){float f=exp(-k*travel*.0197);godRay+=sunlight*(.31+.95*cloud)*f;}
 }
 
 if(rite>.0){
  float angle=sat(dot(sun,d));
  float shine=smoothstep(.072,.88,shaft/max(.01,mass));
  float mist=rite*(1.-exp(-travel*.0076));
  float dispersal=.024+.074*pow(angle,6.)+.084*pow(angle,35.);
  c+=vec3(1.,.749,.405)*mist*shine*dispersal;
  c+=vec3(1.,.74,.356)*rite*.041*pow(angle,9.);
  c*=1.-.048*glowSun;
 }
 float light=beam/max(.01,density);
 float fog=1.-exp(-density*travel*.00000612);
 c=mix(c,mix(vec3(.393,.533,.687),vec3(1.254,1.066,.878),light*light),fog);
 c+=vec3(1.,.744,.462)*(.13+.55*ss*ss)*light*(1.-exp(-travel*.008))*.184;
 float ray=smoothstep(27.,243.,travel)*(.039+.077*ss*ss);
 c+=vec3(1.,.726,.414)*ray*light*light*smoothstep(.41,2.1,1.-light+1.04*ss);

 if(ss>.48 && az.z>0.){
   vec3 Sx=normalize(cross(vec3(0.,1.,0.),sun));
   vec3 Sy=cross(sun,Sx);
   vec2 slope=vec2(dot(d,Sx),dot(d,Sy))/ss;
   float a=length(slope);
   vec2 h=slope/max(.001,a);
   float drift=dot(cam,Sx)*.000064+clockt*.00064;
   vec2 q=vec2(h.x-drift,h.y);
   float gaps=.50*no(q*5.3+vec2(8.79,35.86))+.23*no(q*12.4-vec2(5.21,24.76))+.17*fb(q*11.6+5.)+.10*fb(q*25.6+2.);
   float rays=smoothstep(.324,.728,gaps);
   float sunlit=smoothstep(.045,.235,-h.y)*smoothstep(.05,.166,a)*(1.-smoothstep(.45,1.11,a));
   float haze=smoothstep(55.,740.,travel)*(.17+.83*smoothstep(.10,.86,light));
   float dapple=.48+.74*fb((cam.xz+d.xz*min(z,900.))*.003+vec2(4.3,clockt*.019));
   float energy=sunlit*haze*dapple*(.005+.144*rays)*(.49+.51*glowSun);
   c+=vec3(1.,.828,.513)*energy;
   c*=1.-.064*(1.-rays)*sunlit*haze;
   c+=vec3(.056,.044,.015)*glowSun*exp(-3.8*a);
 }
 
 
 if(arcMist>.001){
  float nearBeam=clamp(godRay*travel/40.,0.,43.);
  float halo=(1.-exp(-nearBeam*.0098))*arcMist;
  c=mix(c,vec3(1.09,.928,.701),halo*.32);
  c+=vec3(1.,.755,.435)*halo*.117;
 }
 
 if((clockt<12.65 || cam.y>495.)&&d.y<-.008){
 float dist=z*length(IV*vec3(p,1.));
 bool intro=clockt<12.65;
 float height=intro?459.:321.;
 float fore=max(0.,(cam.y-height-138.)/-d.y);
 float back=min(min(dist,6290.),(cam.y-height+142.)/-d.y);
 float stepL=max(0.,(back-fore)/48.);
 float Tr=1.;vec3 milky=vec3(0.);
 if(back>fore){
 for(int i=0;i<48;i++){
  vec3 q=cam+d*(fore+(float(i)+.06+.88*fract(jitter+.61803*float(i)))*stepL);
  float m=vapormass(q,height);
  if(m>.005){
   float a=1.-exp(-m*m*stepL*.067);
   float occlusion=vapormass(q+sun*28.,height)*.6+vapormass(q+sun*78.,height)*.4;
 float light=exp(-2.27*occlusion);
   float heightK=smoothstep(height-110.,height+92.,q.y);
   vec3 ray=mix(vec3(.288,.408,.562),vec3(1.24,1.157,1.067),clamp(.065+.42*light+.486*heightK,.0,1.));
   ray+=vec3(.13,.09,.065)*pow(sat(dot(-d,sun)),3.)*light;
   milky+=a*Tr*ray;Tr*=1.-a;
   if(Tr<.017)break;
  }
 }
 float strength=smoothstep(.012,.115,-d.y)*(intro?.975:smoothstep(495.,763.,cam.y)*smoothstep(1150.,2100.,dist));
 c=mix(c,milky+c*Tr,strength);
 }
 }
 vec3 bloom=vec3(0.);
 float lodBias=max(-2.,log2(res.x/3200.));
 for(int i=0;i<6;i++){
 float m=float(i)+lodBias;
 vec2 off=vec2(.88,.88)*exp2(m)/res;
 bloom+=.25*(textureLod(aureole,uv+off,m).rgb+textureLod(aureole,uv-off,m).rgb+textureLod(aureole,uv+off*vec2(1.,-1.),m).rgb+textureLod(aureole,uv-off*vec2(1.,-1.),m).rgb);
 }
 c+=bloom*vec3(.025,.019,.013)*(1.+rite*.34)*(clockt<24.?.82:1.);
 vec3 highlights=vec3(0.);
 for(int j=0;j<5;j++){
 float offset=1.71*exp2(float(j)+lodBias);
 vec2 x=vec2(offset*3.3,0.)/res;
 vec2 y=vec2(0.,offset*.95)/res;
 float level=float(j)+lodBias;
 highlights+=.25*(textureLod(aureole,uv+x,level).rgb+textureLod(aureole,uv-x,level).rgb+textureLod(aureole,uv+y,level).rgb+textureLod(aureole,uv-y,level).rgb);
 }
 c+=vec3(.099,.073,.039)*max(highlights-1.08,0.);
 
 vec2 px=1./res;
 if(z<520.&&z>9.){
 vec3 avg=(texture(frame,uv+vec2(px.x,0)).rgb+texture(frame,uv-vec2(px.x,0)).rgb+texture(frame,uv+vec2(0,px.y)).rgb+texture(frame,uv-vec2(0,px.y)).rgb)*.25;
 c+=.163*clamp(texture(frame,uv).rgb-avg,vec3(-.157),vec3(.157));
 }
 if(clockt<24.)c*=vec3(.988,.966,.941);
 float dawn=1.-smoothstep(0.,29.,clockt);
 float evening=smoothstep(151.,179.,clockt);
 float glimmer=pow(sat(dot(d,sun)),4.);
 c=mix(c,c*vec3(1.12,.89,.83)+vec3(.012,.012,.05),dawn*.21);
 c+=vec3(1.1,.604,.235)*evening*(.012+.105*glimmer);
 c*=mix(vec3(1.),vec3(1.05,.974,.89),evening);
 c=max(c,vec3(.0));
 float L=dot(c,vec3(.2126,.7152,.0722));
 vec3 warm=vec3(1.065,1.002,.915);
 vec3 cool=vec3(.784,.954,1.168);
 vec3 balanced=c*mix(cool,warm,smoothstep(.08,.89,L));
 c=mix(vec3(L),balanced,.876);c=(c-vec3(.39))*1.037+vec3(.39);
 c*=1.-.089*dot(p,p)*.5;
 float glare=dot(c,vec3(.267,.64,.093));
 float toe=max(.0,glare-.684);
 c*=1.-.115*toe/(.29+toe)*(1.-smoothstep(1.55,3.2,glare));
 c*=mix(vec3(.996,.994,1.012),vec3(1.002,.998,.993),smoothstep(.289,1.1,glare));
 c=max(c,.0);
 vec3 f=pow(c,vec3(2.1))*1.055;
 f=f*(1.99*f+.269)/(f*(1.867*f+.765)+.246);
 c=pow(max(vec3(.0),f),vec3(.48));
 c=mix(c,vec3(.039,.071,.094)+c*.94,.62*(1.-smoothstep(.0,.43,L)));
 c+=vec3(.015,.006,0.)*smoothstep(.47,.97,L);
 float lum=dot(c,vec3(.226,.688,.086));
 c=mix(c,vec3(lum),.058);
 c=clamp((c-.404)*(1.124-.042*rite)+.368,.0,1.);
 c=c*(1.-.015*dot(p,p))+vec3(.008,.012,.023)*pow(1.-c,vec3(3.));
 vec3 world=cam+IV*vec3(p,1.)*min(z,6000.);
 vec4 clip=oldVP*vec4(world,1.);
 vec2 prev=clip.xy/clip.w*.5+.5;
 vec4 old=texture(history,prev);
 if(blend>0. && clip.w>0. && all(greaterThan(prev,vec2(.0))) && all(lessThan(prev,vec2(1.))) && abs(old.a-min(clip.w,6000.))<max(.13,z*.021)){
 float k=mix(.273,.776,smoothstep(4.,36.,z));
 float delta=mix(.055,.143,smoothstep(5.,47.,z));
 c=mix(c,clamp(old.rgb,c-delta,c+delta),blend*k);
 }
 O=vec4(c,min(z,6000.));
}
"""

path=np.array([
[0,468,261,-870,33,206,199,42,0],
[12,280,252,-956,-149,185,201,38,0],
[18,363,235,-733,-90,162,172,42,1],
[24,354,157,-503,-104,137,144,45,1],
[29,317,42,-38,135,25,39,52,2],
[34,153,14,-80,17,25,2,54,-2],
[37,79,9,-96,-7,10,-92,56,-1],
[40,0,5.7,-102,-108,8,-102,58,0],
[43,-66,10,-111,-133,17,-37,55,4],
[47,-129,31,-168,-96,39,-42,54,3],
[52,-87,51,-251,0,36,0,52,0],
[54,-49,49,-233,-10,45,-139,47,-1],
[56,-9,40,-232,0,36,16,52,-2],
[60,0,23,-146,0,39,6,56,0],
[64,0,17,-48,0,27,55,60,0],
[68,0,17.8,11,0,19.5,48,60,0],
[69.5,.5,17.65,21,4.5,18.6,37,56,-1],
[71.55,1.03,18.06,28,8.93,17.43,35.4,51,-1],
[73.6,0.56,19.16,37,5.24,20.08,47,56,0],
[75,-.42,20.24,45,-5.7,21.04,56.4,57,1],
[76,-0.93,21.93,49,-7.31,21.21,55.82,53,0],
[77.9,-1.2,23.97,65,-2.19,29.5,81,57,0],
[80,-.3,28.55,82,-4.7,38.9,116,57,1],
[84,.7,35.41,111,1,48,152,59,0],
[87,1.2,45.5,143,0,60,192,57,-1],
[90,7,102,189,132,102,279,53,-3],
[94,67,194,247,315,76,305,53,-2],
[99,238,90,262,309,68,288,47,0],
[101.5,302,79,260,339,68,276,44,1],
[102.6,322,84,259,359,69,281,46,1],
[104.7,366,136,309,387,99,388,56,2],
[106.8,318,155,370,267,126,426,49,-2],
[108.84,285,144,407,258,129,425,49,0],
[111.45,221,175,429,101,166,472,54,1],
[115,167,287,569,37,382,869,53,-2],
[121,76,352,649,28,410,830,55,-1],
[124.8,31,393,704,5,434,866,53,0],
[127.55,5,426,751,0,473,915,54,0],
[133,-6,485,854,0,555,1060,55,0],
[138,2,489,948,0,579,1094,57,0],
[143,30,527,984,60,598,1094,58,-1],
[146.8,111,565,956,142,567,1080,48,-2],
[152,278,607,971,440,611,1142,54,-2],
[157,481,660,981,565,657,1249,54,1],
[162,690,774,1053,457,796,1390,54,2],
[168,938,932,1256,188,862,1399,55,3],
[174,1045,1106,1624,139,923,1281,59,2],
[180,1014,1247,2028,96,813,1082,59,0],
],float)
dirs=path[:,4:7]-path[:,1:4]
path[:,4:7]=dirs/np.linalg.norm(dirs,axis=1)[:,None]
def route(t):
 i=max(0,min(len(path)-2,np.searchsorted(path[:,0],t)-1))
 a,b,d,e=path[max(0,i-1)],path[i],path[i+1],path[min(i+2,len(path)-1)]
 dt=d[0]-b[0];u=(t-b[0])/dt
 q=b+(d-b)*(3-2*u)*u*u+dt*u*(1-u)*((1-u)*(d-a)/(d[0]-a[0])-u*(e-b)/(e[0]-b[0]))
 return q[1:4],q[4:7],q[7],q[8]*pi/180

mainpath=path
wall=np.array([
[0,-1028,836,1208,-1799,583,1763,44,-1],
[5,-1177,808,1413,-1775,622,1750,44,-1],
[10,-1323,784,1575,-1778,603,1726,47,2],
[15,-1480,735,1673,-1981,504,1680,49,1]],float)
d=wall[:,4:7]-wall[:,1:4];wall[:,4:7]=d/np.linalg.norm(d,axis=1)[:,None]
stream=[]
def frame(t,s,u,h,aim,b,y,fov=52,roll=0):
 def place(s,u):return [-320-.64557*s+.7637*u,714-.7637*s-.64557*u]
 x,z=place(s,u);xx,zz=place(aim,b)
 stream.append([t,x,h,z,xx,y,zz,fov,roll])
frame(24,154,46,322,-37,0,304,47)
frame(28,341,207,285,151,0,229,52,-2)
frame(33,537,208,196,522,0,124,54,-2)
frame(37,626,118,147,743,0,80,58,0)
frame(41,770,28,111,1038,0,42,53,2)
frame(45,938,13,78,1240,0,41,55,1)
frame(49,1139,55,134,1553,0,19,54,0)
stream=np.array(stream,float)
d=stream[:,4:7]-stream[:,1:4];stream[:,4:7]=d/np.linalg.norm(d,axis=1)[:,None]
stream0=stream
stream=[]
stream.append([43,-1252,12.55,-194,-1235,10.73,-189,43,-.57])
stream.append([44.7,-1257,15.89,-195,-1202,14,-178,47,0])
frame(46.6,1322,-166,41,1108,8,55,52,0)
frame(49,1338,-187,126,855,16,153,49,1)
stream=np.array(stream,float)
d=stream[:,4:7]-stream[:,1:4];stream[:,4:7]=d/np.linalg.norm(d,axis=1)[:,None]
country=stream
stream=stream0
route1=route
def route(t):
 global path
 path=wall if t<12.65 else country if 43<=t<49 else stream if 24<=t<43 else mainpath
 return route1(t)

W,H=3840,1920
def prog(v,f):
 pr=gl('CreateProgram',I)()
 for t,src in [(35633,v),(35632,f)]:
  h=gl('CreateShader',I,I)(t)
  gl('ShaderSource',None,I,I,P,P)(h,1,c.byref(S(src.encode())),None)
  gl('CompileShader',None,I)(h)
  b=c.create_string_buffer(4096)
  gl('GetShaderInfoLog',None,I,I,P,P)(h,4096,None,b)
  if b.value:print(b.value,flush=True)
  gl('AttachShader',None,I,I)(pr,h)
 gl('LinkProgram',None,I)(pr)
 gl('GetProgramInfoLog',None,I,I,P,P)(pr,4096,None,b)
 if b.value:print(b.value,flush=True)
 return pr
main=prog(vert,frag);shade=prog(vert,'''#version 450
in vec2 U;
flat in int id;
layout(binding=26)uniform sampler2D branches;
layout(binding=12)uniform sampler2D grove;
void main(){
 if(id>=77&&id<=80){
 vec2 x=vec2((float((id-77)%2)+.017+.966*U.x)*.5,id<79?.011+.428*(1.-U.y):.458+.529*(1.-U.y));
 vec3 f=texture(branches,x).rgb;
 if(min(f.r,f.b)-f.g>.39)discard;
 }
 if(id>=50 && id<=53) {
 vec2 x=(vec2((id-50)%2,(id-50)/2)+vec2(U.x,1.-U.y)*.986+.007)*.5;
 vec3 c=texture(grove,x).rgb;
 if(min(c.r,c.b)-c.g>.15)discard;
 }
}''');fx=prog(quadV,post)
halo=prog(quadV,'#version 450\n'+std+"""
in vec2 uv;out vec4 O;
void main(){
 vec4 f=texture(frame,uv);vec3 c=f.rgb;
 if(f.a<.01)c=sky(normalize(IV*vec3(uv*2.-1.,1.)));
 float power=dot(c,vec3(.272,.61,.118));
 O=vec4(min(c,vec3(2.))*smoothstep(.715,1.24,power)*min(power,2.),1.);
}
""")
def gen(n):
 i=I();gl('Gen'+n,None,I,P)(1,c.byref(i));return i.value
def use(p,**kw):
 gl('UseProgram',None,I)(p)
 for k,v in kw.items():
  j=gl('GetUniformLocation',I,I,S)(p,k.encode())
  if j==-1:continue
  if type(v)==int:gl('Uniform1i',None,I,I)(j,v)
  elif np.ndim(v)==2:
   a=np.ascontiguousarray(v,dtype='f')
   gl('UniformMatrix%dfv'%len(a),None,I,I,I,P)(j,1,1,a.ctypes.data)
  else:
   a=np.atleast_1d(v).astype('f');gl('Uniform%dfv'%len(a),None,I,I,P)(j,1,a.ctypes.data)
bind=gl('BindVertexArray',None,I);draw=gl('DrawArraysInstanced',None,I,I,I,I)
batches=[]
for k,(buf,inst) in objs.items():
 if not len(inst):continue
 vao=gen('VertexArrays');bind(vao)
 for i,dat,dims in [(0,buf,[3,3,2]),(3,inst,[3,3,3,3,4])]:
  b=np.ascontiguousarray(dat,dtype='f')
  gl('BindBuffer',None,I,I)(34962,gen('Buffers'))
  gl('BufferData',None,I,c.c_size_t,P,I)(34962,b.nbytes,b.ctypes.data,35044)
  for j,q in enumerate(dims):
   gl('EnableVertexAttribArray',None,I)(i+j)
   gl('VertexAttribPointer',None,I,I,I,I,I,P)(i+j,q,5126,0,sum(dims)*4,sum(dims[:j])*4)
   if i:gl('VertexAttribDivisor',None,I,I)(i+j,1)
 batches.append((vao,len(buf),len(inst),k))
def paint(shadow=False,tm=60):
 for v,n,m,k in batches:
  if k in ('grassfield','ewes') and not 34.<tm<53.:continue
  if k in ("swift","fruit") and not 47<tm<95:continue
  if shadow and k in ('fruit','swift','cart','courser','ewes','grassfield','crowd','mnt','peak','panel','gull','robe','tunic','court','cloak'):continue
  if k=="crowd" and not 12.65<tm<115:continue
  if k in ("tunic","robe","court","cloak") and (tm<12.65 or tm>133):continue
  bind(v);draw(4,0,n,m)
def tex(i,w,h,depth=False,im=None):
 gl('ActiveTexture',None,I)(33984+i)
 t=gen('Textures');gl('BindTexture',None,I,I)(3553,t)
 fmt=36012 if depth else (34842 if im is None else 32856)
 gl('TexImage2D',None,I,I,I,I,I,I,I,I,P)(3553,0,fmt,w,h,0,6402 if depth else 6408,5126 if im is None else 5121,None if im is None else im.ctypes.data)
 def par(k,v):gl('TexParameteri',None,I,I,I)(3553,k,v)
 par(10241,9987 if im is not None else 9728 if i==5 else 9729);par(10240,9729)
 if im is not None:
  gl('GenerateMipmap',None,I)(3553);par(34046,16)
 else:par(10242,33071);par(10243,33071)
 if i in (2,18,22):par(34892,34894);par(34893,515)
 return t
folder=r'人设图/新版油画_第一轮/Garthra-三维游览-v1-'
for i,k in enumerate(['建筑材质','圣像镶嵌画材质']):
 im=np.asarray(Image.open(folder+k+'-参考候选.png').convert('RGBA'))
 tex(i,im.shape[1],im.shape[0],False,im)
for i,k in enumerate(['帝国狮鹫纹章-v2','圣三角纹章-独立-v1','圣三角纹章-纯净版-v1']):
 im=np.asarray(Image.open('人设图/纹章设计/'+k+'.png').convert('RGBA'))
 tex(9+i,im.shape[1],im.shape[0],False,im)
for i,k in enumerate(['树冠','群峰天光','廊柱石雕']):
 im=np.asarray(Image.open(folder.replace('-v1-','-v2-')+k+'-材质候选.png').convert('RGBA'))
 tex(12+i,im.shape[1],im.shape[0],False,im)
for i,k in enumerate(['市集','铺面']):
 im=np.asarray(Image.open(folder.replace('-v1-','-v3-')+k+'-材质候选.png').convert('RGBA'))
 tex(16+i,im.shape[1],im.shape[0],False,im)
tex(3,256,256,False,rng.integers(0,256,(256,256,4),dtype='uint8'))
im=np.asarray(Image.open(r'人设图/新版油画_第一轮/Garthra-三维游览-v6-石材窗饰与织锦-材质候选.png').convert('RGBA'))
tex(24,im.shape[1],im.shape[0],False,im)
for tid,source in [(25,r'人设图/新版油画_第一轮/Garthra-三维游览-v6-行人面部-材质候选.png'),(26,r'人设图/新版油画_第一轮/Garthra-三维游览-v6-枝叶与垂花-材质候选.png')]:
 im=np.asarray(Image.open(source).convert('RGBA'))
 tex(tid,im.shape[1],im.shape[0],False,im)
T=36160
bf=gl('BindFramebuffer',None,I,I)
for tid,filename in enumerate(["人设图/新版油画_第一轮/Garthra-三维游览-v8-九幅下城壁画-材质候选.png","人设图/新版油画_第一轮/Garthra-三维游览-v8-尼安特宫织金旗-材质候选.png","人设图/新版油画_第一轮/Garthra-三维游览-v8-rock_face_03_diff-材质候选.jpg","人设图/新版油画_第一轮/Garthra-三维游览-v8-rock_face_03_nor_gl-材质候选.jpg","人设图/新版油画_第一轮/Garthra-三维游览-v8-marble_01_diff-材质候选.jpg"],27):
 im=np.asarray(Image.open(filename).convert('RGBA'));tex(tid,im.shape[1],im.shape[0],False,im)
def target(i,w,h,dep):
 b=gen('Framebuffers');bf(T,b)
 for q,a in [(i,36064),(dep,36096)]:
  if q!=None:gl('FramebufferTexture2D',None,I,I,I,I,I)(T,a,3553,tex(q,w,h,a==36096),0)
 if i==None:gl('DrawBuffer',None,I)(0);gl('ReadBuffer',None,I)(0)
 assert gl('CheckFramebufferStatus',I,I)(T)==36053
 return b,w,h
def begin(t):
 b,w,h=t;bf(T,b);gl('Viewport',None,I,I,I,I)(0,0,w,h);gl('Clear',None,I)(16640)
en=gl('Enable',None,I);dis=gl('Disable',None,I)
shadow=target(None,8192,8192,2);full=target(4,W,H,5);mirror=target(6,W//2,H//2,7);out=target(8,W,H,None)
def unit(v):return v/np.linalg.norm(v)
def basis(d,a=0):
 f=unit(np.array(d));r=unit(np.cross([0,1,0],f));u=np.cross(f,r)
 return np.array([r*cos(a)+u*sin(a),u*cos(a)-r*sin(a),f])
def view(m,eye):
 return np.vstack([np.column_stack([m,-m@eye]),[0,0,0,1]])
sun=unit(np.array([.082,.351,-.941]))
ls=np.diag([1/1640,1/1330,1/3550,1])@view(basis(-sun),[0,331,658])
en(2929);begin(shadow);use(shade,vp=ls);paint(True)
A=35866;gl('ActiveTexture',None,I)(33984+15)
array=gen('Textures');gl('BindTexture',None,I,I)(A,array)
sz=3072
gl('TexStorage3D',None,I,I,I,I,I,I)(A,1,33190,sz,sz,16)
for k,v in [(10241,9729),(10240,9729),(10242,33071),(10243,33071),(34892,34894),(34893,515)]:gl('TexParameteri',None,I,I,I)(A,k,v)
fbo=gen('Framebuffers');bf(T,fbo)
gl('DrawBuffer',None,I)(0);gl('ReadBuffer',None,I)(0)
for i in range(16):
 angle=i*2.4
 D=unit(np.array([cos(angle),.145+(i+.5)**1.7*.019,sin(angle)]))
 Ls=np.diag([1/1080,1/1050,1/2300,1])@view(basis(-D),[0,80,427])
 gl('FramebufferTextureLayer',None,I,I,I,I,I)(T,36096,array,0,i)
 begin((fbo,sz,sz));use(shade,vp=Ls);paint(True)
 use(main,**{'proj[%d]'%i:Ls,'S[%d]'%i:D})
walkLS=np.diag([1/165,1/235,1/420,1])@view(basis(-sun),[0,36,60])
mob=target(None,4096,4096,18)
use(main,walkLS=walkLS)
# Static world probes
gl('ActiveTexture',None,I)(33984+20)
envcube=gen('Textures');gl('BindTexture',None,I,I)(A,envcube)
size=1024
gl('TexStorage3D',None,I,I,I,I,I,I)(A,10,34842,size,size,18)
for k,v in [(10241,9987),(10240,9729),(10242,33071),(10243,33071)]:gl('TexParameteri',None,I,I,I)(A,k,v)
aux=target(21,size,size,22)
prj=np.array([[1,0,0,0],[0,1,0,0],[0,0,1.00015,-1.800135],[0,0,1,0]])
for j,loc in enumerate([[0.,523.,931.],[309.,607.,985.],[606.,749.,1082.]]):
 for i,look in enumerate([(1,0,0),(-1,0,0),(0,1,0),(0,-1,0),(0,0,1),(0,0,-1)]):
  rot=basis(look) if not look[1] else np.array([[1,0,0],[0,0,-look[1]],look])
  begin(aux);use(main,vp=prj@view(rot,loc),ls=ls,cam=loc,sun=sun,clockt=146.,res=[size,size],mir=2)
  paint(tm=146)
  gl('ActiveTexture',None,I)(33984+20)
  gl('CopyTexSubImage3D',None,I,I,I,I,I,I,I,I,I)(A,0,0,0,j*6+i,0,0,size,size)
gl('GenerateMipmap',None,I)(A)
glow=target(23,W//2,H//2,None)
gl('TexParameteri',None,I,I,I)(3553,10241,9987)
gl('GenerateMipmap',None,I)(3553)
history=tex(19,W,H)
last=None
step=0
newSun=sun
eastVP=np.diag([1/930,1/810,1/2260,1])@view(basis(-newSun),[211,534,1160])
eastshadow=target(None,8192,8192,22)
en(2929);begin(eastshadow);use(shade,vp=eastVP,clockt=151.);paint(True)
use(main,eastVP=eastVP);use(fx,eastVP=eastVP)
qroute=route
def route(t):
 e,f,F,r=qroute(t)
 def curve(v):v=np.clip(v,0.,1.);return v*v*(3-2*v)
 if 35<t<43:
  k=curve((t-35.)/7.9)
  f=unit(f)*(1-k)+np.array([-.542,.082,-.834])*k
  return e,f,F+5.4*k,r
 if t>164.:
  k=curve((t-164)/11.63)
  e=e+np.array([-229.,-97.,95.])*k
  f=unit(f)*(1-k)+np.array([-.558,.062,-.83])*k
  f[1]+=.090*curve((t-165)/7.5)*(1-curve((t-172.3)/5.85))
  return e,f,F+4.58*k,r
 return e,f,F,r




def render(t):
 global step,last




 eye,fwd,fov,roll=route(t)
 h=math.tan(fov*pi/360);w=h*W/H
 pr=np.array([[1/w,0,0,0],[0,1/h,0,0],[0,0,1.00015,-1.800135],[0,0,1,0]])
 cont=last is not None and 0<t-last[0]<.05 and (last[0]<12.65)==(t<12.65)
 if cont and any(last[0]<cut<=t for cut in (24.,43.,49.)):cont=False
 step=(step+1)%12 if cont else 0
 if cont:
  jx,jy=[(-3,2),(.5,-3.5),(3,1.5),(-1.5,-3.5),(-2.5,2.5),(3.5,.5),(1.,3.),(-3.5,-.5),(2.5,-2.5),(-3.,-2.),(2.,-.5),(.5,3.5)][step]
  pr[0,2]=jx*.25/W;pr[1,2]=jy*.25/H
 rot=basis(fwd,roll)
 en(2929)
 if 40<t<133:
  activeLS=walkLS if t<111 else np.diag([1/54,1/82,1/142,1])@view(basis(-sun),[0,385,805])
  if 63<t<90:activeLS=np.diag([1/53,1/132,1/330,1])@view(basis(-sun),[0,37,83])
  if 90<t<108:activeLS=np.diag([1/149,1/62,1/209,1])@view(basis(-sun),[324,69,275])
  if 105<t<113:activeLS=np.diag([1/126,1/95,1/274,1])@view(basis(-sun),[236,134,425])
  if 42.97<t<49.1:activeLS=np.diag([1/96,1/87,1/155,1])@view(basis(-sun),[-1210,10,-190])
  use(main,walkLS=activeLS)
  begin(mob);use(shade,clockt=float(t),vp=activeLS)
  for v,n,m,k in batches:
   if k in ('ewes','fruit','swift','cart','courser','robe','tunic','court','cloak'):bind(v);draw(4,0,n,m)
 if (t>10 and t<65) or t>159:
  begin(mirror);flip=np.diag([1,-1,1])
  use(main,vp=pr@view(flip@rot@flip,flip@eye),ls=ls,cam=flip@eye,sun=sun,clockt=float(t),res=[W,H],mir=1)
  paint(tm=t)
 if 143<t<159:
  begin(mirror);flip=np.diag([1,1,-1]);glassEye=flip@eye+np.array([0.,0.,2194.])
  use(main,vp=pr@view(rot@flip,glassEye),ls=ls,cam=glassEye,sun=sun,clockt=float(t),res=[W,H],mir=3)
  paint(tm=t)
 begin(full)
 use(main,vp=pr@view(rot,eye),ls=ls,cam=eye,sun=sun,clockt=float(t),res=[W,H],mir=0)
 paint(tm=t)
 begin(glow);dis(2929)
 use(halo,cam=eye,IV=rot.T@np.diag([w,h,1.]),sun=sun,clockt=float(t))
 draw(4,0,3,1)
 gl('ActiveTexture',None,I)(33984+23)
 gl('GenerateMipmap',None,I)(3553)
 begin(out)
 use(fx,cam=eye,ls=ls,IV=rot.T@np.array([[w,0,-w*pr[0,2]],[0,h,-h*pr[1,2]],[0,0,1.]]),oldVP=last[1] if cont else np.eye(4),blend=float(cont),sun=sun,clockt=float(t),res=[W,H])
 draw(4,0,3,1)
 last=t,pr@view(rot,eye)
 gl('ActiveTexture',None,I)(33984+19);gl('BindTexture',None,I,I)(3553,history)
 gl('CopyTexSubImage2D',None,I,I,I,I,I,I,I,I)(3553,0,0,0,0,0,W,H)
 f=np.empty((H,W,3),dtype='uint8')
 gl('ReadPixels',None,I,I,I,I,I,I,P)(0,0,W,H,32992,5121,f.ctypes.data)
 return f[::-1]

# 通过项目入口传入场景、输出文件、首帧、总帧数和可选的预览配乐。
output = sys.argv[2]
first, count = map(int, sys.argv[3:5])
preview = len(sys.argv) > 5
vf = ('vflip,scale=3840:1920:flags=bicubic:out_color_matrix=bt709,'
      'format=yuv420p,fade=t=in:st=0:d=1.6,fade=t=out:st=177:d=3')
args = ['ffmpeg', '-n', '-loglevel', 'error', '-f', 'rawvideo', '-pix_fmt', 'bgr24',
        '-s', f'{W}x{H}', '-r', '30', '-i', '-']
if preview:
    args += ['-ss', str(first / 30), '-i', sys.argv[5], '-map', '0:v', '-map', '1:a',
             '-c:a', 'aac', '-ar', '48000', '-b:a', '320k', '-metadata', 'comment=Choral recordings by The Tudor Consort • CC BY 3.0 https://creativecommons.org/licenses/by/3.0/ • Excerpted, restored, retuned in part, mixed with an original symphonic arrangement and synchronized to picture. G. P. da Palestrina – Sanctus (Missa Sicut lilium inter spinas) https://commons.wikimedia.org/wiki/File:The_Tudor_Consort_-_05_-_Palestrina_-_Sanctus_Osanna_I_Benedictus_Osanna_II_-_Missa_Sicut_lilium_inter_spinas.ogg • Alleluia – Pascha Nostrum https://commons.wikimedia.org/wiki/File:The_Tudor_Consort_-_08_-_Alleluia_-_Pascha_Nostrum.ogg • D. Scarlatti – Amen (Stabat Mater) https://commons.wikimedia.org/wiki/File:The_Tudor_Consort_-_10_-_Amen.ogg • VSCO 2 CE – Versilian Studios / Sam Gossner, Ivy Audio / Simon Dalzell (CC0) https://github.com/sgossner/VSCO-2-CE']
    vf = f'setpts=PTS+{first},' + vf + ',setpts=PTS-STARTPTS'
else:
    args += ['-an']
args += ['-vf', vf, '-c:v', 'h264_nvenc', '-preset', 'p6', '-tune', 'hq', '-rc', 'vbr',
         '-cq', '16', '-b:v', '52M', '-maxrate', '111M', '-bufsize', '156M',
         '-spatial-aq', '1', '-temporal-aq', '1', '-g', '90', '-colorspace', 'bt709',
         '-color_primaries', 'bt709', '-color_trc', 'bt709', '-metadata', 'title=伽尔撒 · 众城之君主',
         '-movflags', '+faststart', '-t', str(count / 30)]
if not preview:
    args += ['-metadata', 'comment=莫莱希尔传说 · 皇都三维游览 v13']
args.append(output)
ff=sp.Popen(args,stdin=sp.PIPE)
start=time.time()
for i in range(first, first + count):
 t=i/30.
 span=.0024 if (24<=t<49 or 56<t<112 or 140<t<166) else .0041
 if 103.5<t<107.5:span=.00183


 a=render(t+.00725-.5*span)[::-1]
 b=render(t+.00725)[::-1]
 c1=render(t+.00725+.5*span)[::-1]
 cv2.addWeighted(a,.5,c1,.5,0,dst=a);cv2.addWeighted(a,.667,b,.333,0,dst=a)
 ff.stdin.write(memoryview(a))
 if i%300==299:print(i+1,round(time.time()-start,1),flush=True)
ff.stdin.close()
if ff.wait(): raise SystemExit(ff.returncode)
print('Done',gl('GetError',I)())
