"""Local editing, synthetic Foley and output checks. Only standard Python + FFmpeg."""
import array
import json
import math
import os
import random
import shutil
import subprocess
import sys
import wave
from pathlib import Path


def tool(name):
    path = shutil.which(name)
    if path:
        return path
    if os.name == "nt" and name == "blender":
        root = Path(os.environ.get("ProgramFiles", "C:/Program Files"))/"Blender Foundation"
        paths = sorted(root.glob("Blender */blender.exe"))
        if paths:
            return str(paths[-1])
    raise RuntimeError(f"{name} bulunamadı. Kurulumu ve PATH ayarını kontrol et.")


def write(file, data):
    file.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")


def ff(*args):
    subprocess.run([tool("ffmpeg"), "-nostdin", "-loglevel", "error", "-y", *map(str,args)],check=True)


def check(path, duration=None):
    data = json.loads(subprocess.check_output([tool("ffprobe"), "-v", "error", "-show_streams",
                                               "-show_format", "-of", "json", str(path)]))
    video = next(x for x in data["streams"] if x["codec_type"]=="video")
    seconds = float(video.get("duration",data["format"]["duration"]))
    if seconds<=0 or (duration and abs(seconds-duration)>.09):
        raise ValueError(f"Beklenmeyen süre {seconds}")
    ff("-xerror","-i",path,"-f","null","-")
    return dict(seconds=seconds, width=video["width"], height=video["height"],
                fps=video["avg_frame_rate"], frames=video.get("nb_frames"),
                audio=any(x["codec_type"]=="audio" for x in data["streams"]))


def sound(path, duration, clicks):
    rng = random.Random(83)
    sr=44100
    buf=array.array("h")
    pi2=2*math.pi
    idx=0
    active=[]
    for k in range(round(sr*duration)):
        t=k/sr
        if idx<len(clicks) and t>=clicks[idx]:
            active.append((t,idx/max(1,len(clicks)-1),rng.uniform(560,855),idx))
            idx+=1
        while active and active[0][0] < t-.35:
            active.pop(0)
        fade=min(1,t*2,(duration-t)*1.55)
        hum=sum(math.sin(pi2*t*f) for f in (65.406,98,130.81,164.81,196.4))*.018
        roll=0 if not clicks else min(1,t/clicks[0])**2*max(0,min(1,1-(t-clicks[0])*6))
        base=hum+.042*roll*(math.sin(pi2*(52*t+21*t*t))+rng.uniform(-1,1)*.5)
        left=right=base
        for start,pan,f,i in active:
            u=t-start
            hit=.24*math.exp(-35*u)*math.sin(pi2*f*u)
            hit+=.19*math.exp(-58*u)*math.sin(pi2*f*2.54*u)
            hit+=.36*math.exp(-170*u)*rng.uniform(-1,1)
            hit+=.24*math.exp(-22*u)*math.sin(pi2*(85 if i==0 else 209)*u)
            left+=hit*(.95-.43*pan)
            right+=hit*(.52+.43*pan)
        buf.extend((int(30000*math.tanh(fade*left)),int(30000*math.tanh(fade*right))))
    if sys.byteorder!="little":
        buf.byteswap()
    with wave.open(str(path),"wb") as wav:
        wav.setparams((2,2,sr,0,"NONE","NONE"))
        wav.writeframes(buf.tobytes())


ENCODE=["-c:v","libx264","-crf","16","-preset","medium","-pix_fmt","yuv420p","-movflags","+faststart"]


def encode(out, job):
    info=json.loads((out/"physics.json").read_text())
    sound(out/"ses.wav",job["duration"],info["clicks"])
    filters="format=yuv444p,median=radius=1,nlmeans=s=12:p=5:r=9,gblur=sigma=0.55,unsharp=5:5:0.45"
    if job["samples"]>=32:
        filters="format=yuv444p,nlmeans=s=6:p=5:r=9,unsharp=5:5:0.3"
    target=out/"film.mp4"
    ff("-framerate",24,"-i",out/"%05d.png","-i",out/"ses.wav","-vf",filters,
       *ENCODE,"-c:a","aac","-b:a","192k","-t",job["duration"],target)
    stats=check(target,job["duration"])
    if not stats["audio"] or int(stats["frames"])!=job["frames"]:
        raise ValueError("Eksik ses veya kare")
    write(out/"kontrol.json",stats)
    print(target,stats)


def assemble(clips, durations, out):
    if not clips or len(clips)!=len(durations):
        raise ValueError("Plan ile klip sayısı eşleşmiyor")
    out.mkdir(exist_ok=True,parents=True)
    inputs=[]
    filters=[]
    for i,(clip,d) in enumerate(zip(clips,durations)):
        src=check(clip)["seconds"]
        if src < d*.75:
            raise ValueError(f"{clip} planlanan {d} saniye için fazla kısa")
        inputs.extend(["-i",clip])
        filters.append(f"[{i}:v]setpts=PTS-STARTPTS,fps=24,scale=1280:720:force_original_aspect_ratio=decrease,"
                       f"pad=1280:720:(ow-iw)/2:(oh-ih)/2,setsar=1,format=yuv420p,"
                       f"tpad=stop_mode=clone:stop_duration=1,trim=duration={d},setpts=PTS-STARTPTS[v{i}]")
    filters.append("".join(f"[v{i}]" for i in range(len(clips)))+f"concat=n={len(clips)}:v=1:a=0,settb=expr=1/24,setpts=N[out]")
    target=out/"montaj.mp4"
    ff(*inputs,"-filter_complex",";".join(filters),"-map","[out]","-r",24,*ENCODE,target)
    write(out/"kontrol.json",check(target,sum(durations)))
    print(target)


def compare(a,b,target):
    d=max(check(a)["seconds"],check(b)["seconds"])
    panels=[f"[{i}:v]setpts=PTS-STARTPTS,fps=24,scale=640:360:force_original_aspect_ratio=decrease,"
            f"pad=640:360:(ow-iw)/2:(oh-ih)/2,setsar=1,tpad=stop_mode=clone:stop_duration={d+1},trim=end_frame={round(d*24)}[p{i}]" for i in range(2)]
    ff("-i",a,"-i",b,"-filter_complex",";".join(panels+["[p0][p1]hstack=inputs=2[out]"]),
       "-map","[out]","-frames:v",round(24*d),*ENCODE,target)
    print(target,check(target,d))
