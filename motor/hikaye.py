"""Bounded Turkish storyboard interpreter. Never execute user-supplied code."""
import json
import math
from pathlib import Path
import re
import subprocess
import sys
import tempfile
from . import media

PALETTE={"kırmızı":"#da4931","turuncu":"#e27530","sarı":"#eab844","mavi":"#327ac0",
         "lacivert":"#213554","yeşil":"#17856c","mor":"#9f61b8","beyaz":"#e4e6df",
         "pembe":"#ee8395","siyah":"#253042","altın":"#daa339","turkuaz":"#13a5a5"}
OBJECTS={"tramvay":"tram","vapur":"boat","gemi":"boat","tekne":"boat","araba":"car",
         "otomobil":"car","balon":"balloon","yelkenli":"sail","top":"ball","küre":"ball"}
LABELS={"tram":"Tramvay","boat":"Vapur","car":"Otomobil","balloon":"Sıcak hava balonu",
        "sail":"Yelkenli","ball":"Zıplayan top","domino":"Domino"}

def parse(text):
    if not isinstance(text,str) or len(text)>1500:
        raise ValueError("En fazla 1500 karakter yaz.")
    lines=[v.strip() for v in text.splitlines() if v.strip()]
    if not 1<=len(lines)<=4:
        raise ValueError("Her satıra bir çekim yaz. En fazla 4 çekim kullan.")
    shots=[]
    for number,raw in enumerate(lines,1):
        line=raw.replace("İ","i").replace("I","ı").lower()
        line=line.translate(str.maketrans("çğıöşü","cgiosu"))
        def norm(word):
            return word.translate(str.maketrans("çğıöşü","cgiosu"))
        m=re.search(r"(\d+)\s*(?:saniye|sn\b)",line)
        seconds=int(m[1]) if m else 4
        if not 2<=seconds<=12:
            raise ValueError(f"{number}. çekim için 2–12 saniye seç.")
        things=[]
        if "domino" in line:
            n=re.search(r"(\d+)\s*(?:adet\s+)?domino",line)
            count=int(n[1]) if n else 20
            if not 8<=count<=32:
                raise ValueError("Domino adedi 8–32 aralığında olmalı.")
            things.append(dict(kind="domino",count=count,color="red" if "kirmizi domino" in line or "kirmizi ve fildisi" in line else "green"))
        else:
            hits=[]
            for word,kind in OBJECTS.items():
                m=re.search(r"\b"+norm(word)+(r"(?:u|a|un|lar|lari)?\b" if kind=="ball" else ""),line)
                if m:
                    hits.append((m.start(),kind))
            last=0
            for pos,kind in sorted(hits):
                if any(x["kind"]==kind for x in things):
                    continue
                colors=[(line.rfind(norm(word),last,pos),value) for word,value in PALETTE.items() if norm(word) in line[last:pos]]
                if not colors and len(hits)==1:
                    colors=[(line.find(norm(word)),value) for word,value in PALETTE.items() if norm(word) in line]
                color=max(colors)[1] if colors else {"boat":"#e8d8b1","sail":"#f1e7cf","car":"#457ba1","ball":"#d7a03e"}.get(kind,"#dd4935")
                things.append(dict(kind=kind,color=color))
                last=pos
        if not things:
            raise ValueError(f"{number}. satırda tanıdığım bir nesne yok. Tramvay, vapur, yelkenli, araba, balon, top veya domino yaz.")
        if any(x["kind"]=="ball" for x in things) and len(things)>1:
            raise ValueError("Zıplayan topu ayrı bir satırda kullan.")
        sky="night" if any(s in line for s in ["gece","yildizli","ay isigi"]) else "sunset" if any(s in line for s in ["aksam","gun bat","gunbat","kizil","alacakaranlik"]) else "day"
        shots.append(dict(seconds=seconds,objects=things,sky=sky,rain="yagmur" in line,
                          direction=-1 if "sola" in line or "solda bitsin" in line else 1,
                          speed=1.4 if "hizli" in line else .65 if "yavas" in line else 1,
                          zoom="yakin" in line or "yaklas" in line))
    if sum(s["seconds"] for s in shots)>24:
        raise ValueError("Toplam süre en fazla 24 saniye olabilir.")
    return shots


def description(s):
    return " + ".join(LABELS[x["kind"]] for x in s["objects"])+" · "+str(s["seconds"])+" sn"


def build(story,folder,quality="hizli",progress=print):
    plan=parse(story)
    folder=Path(folder).resolve()
    folder.mkdir(parents=True,exist_ok=True)
    media.write(folder/"plan.json",plan)
    clips=[]
    for i,s in enumerate(plan):
        progress(f"{i+1}/{len(plan)} · {description(s)}")
        target=folder/f"plan{i+1}.mp4"
        with tempfile.TemporaryDirectory(dir=folder) as tmp:
            tmp=Path(tmp)
            obj=s["objects"][0]
            if obj["kind"]=="domino":
                cmd=[sys.executable,"-u",str(Path(__file__).resolve().parents[1]/"kare.py"),
                     "demo","--duration",str(s["seconds"]),"--count",str(obj["count"]),
                     "--color",obj["color"],"--quality","test" if quality=="hizli" else "preview","--out",str(tmp)]
                with subprocess.Popen(cmd,stdout=subprocess.PIPE,text=True,encoding="utf-8") as proc:
                    n=0
                    for line in proc.stdout:
                        if line.startswith("Saved:"):
                            n+=1
                            progress(f"Çekim {i+1} · Blender {n}/{24*s['seconds']} kare")
                    if proc.wait():
                        raise RuntimeError("Blender sahneyi tamamlayamadı.")
                src=next(tmp.glob("*/film.mp4"))
                (folder/f"fizik{i+1}.json").write_bytes((src.parent/"physics.json").read_bytes())
                src.replace(target)
            else:
                from .kiyi import render
                render(s,tmp,target,quality,progress)
        clips.append(target)
    if len(clips)==1:
        clips[0].replace(folder/"film.mp4")
    else:
        w,h=(640,360) if quality=="hizli" else (1280,720)
        src=[];filters=[];refs=[]
        for i,f in enumerate(clips):
            src+=["-i",f]
            filters+=[f"[{i}:v]scale={w}:{h},setsar=1,fps=24,setpts=PTS-STARTPTS[v{i}]",
                      f"[{i}:a]aresample=44100,atrim=end_sample={44100*plan[i]['seconds']},asetpts=PTS-STARTPTS[a{i}]"]
            refs.append(f"[v{i}][a{i}]")
        filters.append("".join(refs)+f"concat=n={len(clips)}:v=1:a=1[v0out][a];[v0out]settb=expr=1/24,setpts=N[v]")
        media.ff(*src,"-filter_complex",";".join(filters),"-map","[v]","-map","[a]",*media.ENCODE,"-r",24,"-c:a","aac",folder/"film.mp4")
    result=media.check(folder/"film.mp4",sum(s["seconds"] for s in plan))
    if not result["audio"] or int(result["frames"])!=sum(s["seconds"] for s in plan)*24:
        raise ValueError("Ses veya kare denetimi başarısız.")
    media.write(folder/"kontrol.json",result)
    return result
