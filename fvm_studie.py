"""Die Messreihen über Zufallspläne: welche Netze, welche Regeln, und die Zählungen und Mittel daraus.

Die Werte stehen eingefroren in `fvm_zahlen.json` (je Plan die Fangzeit mit einem und mit zwei Jägern); erzeugt werden sie mit
`python tools/fvm_messung.py`. Die App liest nur die Datei; die Tests rechnen eine Stichprobe neu."""

import json
from dataclasses import dataclass
from decimal import ROUND_HALF_UP, Decimal
from functools import lru_cache
from pathlib import Path

import fvm_constants as C
import fvm_netz as N
from fvm_spiel import Spiel
from fvm_rng import SplitMix64

DATEI = Path(__file__).resolve().parent / "fvm_zahlen.json"
DIAGONALEN = (2, 6)              # so viele Diagonalen kommen in der Grenzen-Messung zum Gitter hinzu
DIAGONAL_PLAENE = 100            # auf so vielen Plänen (Seeds 1 bis 100)


def gewichte(verteilung):
    return C.VERTEILUNGEN[verteilung]


def netz_verteilt(netz, seed, verteilung, anordnung):
    """Drei Verkehrsmittel, neu verteilt: nach den Gewichten der Verteilung, verstreut (ausgelost) oder gebündelt (entlang einer Breitensuche)."""
    funktion = N.verlosen if anordnung == C.VERSTREUT else N.linien
    return funktion(netz, N.MISCHUNG + seed, N.teile(len(netz[1]), gewichte(verteilung)))


def netz_mit_diagonalen(netz, seed, anzahl):
    """Der Gitterplan mit `anzahl` zusätzlichen Diagonalen (je Gitterquadrat höchstens eine, Richtung und Auswahl aus dem Zufalls-Seed)."""
    n, strecken = netz
    zufall = SplitMix64(424242 + seed)
    frei = []
    for zeile in range(C.ZEILEN - 1):
        for spalte in range(C.SPALTEN - 1):
            a = zeile * C.SPALTEN + spalte
            frei.append((a, a + C.SPALTEN + 1) if zufall.below(2) else (a + 1, a + C.SPALTEN))
    for i in range(len(frei) - 1, 0, -1):
        j = zufall.below(i + 1)
        frei[i], frei[j] = frei[j], frei[i]
    return n, sorted(strecken + [(u, v, 0) for u, v in frei[:anzahl]])


def _plan(seed):
    return N.stadt(C.ZEILEN, C.SPALTEN, seed)


def _karte3(seed):
    return N.kette(_plan(seed), seed, 3)


def _konfigurationen():
    """Name -> (Funktion seed -> Netz, Regeln von fvm_spiel.Spiel, Fangzeit mit bekanntem Start?). Reihenfolge fest."""
    k = {"ohne": (_plan, {}, False)}
    for m in C.ARTEN:
        k[f"kette{m}"] = (lambda s, m=m: N.kette(_plan(s), s, m), {"karte": True}, False)
    k["jeder_zug"] = (_plan, {"jeder_zug": True}, False)
    k["sicht"] = (_plan, {"jeder_zug": True}, True)
    k["stehen_ohne"] = (_karte3, {"zwang": False}, False)
    k["stehen_signal"] = (_karte3, {"karte": True, "zwang": False, "stehen_signal": True}, False)
    k["stehen_beliebig"] = (_karte3, {"karte": True, "zwang": False}, False)
    for verteilung in C.VERTEILUNGEN:
        for anordnung in C.ANORDNUNGEN:
            k[verteilung_schluessel(verteilung, anordnung)] = (
                lambda s, v=verteilung, a=anordnung: netz_verteilt(_plan(s), s, v, a), {"karte": True}, False)
    for anzahl in DIAGONALEN:
        k[f"diag{anzahl}_ohne"] = (lambda s, a=anzahl: netz_mit_diagonalen(_plan(s), s, a), {}, False)
        k[f"diag{anzahl}_karte"] = (lambda s, a=anzahl: N.kette(netz_mit_diagonalen(_plan(s), s, a), s, 3), {"karte": True}, False)
        k[f"diag{anzahl}_jeder"] = (lambda s, a=anzahl: netz_mit_diagonalen(_plan(s), s, a), {"jeder_zug": True}, False)
    return k


def verteilung_schluessel(verteilung, anordnung):
    return f"v_{verteilung.replace(':', '')}_{anordnung}"


def schluessel():
    return list(_konfigurationen())


def seeds_fuer(name):
    return range(1, (DIAGONAL_PLAENE if name.startswith("diag") else C.PLAENE) + 1)


def rechne_plan(name, seed):
    """[Fangzeit mit einem Jäger, mit zwei Jägern] (None: nie sicher) für die Messreihe `name` auf dem Plan mit diesem Zufalls-Seed."""
    netzfunktion, regeln, sicht = _konfigurationen()[name]
    netz = netzfunktion(seed)
    erg = []
    for jaeger in (1, 2):
        spiel = Spiel(netz, jaeger, **regeln)
        erg.append(spiel.runden_mit_start() if sicht else spiel.runden)
    return erg


@lru_cache(maxsize=1)
def _datei():
    return json.loads(DATEI.read_text(encoding="utf-8"))


def werte(name):
    """Die eingefrorenen Werte je Plan: Liste von [ein Jäger, zwei Jäger], Plan i hat den Zufalls-Seed i+1."""
    return _datei()["werte"][name]


@dataclass(frozen=True)
class Stat:
    plaene: int
    einer: int             # Pläne, auf denen EIN Jäger sicher fängt
    zwei: int              # Pläne, auf denen ZWEI Jäger sicher fangen
    summe_zwei: int        # Summe ihrer Fangzeiten

    @property
    def mittel_zwei(self):
        return dezimal(self.summe_zwei, self.zwei)


def statistik(paare) -> Stat:
    zwei = [b for _, b in paare if b is not None]
    return Stat(len(paare), sum(a is not None for a, _ in paare), len(zwei), sum(zwei))


def stat(name) -> Stat:
    return statistik(werte(name))


def dezimal(zaehler, nenner, stellen=2) -> Decimal:
    """zaehler / nenner, kaufmännisch gerundet (2,975 -> 2,98); ganze Zahlen rein, deshalb auf jedem Rechner gleich."""
    quantum = Decimal(1).scaleb(-stellen)
    return (Decimal(zaehler) / Decimal(nenner)).quantize(quantum, rounding=ROUND_HALF_UP)


def zahl(wert) -> str:
    """Dezimalkomma für Anzeigetexte."""
    return str(wert).replace(".", ",")


def anteil_haeufigste(verteilung) -> Decimal:
    """Mittlerer Anteil der häufigsten Art unter den Strecken eines Plans (über die Pläne der Messreihe)."""
    anteile = []
    for seed in range(1, C.PLAENE + 1):
        anzahl = len(_plan(seed)[1])
        anteile.append((max(N.teile(anzahl, gewichte(verteilung))), anzahl))
    summe = sum(Decimal(a) / Decimal(b) for a, b in anteile)
    return (summe / len(anteile)).quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)
