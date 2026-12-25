"""Kern gegen Handrechnung: Netze und Verkehrsmittel, Löser auf der Mini-Instanz, Beispielplan."""

import pytest

import fvm_netz as N
from fvm_spiel import Spiel, fangzeiten

# Beispielplan stadt(3, 4, 37): die 13 Strecken (Stationen), unabhängig von den Verkehrsmitteln
PLAN37 = [(0, 1), (0, 4), (1, 2), (1, 5), (2, 3), (2, 6), (4, 5), (4, 8), (5, 6), (6, 7), (8, 9), (9, 10), (10, 11)]


def paare(netz):
    return [(u, v) for u, v, _ in netz[1]]


def test_beispielplan_strecken():
    netz = N.stadt(3, 4, 37)
    assert netz[0] == 12 and paare(netz) == PLAN37


def test_kette_teilt_je_stufe_nur_eine_art():
    netz = N.stadt(3, 4, 37)
    stufen = [[a for _, _, a in N.kette(netz, 37, m)[1]] for m in (1, 2, 3, 4)]
    for grob, fein in zip(stufen, stufen[1:]):
        # jede feine Art liegt ganz in einer groben, und genau eine grobe Art wird geteilt
        zu = {}
        for g, f in zip(grob, fein):
            zu.setdefault(f, set()).add(g)
        assert all(len(v) == 1 for v in zu.values())
        assert len(set(fein)) == len(set(grob)) + 1
    assert [sorted(stufen[3].count(a) for a in set(stufen[3]))] == [[3, 3, 3, 4]]
    assert [stufen[2].count(a) for a in (0, 1, 2)] == [7, 3, 3]
    assert paare(N.kette(netz, 37, 3)) == PLAN37


def test_teile_nach_groessten_resten():
    assert N.teile(13, (1, 1, 1)) == [5, 4, 4]
    assert N.teile(13, (3, 1, 1)) == [8, 3, 2]           # 7,8 / 2,6 / 2,6: die zwei Reste gehen an die ersten beiden
    assert N.teile(13, (8, 1, 1)) == [11, 1, 1]
    assert N.teile(13, (18, 1, 1)) == [12, 1, 0]
    assert N.teile(20, (18, 1, 1)) == [18, 1, 1]
    for m in range(0, 25):
        for gew in ((1, 1, 1), (3, 1, 1), (8, 1, 1), (18, 1, 1)):
            z = N.teile(m, gew)
            assert sum(z) == m and all(x >= 0 for x in z)


def test_verlosen_und_linien_behalten_strecken_und_anzahlen():
    netz = N.stadt(3, 4, 5)
    anzahl = N.teile(len(netz[1]), (3, 1, 1))
    for f in (N.verlosen, N.linien):
        x = f(netz, 1234, anzahl)
        assert paare(x) == paare(netz)
        assert [sum(1 for e in x[1] if e[2] == a) for a in range(3)] == anzahl
        with pytest.raises(ValueError):
            f(netz, 1234, [1, 1, 1])


def test_linien_folgen_der_breitensuche():
    netz = N.netz_aus(4, [(0, 1), (1, 2), (2, 3), (0, 3)])
    assert N.breitensuche_reihenfolge(netz, 0) == [0, 1, 2, 3]  # Strecken (0,1), (0,3), (1,2), (2,3) von Station 0 aus
    x = N.linien(netz, 0, [2, 2])
    erste = N.breitensuche_reihenfolge(netz, _start(0, 4))[:2]
    assert [i for i, e in enumerate(x[1]) if e[2] == 0] == sorted(erste)


def _start(seed, n):
    from fvm_rng import SplitMix64

    return SplitMix64(seed).below(n)


def test_komponenten_zaehlt_zusammenhaengende_stuecke():
    netz = (6, [(0, 1, 0), (1, 2, 1), (3, 4, 0), (4, 5, 0)])
    assert N.komponenten(netz, 0) == 2 and N.komponenten(netz, 1) == 1 and N.komponenten(netz, 2) == 0


# --- Löser an der Mini-Instanz (von Hand: Docstring von test_partie.py) ---

def test_ring_mit_karte_vier_runden_ohne_nie(ring4):
    assert Spiel(ring4, 1, karte=True).runden == 4
    assert Spiel(ring4, 1).runden is None
    assert Spiel(ring4, 1, jeder_zug=True).runden == 3
    assert Spiel(ring4, 1, jeder_zug=True).runden_mit_start() == 2
    assert Spiel(ring4, 2).runden == 1


def test_abwechselnde_arten_helfen_auch():
    abab = (4, [(0, 1, 0), (0, 3, 1), (1, 2, 1), (2, 3, 0)])
    assert Spiel(abab, 1, karte=True).runden == 4


def test_beispielplan_zahlen():
    netz = N.stadt(3, 4, 37)
    assert fangzeiten(netz) == (None, 6)
    assert [fangzeiten(N.kette(netz, 37, m), karte=True) for m in (1, 2, 3, 4)] == [(None, 6), (14, 5), (9, 4), (7, 4)]
    assert fangzeiten(netz, jeder_zug=True) == (5, 3)


def test_umbenennen_der_arten_aendert_nichts():
    netz = N.kette(N.stadt(3, 4, 11), 11, 3)
    tausch = (netz[0], [(u, v, {0: 2, 1: 0, 2: 1}[a]) for u, v, a in netz[1]])
    assert fangzeiten(netz, karte=True) == fangzeiten(tausch, karte=True)


def test_stehen_signal_ohne_zwang_nur():
    with pytest.raises(ValueError):
        Spiel(N.ring(4), 1, stehen_signal=True)
    with pytest.raises(ValueError):
        Spiel(N.ring(4), 1).runden_mit_start()
