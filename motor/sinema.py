"""Encode illustrated films straight into a video pipe, with an original stereo score."""
import subprocess
import wave
import argparse
from pathlib import Path
from .arsiv import Studio, FILMS
from . import media

def soundtrack(key,seconds,wav):
    import numpy as np
    sr=44100
    rng=np.random.default_rng(44)
    t=np.arange(round(seconds*sr))/sr
    tau=np.pi*2
    noise=rng.standard_normal(t.size)
    wind=np.convolve(noise,np.ones(120)/120,mode="same")
    a=wind*(.13+.045*np.sin(t*2))
    def tone(start,hz,gain,decay=1.5,rough=0):
        pos=int(start*sr)
        u=t[:max(0,min(t.size-pos,int(sr*4*decay)))]
        if len(u)==0:return
        env=np.exp(-u/decay)*(1-np.exp(-u*160))
        a[pos:pos+len(u)]+=gain*env*(np.sin(u*tau*hz)+.29*np.sin(u*tau*hz*2.001)+rough*noise[:len(u)])
    def rhythm(start,end,dt,hz,gain):
        for z in np.arange(start,end,dt):
            tone(z,hz*rng.uniform(.94,1.06),gain,.055,.42)
    if key not in ["iyi-uykular","isiga-dogru","besiktas-zaferi"]:
        notes=[0,7,12,16,14,7,9,4,0,12,16,19,21,16,12,9]
        root=[146.83,164.81,196,174.61,220][list(FILMS).index(key)%5]
        beat=.44 if key=="gezgin-ve-sandik" else .76
        for i,z in enumerate(np.arange(.15,seconds,beat)):
            tone(z,root*2**(notes[i%16]/12),.075,.71)
            if i%4==0:tone(z,root*.5*(1 if i%8==0 else .75),.083,2.5)
    if key=="kirmizi-araba-yol":
        a+=(.05*np.sin(tau*(67*t+6*np.cos(1.5*t)))+.04*noise)*(.65+.32*np.sin(.7*t))
        a+=wind*np.exp(-((t-9.5)/.53)**2)*.7
        rhythm(9.3,9.63,.24,74,.22)
    if key=="kiyi":
        rhythm(0,8,.42,98,.12)
        for z in [1,1.17,5.8]:tone(z,982,.12,.42)
    if key=="sabah-sisi":
        for z in np.arange(4.6,14,1.65):
            a+=wind*.68*np.exp(-((t-z)/.3)**2)
            tone(z,120,.05,.17,.14)
    if key=="fener-adasi":
        for i in range(6):tone(i*.62+.51,196*2**(i/5),.12,.24)
        tone(5,1318,.13,.95)
    if key in ["gezgin-ve-sandik","ilk-deneme"]:
        if key.startswith("gezgin"):rhythm(.45,9,.45,122,.125)
        for i,j in enumerate([0,4,7,12,16,19]):tone((11.1 if key.startswith("gezgin") else 13.2)+i*.15,523*2**(j/12),.13,.55)
    if key=="iyi-uykular":
        a+=noise*.005
        for z in [1.95,4.8,5.98,7.9]:a+=noise*.019*np.exp(-((t-z)/.19)**2)
        for j in range(110):tone(rng.random()*seconds,rng.integers(280,1200),rng.uniform(.008,.05),.008,.61)
    if key=="isiga-dogru":
        a+=noise*.029
        for z in rng.uniform(0,seconds,120):tone(z,rng.uniform(850,1680),.023,.034,.13)
    if key=="karli-daglar":rhythm(7,13,.51,117,.123)
    if key=="manzara-penceresi":rhythm(3,13,.63,111,.11)
    if key=="sonbahar-parki":a+=noise*.019*(.65+.35*np.sin(2*t))
    if key=="besiktas-zaferi":
        a+=np.convolve(noise,np.ones(13)/13,mode="same")*(.12+.38/(1+np.exp(-10*(t-9.55))))
        tone(8.44,98,.32,.14,.2)
        for z in (9.8,10.04,11.1):tone(z,2380,.097,.14)
        for i in range(18):tone(9.57+i*.04,196+rng.normal()*9,.012,4)
    a*=np.clip(np.minimum(t,seconds-t)*2.8,0,1)
    stereo=np.stack([a,np.roll(a,19)],axis=1)
    with wave.open(str(wav),"wb") as f:
        f.setparams((2,2,sr,0,"NONE","NONE"))
        f.writeframes((30000*np.tanh(stereo*1.5)).astype("<i2").tobytes())


def film(key,folder,quality="hd",progress=print):
    name,seconds,fps=FILMS[key]
    folder=Path(folder)
    folder.mkdir(parents=True,exist_ok=True)
    wav=folder/"ses.wav"
    target=folder/"film.mp4"
    soundtrack(key,seconds,wav)
    size="960:540" if quality=="hizli" else "1280:720"
    cmd=[media.tool("ffmpeg"),"-v","error","-y","-f","rawvideo","-pix_fmt","rgb24","-s:v","1280x720","-r",str(fps),
         "-i","pipe:0","-i",str(wav),"-vf",f"scale={size}:flags=lanczos,format=yuv420p","-threads","3",*media.ENCODE,
         "-preset","veryfast","-c:a","aac","-b:a","160k","-t",str(seconds),str(target)]
    total=round(fps*seconds)
    with subprocess.Popen(cmd,stdin=subprocess.PIPE) as proc:
        for frame in range(total):
            if frame%24==0:progress(f"{name} · {frame}/{total} kare")
            proc.stdin.write(Studio(frame/fps).frame(key).tobytes())
        proc.stdin.close()
        if proc.wait()!=0:raise RuntimeError("Video kodlanamadı.")
    wav.unlink()
    result=media.check(target,seconds)
    if not result["audio"] or int(result["frames"])!=total:raise ValueError("Eksik kare veya ses")
    media.write(folder/"kontrol.json",result)
    return result

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("isim",choices=list(FILMS))
    parser.add_argument("--hizli",action="store_true")
    args=parser.parse_args()
    print(film(args.isim,Path("cikti")/"arsiv"/args.isim,"hizli" if args.hizli else "hd"))
