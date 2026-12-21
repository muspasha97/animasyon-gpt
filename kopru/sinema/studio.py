"""Ephemeral production of model-authored scenes. Never execute them on the runner."""
import base64
import io
import json
from pathlib import Path
import shutil
import subprocess as sp
import tempfile
from PIL import Image, ImageChops, ImageStat
from . import ROOT, check, encode

IMAGE = "kare-set:local"
LIMIT = 200_000_000
SAMPLES = (.05,.23,.42,.60,.77,.94)


def prepare(tmp):
    # Build before requesting any billable work. No checkout, Git or workflow tokens inside.
    ctx=tmp/"set"
    ctx.mkdir()
    for f in ("three.cjs","actors.cjs","set.cjs","shoot.cjs"):
        shutil.copyfile(ROOT/f,ctx/f)
    sp.run(["g++","-std=c++17","-O3","-ffast-math","-fopenmp","-static",ROOT/"cekim.cpp","-o",ctx/"render"],
           check=True,timeout=100)
    (ctx/"Dockerfile").write_text("FROM node:22-bookworm-slim\nWORKDIR /app\nCOPY . .\nUSER 65534:65534\n")
    sp.run(["docker","build","--network=none","-q","-t",IMAGE,"."],cwd=ctx,check=True,timeout=180)


def sandbox(seconds,*cmd):
    return ["docker","run","--rm","-i","--network=none","--read-only","--log-driver=none",
            "--user=65534:65534","--cap-drop=ALL","--security-opt=no-new-privileges",
            "--tmpfs=/tmp:rw,noexec,nosuid,nodev,size=4m,mode=1777","--pids-limit=48",
            "--memory=1024m","--memory-swap=1024m","--cpus=2","--ulimit=core=0",
            "--env=OMP_NUM_THREADS=2","--entrypoint=/usr/bin/timeout",IMAGE,"-k","2",str(seconds),*cmd]


def preview(tmp,source,sec):
    check(isinstance(source,str) and len(source.encode())<=60000)
    scene=tmp/"scene.bin"
    # No shell interpolation of generated source. Binary and renderer are mutually isolated.
    cmd=sandbox(50,"sh","-ec",'cat >/tmp/shot.cjs; exec node /app/shoot.cjs "$1" /tmp/shot.cjs',
                "kare",json.dumps({"seconds":sec}))
    with scene.open("wb") as out:
        sp.run(["prlimit","--fsize="+str(LIMIT),"--",*cmd],input=source.encode(),stdout=out,
               stderr=sp.DEVNULL,timeout=65,check=True)
    check(32<scene.stat().st_size<LIMIT)
    frames=[str(round((sec*24-1)*f)) for f in SAMPLES]
    with scene.open("rb") as src:
        data=sp.run(sandbox(40,"/app/render","640","360",*frames),stdin=src,
                    stdout=sp.PIPE,stderr=sp.DEVNULL,check=True,timeout=60).stdout
    return board(data)


def board(data):
    n=640*360*3
    check(len(data)==n*len(SAMPLES))
    images=[]
    last=None
    changed=0
    for offset in range(0,len(data),n):
        frame=Image.frombytes("RGB",(640,360),data[offset:offset+n])
        gray=frame.convert("L").resize((128,72))
        if ImageStat.Stat(gray).stddev[0]<6:
            return []
        if last is not None and ImageStat.Stat(ImageChops.difference(gray,last)).mean[0]>1.1:
            changed+=1
        last=gray
        with io.BytesIO() as buf:
            frame.save(buf,"JPEG",quality=82)
            images.append(base64.b64encode(buf.getvalue()).decode("ascii"))
    return images if changed>=2 else []


def produce(plan,folder,request):
    from ..film import validate
    check(validate(plan)["type"]=="astra")
    sec=plan["seconds"]
    folder.mkdir(parents=True,exist_ok=True)
    with tempfile.TemporaryDirectory() as scratch:
        tmp=Path(scratch)
        prepare(tmp)
        result=request({"stage":"write"})
        for stage in ("review","verify"):
            check(result["decision"]=="replace")
            try:
                images=preview(tmp,result["code"],sec)
                failure="" if images else "empty"
            except (sp.SubprocessError,ValueError):
                images,failure=[],"compile"
            check(stage!="verify" or images)
            result=request(dict(stage=stage,images=images,failure=failure))
            if result["decision"]=="accept" and images:
                return encode(folder,tmp,sec,"studio",sandbox(920,"/app/render","1920","1080"))
        raise ValueError("Görsel denetim başarısız")
