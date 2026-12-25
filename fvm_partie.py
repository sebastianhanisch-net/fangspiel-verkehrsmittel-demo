"""Eine schlimmste Jagd aus den gelösten Spielen: die Jäger ziehen bestmöglich nach den Fahrkarten, der Flüchtige wehrt sich so lange wie möglich.

Zum Vergleich läuft dieselbe Route der Jäger noch einmal ohne die Fahrkarten: dann wissen sie nur, dass er gezogen ist.
Gleichstände: die Jäger nehmen die kleinste Stationsliste, der Flüchtige die Karte mit den meisten Restrunden, bei Gleichstand die kleinste Nummer der Art."""

from dataclasses import dataclass

import fvm_netz as N
from fvm_spiel import NIE, Spiel


@dataclass(frozen=True)
class Runde:
    nummer: int
    jaeger: tuple               # Stationen der Jäger nach ihrem Zug
    vorher: tuple               # ihre Stationen davor
    art: int | None             # gemeldetes Verkehrsmittel; None, wenn der Flüchtige in dieser Runde gefangen wird
    menge: tuple                # mögliche Stationen nach der Runde, mit Fahrkarten
    menge_ohne: tuple           # mögliche Stationen nach derselben Route, ohne Fahrkarten


@dataclass(frozen=True)
class Partie:
    jaeger: int                 # Zahl der Jäger
    start: tuple                # Stationen der Jäger zu Beginn
    runden: tuple               # Runde(n) bis zum Fang
    fang_mit: int | None        # Fangzeit dieser Jägerzahl mit Fahrkarten
    fang_ohne: int | None       # Fangzeit derselben Jägerzahl ohne Fahrkarten


def stationen(menge: int, n: int) -> tuple:
    return tuple(v for v in range(n) if menge >> v & 1)


def _folge(netzmasken, menge: int, besetzt: int, n: int) -> int:
    """Mögliche Stationen nach Jägerzug (Stellung `besetzt`) und Pflichtzug des Flüchtigen über die Strecken von `netzmasken`."""
    bleibt = menge & ~besetzt
    erg = 0
    for v in range(n):
        if bleibt >> v & 1:
            erg |= netzmasken[v]
    return erg & ~besetzt


def jaeger_im_bild(netz) -> int:
    """Gezeigt wird die Jagd mit einem Jäger, wenn er mit Fahrkarten sicher fängt, sonst mit zweien."""
    return 1 if Spiel(netz, 1, karte=True).runden is not None else 2


def partie(netz) -> Partie:
    """Die schlimmste Jagd auf `netz` (mit Fahrkarten); höchstens zwei Jäger, sonst ValueError."""
    n = netz[0]
    jaeger = jaeger_im_bild(netz)
    spiel = Spiel(netz, jaeger, karte=True)
    i, fang = spiel.startstellung()
    if i is None:
        raise ValueError("Auch zwei Jäger fangen hier nicht sicher")
    ohne_masken = N.nachbarmasken(netz, offen=True)
    masken = [N.nachbarmasken(netz, offen=True, art=a) for a in spiel.arten]
    start = spiel.stellungen[i]
    menge = menge_ohne = spiel.startmenge(i)
    runden = []
    val = spiel.nach_zug(spiel.werte)
    while menge:
        ziele = spiel.zuege[i]
        werte = val[ziele, menge]
        j = int(ziele[int(werte.argmin())])
        besetzt = spiel.besetzt[j]
        beste = None
        for k, art in enumerate(spiel.arten):
            folge = _folge(masken[k], menge, besetzt, n)
            if not folge:
                continue
            wert = int(spiel.werte[j, folge])
            if beste is None or wert > beste[0]:
                beste = (wert, art, folge)
        if beste is not None and beste[0] >= NIE:
            raise AssertionError("Der Zug der Jäger führt in eine unfangbare Lage")
        menge_neu = 0 if beste is None else beste[2]
        menge_ohne = _folge(ohne_masken, menge_ohne, besetzt, n)
        runden.append(Runde(len(runden) + 1, spiel.stellungen[j], spiel.stellungen[i], None if beste is None else beste[1],
                            stationen(menge_neu, n), stationen(menge_ohne, n)))
        i, menge = j, menge_neu
    return Partie(jaeger, start, tuple(runden), fang, Spiel(netz, jaeger).runden)


def stand(p: Partie, runde: int, n: int):
    """(Stationen der Jäger, mögliche Stationen mit Fahrkarten, ohne Fahrkarten, gemeldete Art oder None) nach `runde` Runden (0: Start)."""
    if runde == 0:
        alle = tuple(v for v in range(n) if v not in p.start)
        return p.start, alle, alle, None
    r = p.runden[runde - 1]
    return r.jaeger, r.menge, r.menge_ohne, r.art
