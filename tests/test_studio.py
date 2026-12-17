import tempfile
import json
import unittest
from pathlib import Path
from motor.arsiv import FILMS,Studio
from motor.hikaye import parse,build
from motor.kiyi import bounce
from motor.sinema import film


class StudioTests(unittest.TestCase):
    def test_instructions(self):
        a,b=parse("2 sn gece kırmızı araba sola gitsin.\n3 saniye sarı vapur ve mavi balon.")
        self.assertEqual(a["direction"],-1)
        self.assertEqual(a["sky"],"night")
        self.assertEqual([x["kind"] for x in b["objects"]],["boat","balloon"])
        self.assertEqual(parse("Bir araba yolda ilerliyor. Kırmızı renkte.")[0]["objects"][0]["color"],"#da4931")
        for bad in ("","rastgele metin","99 sn top","1 domino", "9 sn araba\n9 sn araba\n9 sn araba"):
            with self.assertRaises(ValueError):
                parse(bad)

    def test_gravity(self):
        self.assertGreater(bounce(.2),bounce(.4))
        self.assertGreaterEqual(min(bounce(x/500) for x in range(3600)),0)
        self.assertAlmostEqual(bounce(12),0)

    def test_film_keyframes(self):
        for key,(_,duration,_) in FILMS.items():
            with self.subTest(key=key):
                first=Studio(.02).frame(key)
                last=Studio(duration-.05).frame(key)
                self.assertEqual(first.size,(1280,720))
                self.assertNotEqual(first.tobytes(),last.tobytes())

    def test_timebase(self):
        with tempfile.TemporaryDirectory() as p:
            r=build("2 sn kırmızı tramvay\n2 saniye gün batımında vapur\n2 sn yağmurda sarı araba\n2 sn top",p,progress=lambda _:None)
            self.assertEqual(int(r["frames"]),192)
            self.assertTrue(r["audio"])
            self.assertAlmostEqual(r["seconds"],8,places=2)
