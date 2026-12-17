"""Kare Atölyesi • Python 3.10+"""
import argparse
import hashlib
import json
from pathlib import Path
import re
import subprocess
import sys
import time

from motor import ai, media

ROOT=Path(__file__).resolve().parent
PROFILES={"test":([320,180],2),"preview":([640,360],8),"hd":([1280,720],48),"final":([1920,1080],128)}


def parse_domino(text):
    text=text.lower().replace("i\u0307","i")
    if "domino" not in text:
        raise ValueError("Bu fizik sahnesi domino içindir. Serbest senaryolar için plan veya wan kullan.")
    m=re.search(r"(\d+)\s*(?:adet\s+)?domino",text)
    t=re.search(r"(\d+)\s*(?:saniye|sn\b)",text)
    return (int(m[1]) if m else 20,int(t[1]) if t else 8,
            "red" if "kırmızı ve fildişi" in text else "green")


def physics(args):
    count,duration,color=parse_domino(args.story.read_text(encoding="utf-8-sig"))
    count=args.count if args.count is not None else count
    duration=args.duration if args.duration is not None else duration
    if not 8<=count<=32 or not 2<=duration<=30:
        raise ValueError("8–32 taş ve 2–30 saniye seç")
    size,samples=PROFILES[args.quality]
    script=ROOT/"motor"/"sahne.py"
    job=dict(count=count,duration=duration,color=args.color or color,size=size,
             samples=samples,frames=24*duration,physics_only=args.simulate,
             engine=hashlib.sha256(script.read_bytes()).hexdigest()[:12])
    key=hashlib.sha256(json.dumps(job,sort_keys=True).encode()).hexdigest()[:10]
    out=(args.out/key).resolve()
    out.mkdir(exist_ok=True,parents=True)
    job["out"]=str(out)
    media.write(out/"job.json",job)
    print(f"Çıktı klasörü {out}",flush=True)
    if not args.simulate:
        media.tool("ffmpeg")
        media.tool("ffprobe")
    cmd=[media.tool("blender"),"-b","--factory-startup","-noaudio","--python-exit-code","1",
         "-P",str(script),"--",str(out/"job.json")]
    start=time.monotonic()
    with (out/"blender.log").open("w",encoding="utf-8") as log:
        with subprocess.Popen(cmd,stdout=subprocess.PIPE,stderr=subprocess.STDOUT,
                              text=True,encoding="utf-8",errors="replace") as proc:
            for line in proc.stdout:
                log.write(line)
                if line.startswith(("Saved:","PHYSICS","Error:")):
                    print(line.strip(),flush=True)
            if proc.wait():
                raise RuntimeError(f"Blender durdu. Günlük {out/'blender.log'}")
    if not (out/"physics.json").exists():
        raise ValueError("Fizik raporu oluşmadı")
    if not args.simulate:
        media.encode(out,job)
    print(f"Tamamlandı • {time.monotonic()-start:.1f} saniye")


def main():
    parser=argparse.ArgumentParser(description="Kare Atölyesi | yerel animasyon ve video")
    sub=parser.add_subparsers(dest="command",required=True)
    def command(name,helptext):
        c=sub.add_parser(name,help=helptext)
        c.add_argument("--out",type=Path,default=Path("cikti")/name)
        return c
    sub.add_parser("doctor",help="kurulumu denetle")
    p=command("demo","fizik tabanlı domino filmi")
    p.add_argument("--story",type=Path,default=ROOT/"examples"/"ortak.txt")
    p.add_argument("--count",type=int)
    p.add_argument("--duration",type=int)
    p.add_argument("--color",choices=["green","red"])
    p.add_argument("--quality",choices=PROFILES,default="preview")
    p.add_argument("--simulate",action="store_true")
    p=command("plan","yerel Ollama ile senaryoyu çekimlere böl")
    p.add_argument("story",type=Path)
    p.add_argument("--model",default="qwen2.5:7b")
    for name,desc in [("wan","yapay zekâ kliplerini üret ve birleştir"),("fastwan","VideoForge projesi çıkar"),
                      ("edit","çekim planını hazır videolarla birleştir")]:
        p=command(name,desc)
        p.add_argument("plan",type=Path)
        if name=="edit":
            p.add_argument("clips",type=Path,nargs="+")
            continue
        p.add_argument("--seed",type=int,default=42)
        p.add_argument("--images",type=Path)
        if name=="wan":
            p.add_argument("--engine",choices=["local","space"],default="local")
            p.add_argument("--device",choices=["cpu","cuda"],default="cpu")
            p.add_argument("--allow-upload",action="store_true")
            p.add_argument("--quality",choices=["preview","final"],default="preview")
    p=command("compare","iki filmi yan yana koy")
    p.add_argument("left",type=Path)
    p.add_argument("right",type=Path)
    a=parser.parse_args()
    if a.command=="doctor":
        for name in ("blender","ffmpeg","ffprobe"):
            print(name,media.tool(name))
        print("Temel kurulum bulundu.")
    elif a.command=="demo":
        physics(a)
    elif a.command=="plan":
        plan=ai.plan_story(a.story.read_text(encoding="utf-8-sig"),a.model)
        a.out.mkdir(parents=True,exist_ok=True)
        dest=a.out/"plan.json"
        if dest.exists():
            dest=a.out/f"plan-{time.time_ns()}.json"
        media.write(dest,plan)
        print(dest)
    elif a.command=="wan":
        ai.generate(a)
    elif a.command=="fastwan":
        ai.fastwan(ai.read_plan(a.plan),a.images,a.out,a.seed)
    elif a.command=="edit":
        shots=ai.read_plan(a.plan)["shots"]
        media.assemble(a.clips,[s["seconds"] for s in shots],a.out)
    elif a.command=="compare":
        a.out.mkdir(parents=True,exist_ok=True)
        media.compare(a.left,a.right,a.out/"AB.mp4")


if __name__=="__main__":
    try:
        main()
    except (RuntimeError,ValueError,OSError,ImportError,subprocess.CalledProcessError) as err:
        sys.exit(f"Hata • {err}")
