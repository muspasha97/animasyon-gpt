"""Summarize measurements in the GitHub Actions run."""
import json
from pathlib import Path

def report(path):
    p=json.loads((path/"physics.json").read_text())
    times=p["onsets"]
    if not times or None in times or any(a>=b for a,b in zip(times,times[1:])):
        raise ValueError("Devrilme sırası geçersiz")
    print("## Fizik testi\n")
    print(f"**{len(times)} taş** sırayla devrildi. İlk hareket {times[0]:.2f} sn, son hareket {times[-1]:.2f} sn. Bunlar simülasyon süreleridir.\n")
    print(f"En düşük nokta {1000*p['min_height']:.2f} mm. Son taşın açısı {p['end_angle_deg'][-1]:.1f}°.\n")
    if (path/"kontrol.json").is_file():
        v=json.loads((path/"kontrol.json").read_text())
        print(f"Film {v['seconds']} sn · {v['frames']} kare · {v['width']}×{v['height']} · Ses {'var' if v['audio'] else 'yok'}\n")

if __name__=="__main__":
    report(max(Path("cikti/demo").glob("*/physics.json"),key=lambda x:x.stat().st_mtime).parent)
