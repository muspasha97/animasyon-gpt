"""Run the development scene, serve only the resulting film inside Codespaces."""
import functools
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path
import shutil
import subprocess
import sys
import tempfile

def preview(folder):
    with tempfile.TemporaryDirectory() as tmp:
        shutil.copyfile(folder/"film.mp4",Path(tmp)/"film.mp4")
        (Path(tmp)/"index.html").write_text("""<!doctype html><html lang="tr"><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1"><title>Son taş · Kare Atölyesi</title>
<style>body{background:#061b22;color:#f8edce;font-family:system-ui;margin:5vh auto;width:min(92vw,1040px);max-width:92%}
video{width:100%;max-height:72vh;background:black;border-radius:10px}p{color:#95bfbf}h1{font-weight:500}</style>
<p>KARE ATÖLYESİ　 /　 FİZİK TESTİ</p><h1>Son taş</h1>
<video controls playsinline preload="metadata" src="film.mp4"></video>
<p>Blender Bullet · Cycles CPU · 24 kare/sn</p></html>""",encoding="utf-8")
        handler=functools.partial(SimpleHTTPRequestHandler,directory=tmp)
        print("Codespaces → Ports → 8080 → Open in Browser. Görünürlüğü Private tut. Kapatmak için Ctrl+C.",flush=True)
        with ThreadingHTTPServer(("127.0.0.1",8080),handler) as server:
            try:
                server.serve_forever()
            except KeyboardInterrupt:
                pass

if __name__=="__main__":
    subprocess.run([sys.executable,"kare.py","demo","--quality","preview"],check=True)
    preview(max(Path("cikti/demo").glob("*/film.mp4"),key=lambda x:x.stat().st_mtime).parent)
