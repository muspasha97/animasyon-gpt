"""GitHub Actions derlemesi ve yalnızca ilgili Worker'a kimlikli teslim."""
import json
import os
from pathlib import Path
import re
import sys
from urllib.error import HTTPError, URLError
from urllib.parse import quote
from urllib.request import build_opener, Request, HTTPRedirectHandler
from .film import validate, require

OUT = Path("cikti/bot")


class NoRedirect(HTTPRedirectHandler):
    def redirect_request(self,*args,**kwargs):
        return None


def read_job():
    event = json.loads(Path(os.environ["GITHUB_EVENT_PATH"]).read_text())
    head = event["head_commit"]
    match = re.fullmatch(r"Kare film ([a-f0-9]{32})", head["message"].strip())
    require(match and head["id"] == os.environ["GITHUB_SHA"])
    path = Path("sahneler/telegram") / (match[1]+".json")
    require(not path.is_symlink() and path.stat().st_size < 24000)
    data = json.loads(path.read_text())
    require(set(data) == {"origin","plan"} or (set(data) == {"origin","plan","probe"} and data["probe"] is True))
    require(re.fullmatch(r"https://kare-telegram-hibrit\.[a-z0-9-]+\.workers\.dev",data["origin"]))
    return data["origin"], validate(data["plan"]), data.get("probe", False)


def receive(opener, request, stage, timeout):
    request.add_header("User-Agent","KareAtolyesi/2.0")
    try:
        return opener.open(request,timeout=timeout)
    except HTTPError as error:
        tag = ""
        if stage=="Worker":
            body=error.read(35)
            if re.fullmatch(rb"[A-Z_]{2,18}[0-9]{0,3}",body):
                tag=" "+body.decode()
        sys.exit(f"{stage} HTTP {error.code}{tag}")
    except (URLError, TimeoutError):
        sys.exit(f"{stage} bağlantısı kurulamadı veya zaman aşımı")


def identity(origin):
    opener = build_opener(NoRedirect())
    url = os.environ["ACTIONS_ID_TOKEN_REQUEST_URL"]
    url += ("&" if "?" in url else "?")+"audience="+quote(origin,safe="")
    req = Request(url,headers={"Authorization":"Bearer "+os.environ["ACTIONS_ID_TOKEN_REQUEST_TOKEN"]})
    with receive(opener,req,"GitHub OIDC",20) as r:
        jwt = json.load(r)["value"]
    return opener,"Bearer "+jwt


def direction(origin,data):
    opener,auth=identity(origin)
    req=Request(origin+"/direction",data=json.dumps(data,separators=(",",":")).encode(),
                headers={"Authorization":auth,"Content-Type":"application/json"})
    with receive(opener,req,"Worker",235) as response:
        require(response.status==200)
        return json.loads(response.read(160000))


def publish(origin, success, probe=False):
    opener,auth=identity(origin)
    video = OUT/"film.mp4"
    send = success and video.is_file() and 64 < video.stat().st_size <= 48_000_000
    if probe:
        require(send)
    req = Request(origin+("/probe" if probe else "/video" if send else "/error"),data=video.read_bytes() if send else b"",
                  headers={"Authorization":auth,"Content-Type":"video/mp4"})
    if probe:
        req.add_header("X-Kare-Commit",os.environ["GITHUB_SHA"])
    with receive(opener,req,"Worker",100) as r:
        require(r.status==200 and r.read(10)==b"ok")
        if probe:
            require(r.headers.get("X-Kare-Version")=="3d-v3.1")
    require(send or not success)
    print("Probe OK • OIDC, MP4, webhook, private chat" if probe else "Worker OK")


def main(task):
    origin, plan, probe=read_job()
    if task=="check":
        with open(os.environ["GITHUB_OUTPUT"],"a") as out:
            print("blender="+("yes" if "domino" in plan.get("story","") else "no"),file=out)
    elif task=="build":
        from .film import build
        if plan["type"]=="astra":
            require(not probe)
            from .sinema.studio import produce
            info=produce(plan,OUT,lambda data: direction(origin,data))
        else:
            info=build(plan,OUT)
        print(info)
        require(info["audio"] and int(info["frames"])>0)
    elif task=="send":
        publish(origin,os.environ["RESULT"]=="success",probe)
    else:
        raise ValueError()


if __name__=="__main__":
    try:
        main(sys.argv[1])
    except Exception as exc:
        sys.exit(f"{sys.argv[1]} başarısız • {type(exc).__name__}")
