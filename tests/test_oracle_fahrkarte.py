"""Orakel: unabhängiger Rechenweg. Eine Vorwärtssuche über Mengen möglicher Stationen in reinem Python (Python-Mengen statt Bitmasken und numpy):
„Können c Jäger in höchstens t Runden sicher fangen?“ Die kleinste solche Zahl t muss die Fangzeit des Lösers sein, und „nie“ heißt: bis zur Schranke nie.

Regeln: erst ziehen die Jäger (höchstens eine Strecke), dann der Flüchtige (nie auf einen Jäger). Mit `zwang` muss er ziehen; wer nicht ziehen kann, ist gefangen."""

from functools import lru_cache
from itertools import combinations_with_replacement, product

import pytest

import fvm_netz as N
from fvm_rng import SplitMix64
from fvm_spiel import Spiel

HOECHSTENS = 25          # so weit sucht das Orakel; bei „nie“ des Lösers darf es bis dahin nichts finden


def fangzeit(netz, c, *, karte=False, zwang=True, stehen_signal=False, jeder_zug=False, mit_start=False):
    n, strecken = netz
    nachbarn = [{} for _ in range(n)]
    for u, v, a in strecken:
        nachbarn[u][v] = a
        nachbarn[v][u] = a
    arten = sorted({a for _, _, a in strecken})

    @lru_cache(maxsize=None)
    def geht(jaeger, menge, rest):
        if not menge:
            return True
        if rest == 0:
            return False
        for ziel in sorted({tuple(sorted(w)) for w in product(*([u, *nachbarn[u]] for u in jaeger))}):
            gruppen = {}
            for r in menge:
                if r in ziel:
                    continue
                for q, a in nachbarn[r].items():
                    if q not in ziel:
                        gruppen.setdefault(a if karte and not jeder_zug else 0, set()).add(q)
                if zwang:
                    continue
                if stehen_signal:
                    gruppen.setdefault("steht", set()).add(r)
                elif karte and not jeder_zug:
                    for a in arten:                 # wer steht, darf jede Karte zeigen
                        gruppen.setdefault(a, set()).add(r)
                else:
                    gruppen.setdefault(0, set()).add(r)
            if jeder_zug:
                folgen = [frozenset([q]) for g in gruppen.values() for q in sorted(g)]
            else:
                folgen = [frozenset(g) for g in gruppen.values()]
            if all(geht(ziel, f, rest - 1) for f in folgen):
                return True
        return False

    for tiefe in range(0, HOECHSTENS + 1):
        for jaeger in combinations_with_replacement(range(n), c):
            frei = [v for v in range(n) if v not in jaeger]
            if mit_start:
                if all(geht(jaeger, frozenset([v]), tiefe) for v in frei):
                    return tiefe
            elif geht(jaeger, frozenset(frei), tiefe):
                return tiefe
    return None


def zufallsnetz(seed, n=6):
    """Zusammenhängender Zufallsplan mit zwei oder drei Verkehrsmitteln (Spannbaum plus Zusatzstrecken)."""
    z = SplitMix64(9000 + seed)
    arten = 2 + z.below(2)
    paare = [(z.below(v), v) for v in range(1, n)]
    for u in range(n):
        for v in range(u + 1, n):
            if (u, v) not in paare and z.uniform() < 0.3:
                paare.append((u, v))
    return n, sorted((u, v, z.below(arten)) for u, v in paare)


VARIANTEN = {
    "ohne": {},
    "karte": {"karte": True},
    "jeder": {"jeder_zug": True},
    "stehen_ohne": {"zwang": False},
    "stehen_signal": {"karte": True, "zwang": False, "stehen_signal": True},
    "stehen_beliebig": {"karte": True, "zwang": False},
}


def test_orakel_am_handbeispiel(ring4):
    assert fangzeit(ring4, 1, karte=True) == 4
    assert fangzeit(ring4, 1) is None
    assert fangzeit(ring4, 1, jeder_zug=True) == 3
    assert fangzeit(ring4, 1, jeder_zug=True, mit_start=True) == 2
    assert fangzeit(ring4, 2) == 1


@pytest.mark.parametrize("variante", list(VARIANTEN))
@pytest.mark.parametrize("jaeger", [1, 2])
def test_loeser_gegen_vorwaertssuche(variante, jaeger):
    regeln = VARIANTEN[variante]
    for seed in range(12):
        netz = zufallsnetz(seed)
        assert Spiel(netz, jaeger, **regeln).runden == fangzeit(netz, jaeger, **regeln), (seed, variante, jaeger)


def test_start_bekannt_gegen_vorwaertssuche():
    for seed in range(12):
        netz = zufallsnetz(seed)
        for c in (1, 2):
            assert Spiel(netz, c, jeder_zug=True).runden_mit_start() == fangzeit(netz, c, jeder_zug=True, mit_start=True), (seed, c)


@pytest.mark.parametrize("seed", [1, 2, 3, 4])
def test_kette_auf_kleinem_stadtplan(seed):
    netz = N.stadt(2, 3, seed)
    for m in (1, 2, 3, 4):
        k = N.kette(netz, seed, m)
        assert Spiel(k, 1, karte=True).runden == fangzeit(k, 1, karte=True), (seed, m)
