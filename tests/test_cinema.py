import unittest
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory
from kopru.film import validate, build

BASE = dict(type='cinema',world='valley',seconds=2,paint='blue',pace='fast',lens='film',light='dawn',objects=[])


class Cinema(unittest.TestCase):
    def test_bounds(self):
        obj = dict(shape='box',color='red',motion='arc',x=0,y=30,z=0,w=32,h=20,d=20,dx=26,dy=0,dz=0)
        self.assertTrue(validate(dict(BASE, world='stage',objects=[obj])))
        for bad in (dict(seconds=True),dict(seconds=1000),dict(paint='other'),dict(objects=[obj]*33),
                    dict(code='input'),dict(objects=[dict(obj,x=999)]),dict(world='stage')):
            with self.assertRaises(ValueError):
                validate(dict(BASE,**bad))

    def test_3d(self):
        with TemporaryDirectory() as tmp:
            info=build(BASE,Path(tmp))
            if Path("node_modules/miniflare").is_dir():
                subprocess.run(["node","kopru/workerd-check.mjs",str(Path(tmp)/"film.mp4")],check=True,timeout=70)
            self.assertTrue(info['audio'])
            self.assertEqual((info['width'],info['height'],int(info['frames'])),(1280,720,48))
