import os
import subprocess
import unittest
from pathlib import Path
from tempfile import TemporaryDirectory
from kopru.film import validate
from kopru.sinema.studio import ROOT, board, produce, sandbox


class StudioTests(unittest.TestCase):
    def test_gate(self):
        for p in [dict(type="astra",seconds=15,code="no"),dict(type="cafe",seconds=16),dict(type="astra",seconds=True)]:
            with self.assertRaises(ValueError):
                validate(p)
        self.assertEqual(board(bytes(640*360*3*6)),[])
        self.assertIn("--network=none",sandbox(3))
        self.assertIn("--read-only",sandbox(3))

    def test_actors(self):
        with TemporaryDirectory() as tmp:
            with open(Path(tmp)/"scene.bin","wb") as out:
                subprocess.run(["node",ROOT/"shoot.cjs",'{"seconds":2}',"./cafe.cjs"],stdout=out,check=True,timeout=30)

    @unittest.skipUnless(os.getenv("GITHUB_ACTIONS")=="true","Docker integration on Actions")
    def test_offline_studio(self):
        phases=[]
        def stub(payload):
            phases.append(payload["stage"])
            if len(phases)==1:
                return dict(decision="replace",code="module.exports=()=>{throw Error()}")
            if len(phases)==2:
                self.assertEqual(payload["failure"],"compile")
                return dict(decision="replace",code=(ROOT/"cafe.cjs").read_text())
            self.assertTrue(all(x.startswith("/9j/") for x in payload["images"]))
            self.assertEqual(len(payload["images"]),6)
            return dict(decision="accept")
        with TemporaryDirectory() as tmp:
            info=produce(dict(type="astra",seconds=2),Path(tmp),stub)
            self.assertEqual(int(info["frames"]),48)
            self.assertEqual(phases,["write","review","verify"])
