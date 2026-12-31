import numpy as np,mido,subprocess,soundfile as sf,json
from scipy.signal import butter,sosfilt
SR=48000;END=41;N=SR*END;rng=np.random.default_rng(4)
filt=lambda x,f,k='low',o=2:sosfilt(butter(o,f,k,fs=SR,output='sos'),x,axis=0)
TR={}
def n(k,p,t,d,v):TR.setdefault(k,[]).append((t,p,d,int(np.clip(v,1,127))))
D=(38,[62,66,69,74]);A=(33,[61,64,69,73]);Bm=(35,[62,66,71,74]);G=(31,[62,67,71,74]);Em=(40,[59,64,67,71])
# sneaky opening, bars start on odd seconds
for i,(t,p) in enumerate([(0,50),(.5,57),(1,59),(1.5,57),(2,54),(2.5,57),(3,59),(3.5,62)]): n('pizz',p,t,.2,88);n('pizz',p+12,t+.25,.15,60);n('snap',37,t+.5 if i%2 else t+.5,.1,60 if i%2==0 else 0)
for i,(t,p) in enumerate([(4,47),(4.5,54),(5,50),(5.5,47),(6,45),(6.25,49),(6.5,52)]): n('pizz',p,t,.2,84);n('pizz',p+12,t,.2,60)
for p in(59,62,66):n('str',p,4,2,44)
for p in(57,61,64):n('str',p,6,.9,58)
seq={7:D,9:A,11:Bm,13:G,15:D,17:A,19:D,21:G,23:Bm,25:G,27:D,29:A,31:Bm,33:G,35:D,37:A,39:D}
for t0,(r,v) in seq.items():
    calm=t0 in(31,);end=t0==39;big=t0>=35 or t0 in(7,29)
    if end:
        for p in v+[78,81]:n('ep',p,39,2.2,88);n('brass',p,39,.5,84);n('str',p,39,2.4,62)
        n('bass',38,39,1.5,110);n('dr',49,39,2,100);n('dr',36,39,.2,120)
        for i,p in enumerate([74,78,81,86,90,93]):n('glock',p,39+i*.06,.6,84)
        continue
    for o,l in((0,.3),(.75,.2),(1.25,.3)): 
        for p in v:n('ep',p,t0+o+rng.uniform(0,.006),l,78 if not calm else 58)
    if not calm:
        for o in(.5,1.0,1.75):
            for p in v[1:]:n('clav',p+0,t0+o,.09,66)
    for o,p in((0,r),(.375,r),(.75,r+12),(1.0,r),(1.375,r+7),(1.75,r+12)):n('bass',p if p>30 else p+12,t0+o,.2,108)
    for i in range(4):
        b=t0+i*.5;n('dr',36,b,.1,118)
        if i%2:n('dr',39,b,.1,104);n('dr',38,b,.1,70)
        n('dr',42,b,.05,62);n('dr',46 if big else 42,b+.25,.12,74);n('dr',42,b+.125,.05,38);n('dr',42,b+.375,.05,42)
    if t0 in(23,33):
        for i in range(8):n('dr',38,t0+1.5+i*.0625,.05,52+i*8)
    if t0 in(7,11,19,25,31,35):n('dr',49,t0,1.5,96)
    for i,k in enumerate([0,2,3,2,1,3,2,3]):n('mar',v[k]+12,t0+i*.25,.2,56+14*(i%4==0) if not calm else 44)
    if big:
        for p in v[1:]:n('brass',p,t0,.18,86);n('brass',p,t0+.75,.18,80)
        for p in v:n('str',p+12,t0,1.95,54)
for b,p in [(35,78),(35.5,81),(36,86),(37,83),(37.5,81),(38,85),(38.5,88)]:n('lead',p,b,.45,72)
prog=dict(pizz=45,str=48,ep=4,clav=7,bass=38,brass=61,mar=12,glock=9,lead=80)
gain=dict(pizz=1.1,snap=.9,str=.5,ep=.75,clav=.35,bass=.85,brass=.4,mar=.6,glock=.5,lead=.22,dr=.95);mx=np.zeros((N,2))
import concurrent.futures as cf
def ren(k):
    mf=mido.MidiFile(ticks_per_beat=960);tk=mido.MidiTrack();mf.tracks.append(tk);tk.append(mido.MetaMessage('set_tempo',tempo=500000));ch=9 if k in('dr','snap') else 0
    if ch==0:tk.append(mido.Message('program_change',program=prog[k],channel=0))
    ev=[]
    for t,p,d,v in TR[k]:
        if v<2:continue
        ev+=[(t,1,p,v),(t+d,0,p,0)]
    ev.sort(key=lambda e:(e[0],e[1]));c=0
    for t,o,p,v in ev:
        a=int(round(t*1920));tk.append(mido.Message('note_on' if o else 'note_off',note=p,velocity=v,channel=ch,time=a-c));c=a
    mf.save(f'm-{k}.mid');subprocess.run(['fluidsynth','-ni','-g','.6','-r','48000','-R','0' if k in('bass','dr') else '1','-F',f'm-{k}.wav','/usr/share/sounds/sf2/FluidR3_GM.sf2',f'm-{k}.mid'],check=True,capture_output=True)
    return k,sf.read(f'm-{k}.wav')[0]
with cf.ThreadPoolExecutor(4) as ex:
    for k,x in ex.map(ren,TR):
        x=x[:N];y=np.zeros((N,2));y[:len(x)]=x;rms=np.sqrt((y[np.abs(y).max(1)>.002]**2).mean());y*=.1/rms*gain[k]
        if k=='bass':y=filt(y,1800)
        mx+=y
t=np.arange(N)/SR
pump=np.where((t>7)&(t<39),1-.3*np.exp(-((t)%.5)*11),1);mx*=pump[:,None]
# effects
fx=np.zeros((N,2))
def add(x,a,g,pan=0):
    i=int(a*SR);x=x[:max(0,N-i)];fx[i:i+len(x),0]+=x*g*(1-pan)**.5;fx[i:i+len(x),1]+=x*g*(1+pan)**.5
T=lambda d:np.arange(int(d*SR))/SR
def whoosh(a,d=.45,g=.3):
    u=T(d);x=rng.normal(size=len(u));e=np.sin(np.pi*(u/d)**1.6)**2;lo=filt(x,900);hi=filt(x,[1500,6000],'band');add((lo*(1-u/d)*2+hi*(u/d))*e,a-d*.55,g*.5)
def popp(a,f=520,g=.3,pan=0):u=T(.11);add(np.sin(2*np.pi*(f*u+f*3.2*u*u))*np.exp(-u*34)*np.minimum(1,u*900),a,g,pan)
def coin(a,g=.12,pan=0,f=1):
    u=T(.5);add((np.sin(2*np.pi*1975*f*u)*(u<.07)+np.sin(2*np.pi*2637*f*u)*(u>=.07)*np.exp(-(u-.07)*9))*.6+.3*np.sin(2*np.pi*5274*f*u)*np.exp(-u*22),a,g,pan)
def beep(a,fs,g=.12):
    for i,f in enumerate(fs):u=T(.075);add((np.sin(2*np.pi*f*u)+.3*np.sin(4*np.pi*f*u))*np.sin(np.pi*u/.075)**.6,a+i*.08,g)
def knock(a):u=T(.12);add(np.sin(2*np.pi*260*u)*np.exp(-u*45)+.6*np.sin(2*np.pi*1900*u)*np.exp(-u*90),a,.55)
def thud(a,g=.6):u=T(.35);add(np.sin(2*np.pi*(52*u+7*(1-np.exp(-u*30))))*np.exp(-u*12),a,g);x=rng.normal(size=int(.12*SR));add(filt(x,2500)*np.exp(-T(.12)*40)[:len(x)],a,g*.4)
def shine(a):[add(np.sin(2*np.pi*f*T(1))*np.exp(-T(1)*5),a+i*.045,.07,(-.5,.5)[i%2]) for i,f in enumerate([1175,1480,1760,2349,2960,3520])]
for a in(.12,.42):knock(a)
for a in(4.05,6.95,11,19,25.45,31.4,34.8):whoosh(a)
for i in range(5):popp(1.97+i*.2,420+i*70,.25,(-.6,.6,-.6,.6,0)[i])
for i in range(4):popp(4.32+i*.13,380+i*110,.22,-.4)
for i in range(9):coin(5.2+i*.13,.09,.5,1.25-i*.05)
u=T(1.0);add(filt(rng.normal(size=len(u)),[800,7000],'band')*(u)**2.2,5.95,.16)
beep(6.98,[880,1175,1568]);popp(9.25,500);popp(11.38,420,.3,-.4)
W=json.load(open('data.json'))['words'];w=lambda q,i:[x for x in W if x[0]==q][i][2]
for i,j in enumerate((1,3,5)):popp(w('a2',j)-.1,480+i*90,.32,(-.5,0,.5)[i]);
coin(w('a2',8)-.1,.14);beep(19.35,[440,330],.13);thud(20.95);shine(21.0);popp(21.52,460)
for i in range(8):popp(22.75+i*.15,170,.22,(-.2,.2)[i%2])
shine(24.95);popp(24.27,520)
for i in range(14):popp(25.62+i*.055,360+i*38,.13,rng.uniform(-.7,.7))
thud(26.5,.35);thud(29.85,.55);shine(29.95);coin(30.78,.16);whoosh(32.1,.6,.35);popp(32.5,300,.3,.5)
for i,j in enumerate((5,6,7)):beep(w('t1',j)+.02,[1318+i*180],.13)
x=rng.normal(size=int(.09*SR));add(filt(x,[900,5000],'band')*np.exp(-T(.09)*50),33.98,.9)
for i in range(3):thud(35.02+i*.16,.35)
thud(35.97,.75);shine(36.0);
for i in range(16):coin(38.95+i*.075,.05,rng.uniform(-.7,.7),rng.uniform(.9,1.3))
v,_=sf.read('voice.wav');v=v[:N];v[int(37.7*SR):]=0;v=filt(v,110,'high');v=v+.35*filt(v,3200,'high')
env=np.sqrt(np.convolve(v[::48]**2,np.ones(80)/80,'same'));k=np.clip(env/.05,0,1);k=np.convolve(k,np.hanning(260)/np.hanning(260).sum(),'same');k=np.interp(np.arange(N),np.arange(len(k))*48,k)
rv=np.sqrt((v[np.abs(v)>.02]**2).mean());v*=.17/rv
rm=np.sqrt((mx[7*SR:39*SR]**2).mean());mx*=.1/rm;mx*=(1-.55*k)[:,None]
o=mx+fx*.55*(1-.25*k)[:,None]+v[:,None]
o=np.tanh(o*1.15);f=int(.5*SR);o[-f:]*=np.linspace(1,0,f)[:,None]**1.5
sf.write('mix0.wav',o,SR);print('voice over bed dB while speaking',20*np.log10(.17/np.sqrt(((mx+fx*.4)[k>.8]**2).mean())))
subprocess.run('ffmpeg -v error -y -i mix0.wav -af loudnorm=I=-14:TP=-1.2:LRA=9 -ar 48000 mix.wav',shell=True)
