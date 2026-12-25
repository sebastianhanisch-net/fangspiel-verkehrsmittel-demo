"""Die gezeigte Jagd: Handrechnung am Ring, Eigenschaften der Mengen (ohne Karte nie kleiner), Gleichstandsregeln, Stand je Runde.

Handrechnung Ring 4 (Bus auf 0-1, 1-2, 2-3, Straßenbahn auf 0-3): Jäger auf 0, möglich {1,2,3}. Runde 1, Jäger nach 1: bei Straßenbahn bleibt {0}, bei Bus {2,3}.
Runde 2, Jäger nach 2: Bus unmöglich, bei Straßenbahn {0}. Runde 3, Jäger bleibt: {1} oder {3}. Runde 4: Jäger zieht hin. Sicher in 4 Runden."""

import pytest

import fvm_netz as N
from fvm_partie import jaeger_im_bild, partie, stand
from fvm_spiel import Spiel


def test_ring_von_hand(ring4):
    p = partie(ring4)
    assert p.jaeger == 1 and p.start == (0,) and p.fang_mit == 4 and p.fang_ohne is None
    r = p.runden
    assert len(r) == 4
    # Runde 1: die schlechteste Karte ist Bus (bleibt {2,3}; mit der Straßenbahn wäre die Menge {0} und in einer Runde gefangen)
    assert r[0].jaeger == (1,) and r[0].art == 0 and r[0].menge == (2, 3)
    assert r[1].jaeger == (2,) and r[1].art == 1 and r[1].menge == (0,)
    assert r[2].jaeger == (2,) and r[2].menge in ((1,), (3,))
    assert r[3].menge == () and r[3].art is None


def test_ohne_karte_bleibt_die_menge_auf_dem_ring_bei_drei(ring4):
    p = partie(ring4)
    assert all(len(r.menge_ohne) == 3 for r in p.runden[:-1])
    assert p.runden[-1].menge_ohne  # auch am Ende noch möglich: die Route fängt ohne Karte nicht


@pytest.mark.parametrize("seed", range(1, 31))
@pytest.mark.parametrize("m", [1, 2, 3, 4])
def test_mengen_auf_zufallsplaenen(seed, m):
    netz = N.kette(N.stadt(3, 4, seed), seed, m)
    p = partie(netz)
    assert p.jaeger == jaeger_im_bild(netz)
    assert len(p.runden) == p.fang_mit == Spiel(netz, p.jaeger, karte=True).runden
    for i, r in enumerate(p.runden):
        assert set(r.menge) <= set(r.menge_ohne)
        assert not set(r.menge) & set(r.jaeger) and not set(r.menge_ohne) & set(r.jaeger)
        assert (r.art is None) == (r.menge == ())
        assert (r.menge == ()) == (i == len(p.runden) - 1)
        assert r.vorher == (p.start if i == 0 else p.runden[i - 1].jaeger)
    if p.fang_ohne is None:
        assert p.runden[-1].menge_ohne
    if m == 1:
        assert [r.menge for r in p.runden] == [r.menge_ohne for r in p.runden]


def test_jaeger_bewegen_sich_hoechstens_eine_strecke():
    netz = N.kette(N.stadt(3, 4, 37), 37, 2)
    p = partie(netz)
    nb = N.nachbarn(netz)
    for r in p.runden:
        for a, b in zip(r.vorher, r.jaeger):
            assert b in nb[a]


def test_stand_start_und_ende():
    netz = N.kette(N.stadt(3, 4, 37), 37, 3)
    p = partie(netz)
    jaeger, menge, menge_ohne, art = stand(p, 0, netz[0])
    assert jaeger == p.start and len(menge) == 11 == len(menge_ohne) and art is None
    jaeger, menge, menge_ohne, art = stand(p, len(p.runden), netz[0])
    assert menge == () and art is None and menge_ohne


def test_mit_einem_verkehrsmittel_zeigt_das_bild_zwei_jaeger():
    netz = N.kette(N.stadt(3, 4, 37), 37, 1)
    p = partie(netz)
    assert p.jaeger == 2 and len(p.runden) == 6
