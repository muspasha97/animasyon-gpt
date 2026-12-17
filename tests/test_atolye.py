import base64
import copy
import json
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch, MagicMock
from types import SimpleNamespace

from kare import parse_domino, ROOT
from motor import ai, media

PLAN=ai.read_plan(ROOT/"examples"/"kiyi.json")
PNG=base64.b64decode("iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mNk+A8AAQUBAScY42YAAAAASUVORK5CYII=")


class Tests(unittest.TestCase):
    def test_story(self):
        self.assertEqual(parse_domino((ROOT/"examples"/"ortak.txt").read_text(encoding="utf-8")),(20,8,"green"))
        self.assertEqual(parse_domino("5 sn 12 adet domino"),(12,5,"green"))
        with self.assertRaises(ValueError):
            parse_domino("Kırmızı tramvay")

    def test_plan(self):
        self.assertEqual(sum(x["seconds"] for x in PLAN["shots"]),8)
        for key,value in [("seconds",True),("seconds",50),("prompt","a"),("cmd","echo")]:
            wrong=copy.deepcopy(PLAN)
            wrong["shots"][0][key]=value
            with self.assertRaises(ValueError):
                ai.validate(wrong)

    def test_no_upload(self):
        with self.assertRaises(ValueError):
            ai.remote_engine([],False)

    def test_mock_ollama(self):
        with patch("urllib.request.build_opener") as build:
            stream=build.return_value.open.return_value.__enter__.return_value
            stream.read.return_value=json.dumps({"response":json.dumps(PLAN)}).encode()
            self.assertEqual(ai.plan_story("Deniz","qwen2.5:7b"),PLAN)
            req=build.return_value.open.call_args.args[0]
            self.assertTrue(req.full_url.startswith("http://127.0.0.1:"))
            self.assertEqual(json.loads(req.data)["format"],ai.SCHEMA)

    def test_export(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            with self.assertRaises(ValueError):
                ai.stills(p,3)
            for i in range(1,4):
                (p/f"0{i}.png").write_bytes(PNG)
            ai.fastwan(PLAN,p,p/"out",10)
            ep=json.loads((p/"out"/"episode.yaml").read_text(encoding="utf-8"))
            self.assertEqual(ep["shots"][-1]["gen"]["seed"],12)
            self.assertEqual((p/"out"/"still02.png").read_bytes(),PNG)

    def test_local_mock_and_edit(self):
        with tempfile.TemporaryDirectory() as d:
            p=Path(d)
            a=SimpleNamespace(plan=ROOT/"examples"/"kiyi.json",engine="local",device="cpu",
                              quality="preview",seed=42,out=p)
            def draw(shot,seed,path,index):
                media.ff("-f","lavfi","-i",f"color=c=blue:s=160x90:d={shot['seconds']}:r=16",*media.ENCODE,path)
            fake=MagicMock(side_effect=draw)
            with patch("motor.ai.local_engine",return_value=fake):
                ai.generate(a)
                ai.generate(a)
            self.assertEqual(fake.call_count,3)
            film=next(p.glob("*/montaj.mp4"))
            self.assertEqual(media.check(film,8)["width"],1280)
            self.assertEqual(media.check(film,8)["seconds"],8)
            media.compare(film,film.parent/"01.mp4",p/"AB.mp4")
            self.assertEqual(media.check(p/"AB.mp4",8)["height"],360)
            self.assertEqual(media.check(p/"AB.mp4",8)["frames"],"192")


if __name__=="__main__":
    unittest.main()
