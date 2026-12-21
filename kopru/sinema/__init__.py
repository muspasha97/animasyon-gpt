"""Build a bounded scene with a trusted renderer. No prompt or executable source as input."""
import json
import os
from pathlib import Path
import subprocess
import tempfile
import sys

ROOT = Path(__file__).resolve().parent
options = dict(world="valley sea road rail launch stage", light="dawn day sunset night",
               paint="red blue gold pink green white black", lens="film close wide orbit", pace="slow normal fast")


def check(ok):
    if not ok:
        raise ValueError("Geçersiz 3B sahne")


def validate(plan):
    check(set(plan) == set(options) | {"type", "seconds", "objects"} and plan["type"] == "cinema")
    for k, choices in options.items():
        check(plan[k] in choices.split())
    check(type(plan["seconds"]) is int and 2 <= plan["seconds"] <= 20)
    check(type(plan["objects"]) is list and len(plan["objects"]) <= 32)
    check(plan["world"] != "stage" or len(plan["objects"])>0)
    for item in plan["objects"]:
        check(type(item) is dict and set(item) == {"shape","color","motion","x","y","z","w","h","d","dx","dy","dz"})
        check(item["shape"] in ("box","sphere","cylinder","cone") and item["color"] in options["paint"].split())
        check(item["motion"] in ("still","spin","arc","float","roll"))
        for key in "x y z dx dy dz w h d".split():
            lo,hi = (1,120) if key in ("w","h","d") else (-150,150)
            check(type(item[key]) is int and lo <= item[key] <= hi)
    return plan


def build(plan, folder):
    if plan.get("type")=="cafe":
        check(plan=={"type":"cafe","seconds":15})
        script=[ROOT/"shoot.cjs",json.dumps(plan),"./cafe.cjs"]
    else:
        validate(plan)
        script=[ROOT/"vadi.cjs",json.dumps(plan)]
    sec = plan["seconds"]
    with tempfile.TemporaryDirectory() as tmp:
        run = lambda cmd, **kw: subprocess.run(cmd, cwd=tmp, check=True, timeout=160, **kw)
        with open(Path(tmp)/"scene.bin", "wb") as out:
            run(["node", *script], stdout=out)
        run(["g++","-O3","-ffast-math","-fopenmp","-std=c++17",ROOT/"cekim.cpp","-o","render"])
        return encode(folder,tmp,sec,plan.get("world","cafe"),["./render","1920","1080"])


def encode(folder,tmp,sec,world,command):
    from motor import media
    target=(folder/"film.mp4").resolve()
    subprocess.run([sys.executable,ROOT/"ses.py",str(sec),world],cwd=tmp,check=True,timeout=120)
    with open(Path(tmp)/"scene.bin","rb") as src, subprocess.Popen(
        command,cwd=tmp,stdin=src,stdout=subprocess.PIPE,
        env={**os.environ,"OMP_NUM_THREADS":"3"}) as renderer:
        try:
            subprocess.run([media.tool("ffmpeg"),"-nostdin","-v","error","-y","-f","rawvideo","-s","1920x1080",
                "-framerate","24","-pix_fmt","rgb24","-i","pipe:0","-i","ses.wav","-vf",
                f"scale=1280:720:flags=lanczos,fade=in:d=0.18,fade=out:st={sec-.35}:d=0.35",
                "-frames:v",str(sec*24),"-threads","3","-c:v","libx264","-pix_fmt","yuv420p","-crf","17","-preset","fast",
                "-c:a","aac","-b:a","160k","-movflags","+faststart",target],
                cwd=tmp,stdin=renderer.stdout,check=True,timeout=1000)
        finally:
            renderer.stdout.close()
        check(renderer.wait(timeout=15)==0)
    info = media.check(target,sec)
    check(info["audio"] and int(info["frames"]) == sec*24 and target.stat().st_size < 48_000_000)
    media.write(folder/"kontrol.json",info)
    return info
