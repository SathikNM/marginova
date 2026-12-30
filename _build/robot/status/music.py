# python3 music.py OUT.wav : 10 seconds of light music made here from sine waves. The bright chord lands as the gold piece does, at 6.0 s.
import sys, numpy as np, wave
SR=48000; N=SR*10; out=np.zeros((N+SR*2,2)); rng=np.random.default_rng(3)
hz=lambda m:440*2**((m-69)/12)
def add(x,t,g,pan=0):
    i=int(t*SR); x=x[:len(out)-i]; out[i:i+len(x),0]+=x*g*(1-pan)**.5; out[i:i+len(x),1]+=x*g*(1+pan)**.5
def pluck(m,d=.9):
    t=np.arange(int(d*SR))/SR; f=hz(m); return (np.sin(2*np.pi*f*t)*np.exp(-t*6)+.35*np.sin(2*np.pi*f*4*t)*np.exp(-t*22)+.18*np.sin(2*np.pi*f*2*t)*np.exp(-t*9))*np.minimum(1,t*600)
def pad(ms,d):
    t=np.arange(int(d*SR))/SR; e=np.minimum(1,t/.25)*np.minimum(1,(d-t)/.4); return sum(np.sin(2*np.pi*hz(m)*k*t+m)*(.5 if k==1 else .16) for m in ms for k in(1,1.003))*e/len(ms)
def bass(m,d=.42):
    t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*hz(m)*t)+.3*np.sin(4*np.pi*hz(m)*t))*np.exp(-t*4)*np.minimum(1,t*300)
def kick():
    t=np.arange(int(.22*SR))/SR; return np.sin(2*np.pi*(48*t+ 9*(1-np.exp(-t*32))))*np.exp(-t*17)
def tick(d=.05):
    t=np.arange(int(d*SR))/SR; x=rng.normal(size=len(t)); return np.diff(x,prepend=0)*np.exp(-t*90)
bars=[(38,[62,66,69,74]),(35,[59,62,66,71]),(31,[59,62,67,71]),(38,[62,66,69,74]),(38,[62,66,69,74])]
for b,(r,v) in enumerate(bars):
    t0=b*2; add(pad(v,2.15 if b<4 else 2.4),t0,.16)
    if b<4 or 1:
        for i,k in enumerate([0,2,1,3,2,1,3,2]):
            if b==4 and i>4: break
            add(pluck(v[k]+12),t0+i*.25,.17+.05*(i%4==0),(-.35,.35)[i%2])
    if b:
        for o in([0,.75,1,1.5] if b<4 else [0]): add(bass(r+12 if r<35 else r),t0+o,.3)
        for o in([0,.5,1,1.5] if b<4 else [0]): add(kick(),t0+o,.42)
        if b<4:
            for o in(.25,.75,1.25,1.75): add(tick(),t0+o,.05,.2)
for i,m in enumerate([78,81,86,90]): add(pluck(m,1.6),6+i*.05,.2,(-.4,.4)[i%2])          # the piece lands
for i in range(3): add(pluck(95+i*2,.5),6.75+i*.17,.1,.4)                                 # coins
t=np.arange(int(.55*SR))/SR; add(np.convolve(rng.normal(size=len(t)),np.ones(9)/9,'same')*(t/.55)**2,5.45,.12)  # lift
for i,m in enumerate([74,78,81,86]): add(pluck(m,1.8),9+i*.02,.16)
out=out[:N]; out[-int(.35*SR):]*=np.linspace(1,0,int(.35*SR))[:,None]; out=np.tanh(out*1.5); out*=.8/np.abs(out).max()
w=wave.open(sys.argv[1],'wb'); w.setnchannels(2); w.setsampwidth(2); w.setframerate(SR); w.writeframes((out*32767).astype('<i2').tobytes()); w.close()
