import numpy as np, wave
# Original score and band-limited wind, no samples.
import sys
seconds=int(sys.argv[1])
sr=44100
t=np.arange(seconds*sr)/sr
rng=np.random.default_rng(80)
y=np.zeros((2,len(t)))
def mix(mono, pan=.5):
    y[0]+=mono*np.sqrt(1-pan)
    y[1]+=mono*np.sqrt(pan)
def pluck(time,note,amp,pan,sustain):
    x=np.maximum(t-time,0)
    f=440*2**((note-69)/12)
    env=(1-np.exp(-x*45))*np.exp(-x/sustain)
    ph=x*2*np.pi*f
    snd=np.sin(ph)+.42*np.sin(ph*1.002)+.24*np.sin(ph*2.002)*np.exp(-x*1.7)+.13*np.sin(ph*3.01)*np.exp(-x*3)
    mix(amp*env*snd,pan)
for bar,notes in enumerate([[38,45,54,61,64,69],[35,42,54,57,62,66],[31,38,50,59,62,69],[33,40,52,57,61,64],[38,45,54,62,64,69]]):
    for j,n in enumerate(notes):
        pluck((3*bar+.245*j)*seconds/15,n,.093 if j<2 else .045,.27+.41*(j%2),2.1)
for at,note in [(1.49,76),(2.2,73),(3.66,69),(4.52,71),(6.42,74),(7.21,76),(8.41,81),(9.02,78),(10.44,76),(11.22,73),(12.02,74)]:
    pluck(at*seconds/15,note,.057,.45,1.22)
    pluck(at*seconds/15+.362,note,.016,.78,.94)
for pan in [.11,.89]:
    for hz,amp in [(710,.026),(5900,.0075),(140,.055)]:
        noise=np.interp(t,np.arange(seconds*hz+1)/hz,rng.normal(size=seconds*hz+1))
        fire=np.clip((t-5.38*seconds/15)*6,0,1)*np.clip((8.0*seconds/15-t)*3,0,1)
        if sys.argv[2]!='valley': fire=.2+.15*np.sin(t*2)
        mix(noise*amp*(.09+.65*fire+.13*np.cos(.66*t)**2),pan)
if sys.argv[2]=="cafe":
    # Glass on porcelain, and two tones as the door swings open.
    for at,f,pan,g in [(5.89,1960,.22,.08),(8.17,2217,.77,.075),(7.79,987,.49,.049),(7.95,1318,.51,.037)]:
        x=np.maximum(0,t-at)
        mix(g*(1-np.exp(-x*1600))*np.exp(-x*(10 if f>1800 else 4))*
            (np.sin(2*np.pi*f*x)+.46*np.sin(2*np.pi*2.37*f*x)),pan)
for delay,g in [(.19,.17),(.284,.11),(.432,.087)]:
    i=int(sr*delay)
    y[:,i:]+=y[::-1,:-i]*g
y*=np.minimum(1,t/.4)*np.minimum(1,(seconds-t)/min(1.35,seconds/4))
with wave.open('ses.wav','wb') as w:
    w.setparams((2,2,sr,0,'NONE',''))
    w.writeframes((y.T*26800/np.max(abs(y))).astype('<i2').tobytes())
