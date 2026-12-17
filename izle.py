"""Codespaces web studio. Only the known UI, job state and last movie are served."""
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
import json
import os
from pathlib import Path
import re
import secrets
import tempfile
import threading
import traceback
from motor.hikaye import parse, build
from motor.sinema import film, FILMS

ROOT=Path(__file__).resolve().parent
CACHE=ROOT/"cikti"/"studio"
NONCE=secrets.token_hex(20)
STATE={"busy":False,"note":"Senaryonu yaz veya arşivden bir film seç.","version":"","result":None}
LOCK=threading.Lock()


def update(**fields):
    with LOCK:
        STATE.update(fields)


def render(story,key,quality):
    try:
        CACHE.mkdir(exist_ok=True,parents=True)
        with tempfile.TemporaryDirectory(dir=CACHE) as work:
            def progress(note):
                update(note=note)
            if key:
                result=film(key,Path(work),quality,progress)
            else:
                result=build(story,Path(work),quality,progress)
            (Path(work)/"film.mp4").replace(CACHE/"film.mp4")
            update(version=secrets.token_hex(6),note="Film hazır",result=result)
    except Exception as exc:
        traceback.print_exc()
        update(note=f"Üretim durdu. {str(exc)[:200]}")
    finally:
        update(busy=False)


class Handler(BaseHTTPRequestHandler):
    def answer(self,data,status=200,kind="application/json"):
        if not isinstance(data,bytes):
            data=json.dumps(data,ensure_ascii=False).encode()
        self.send_response(status)
        self.send_header("Content-Type",kind)
        self.send_header("Cache-Control","no-store")
        self.send_header("X-Content-Type-Options","nosniff")
        self.send_header("Content-Length",str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        path=self.path.split("?")[0]
        if path=="/":
            return self.answer((ROOT/"panel.html").read_text(encoding="utf-8").replace("%%KEY%%",NONCE).encode(),kind="text/html; charset=utf-8")
        if path=="/status":
            with LOCK: snapshot=dict(STATE)
            return self.answer(dict(snapshot,films=FILMS))
        if path=="/film.mp4" and STATE["version"]:
            with (CACHE/"film.mp4").open("rb") as f:
                length=os.fstat(f.fileno()).st_size
                req=re.fullmatch(r"bytes=(\d+)-(\d*)",self.headers.get("Range",""))
                lo,hi=(int(req[1]),min(int(req[2] or length-1),length-1)) if req else (0,length-1)
                if lo>hi:return self.answer({},416)
                self.send_response(206 if req else 200)
                if req:self.send_header("Content-Range",f"bytes {lo}-{hi}/{length}")
                self.send_header("Accept-Ranges","bytes")
                self.send_header("Content-Type","video/mp4")
                self.send_header("Content-Length",str(hi-lo+1))
                self.send_header("Cache-Control","no-store")
                self.end_headers()
                f.seek(lo)
                try:
                    while lo<=hi:
                        block=f.read(min(65536,hi-lo+1))
                        if not block:break
                        self.wfile.write(block)
                        lo+=len(block)
                except (BrokenPipeError,ConnectionResetError):
                    pass
                return
        self.answer({},404)

    def do_POST(self):
        if self.path!="/render" or self.headers.get("X-Studio")!=NONCE:
            return self.answer({"error":"Sayfayı yenile."},403)
        try:
            n=int(self.headers.get("Content-Length",0))
            if not 0<n<=10000:raise ValueError("Geçersiz metin uzunluğu")
            req=json.loads(self.rfile.read(n))
            story,key,quality=req["story"],req["key"],req["quality"]
            if quality not in ("hizli","hd") or key and key not in FILMS:
                raise ValueError("Geçersiz film veya kalite")
            if not key:parse(story)
        except (ValueError,TypeError,KeyError) as exc:
            return self.answer({"error":str(exc)},400)
        with LOCK:
            if STATE["busy"]:return self.answer({"error":"Bir film zaten hazırlanıyor."},409)
            STATE.update(busy=True,note="Sahne kuruluyor…")
        threading.Thread(target=render,args=(story,key,quality),daemon=True).start()
        self.answer({"ok":True},202)


if __name__=="__main__":
    print("Kare Atölyesi · Ports → 8080 → Open in Browser. Private görünürlüğünü koru.",flush=True)
    with ThreadingHTTPServer(("127.0.0.1",8080),Handler) as server:
        server.serve_forever()
