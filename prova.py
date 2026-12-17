"""Run a user-selected regression scenario. Never put a prompt in a shell command."""
import os
from pathlib import Path
from motor.arsiv import FILMS
from motor.hikaye import build
from motor.sinema import film

def main():
    key=os.environ.get("FILM","metin")
    dest=Path("cikti/prova")
    if key=="metin":
        text=os.environ.get("SENARYO","3 sn kırmızı tramvay kıyıdan geçsin.").replace("|","\n")
        result=build(text,dest,"hizli")
        print("Senaryo testi geçti.",result)
    elif key in FILMS:
        print(film(key,dest/key,"hd"))
    else:
        raise ValueError("Arşiv kimliği geçersiz.")

if __name__=="__main__":
    main()
