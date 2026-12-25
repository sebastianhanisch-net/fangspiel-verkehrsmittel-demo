"""Erzeugt fvm_zahlen.json: je Messreihe und Plan die Fangzeit mit einem und mit zwei Jägern (null: nie sicher).

Aufruf (im Demo-Ordner):  python tools/fvm_messung.py                 alle Messreihen
                          python tools/fvm_messung.py --pruefen       rechnet alle neu und vergleicht mit der Datei, ändert nichts
                          python tools/fvm_messung.py ohne kette3     nur die genannten

Laufzeit für alles: einige Minuten."""

import json
import sys
import time
from pathlib import Path

WURZEL = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(WURZEL))

import fvm_studie as S  # noqa: E402


def schreiben(werte):
    zeilen = ",\n".join(f'    "{name}": {json.dumps(werte[name], separators=(",", ":"))}' for name in S.schluessel() if name in werte)
    text = ('{\n  "beschreibung": "Je Messreihe und Plan [Fangzeit mit einem Jäger, mit zwei Jägern], null: nie sicher. '
            'Plan i (ab 1) hat den Zufalls-Seed i. Erzeugt von tools/fvm_messung.py.",\n  "werte": {\n' + zeilen + "\n  }\n}\n")
    S.DATEI.write_text(text, encoding="utf-8", newline="\n")


def main(argumente):
    pruefen = "--pruefen" in argumente
    namen = [a for a in argumente if not a.startswith("--")] or S.schluessel()
    alt = json.loads(S.DATEI.read_text(encoding="utf-8"))["werte"] if S.DATEI.exists() else {}
    neu = dict(alt)
    fehler = 0
    for name in namen:
        start = time.time()
        neu[name] = [S.rechne_plan(name, seed) for seed in S.seeds_fuer(name)]
        stat = S.statistik(neu[name])
        print(f"{name:28s} ein Jäger {stat.einer:3d}/{stat.plaene}; zwei Jäger {stat.zwei}/{stat.plaene}, Mittel {stat.mittel_zwei} "
              f"({time.time() - start:.0f} s)", flush=True)
        if pruefen:
            fehler += neu[name] != alt.get(name)
        else:
            schreiben(neu)
    if pruefen:
        print(f"GESAMT: {len(namen)} Messreihen geprüft, {fehler} Abweichungen")
        return fehler
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
