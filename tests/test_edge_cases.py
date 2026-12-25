"""Randfälle: eine und zwei Stationen, getrenntes Netz, Fang im Startmoment, Zwang zum Ziehen (wer nicht ziehen kann, ist gefangen), Gleichstände."""

import pytest

import fvm_netz as N
from fvm_partie import partie
from fvm_spiel import NIE, Spiel, fangzeiten


def test_eine_station_ist_mit_dem_jaeger_schon_leer():
    netz = (1, [])
    assert Spiel(netz, 1).runden == 0
    assert Spiel(netz, 2).runden == 0


def test_zwei_stationen():
    netz = N.netz_aus(2, [(0, 1)])
    assert Spiel(netz, 1).runden == 1
    assert Spiel(netz, 1, karte=True).runden == 1
    assert Spiel(netz, 1, zwang=False).runden == 1


def test_wer_nicht_ziehen_kann_ist_gefangen():
    # Weg 0-1-2, Flüchtiger sicher auf 0, Jäger auf 2: der Jäger zieht nach 1. Der Flüchtige kann nicht ziehen (1 ist besetzt) und ist in dieser Runde gefangen
    weg = N.netz_aus(3, [(0, 1), (1, 2)])
    spiel = Spiel(weg, 1)
    assert int(spiel.werte[spiel.stellungen.index((2,)), 0b001]) == 1
    # darf er stehen bleiben, braucht der Jäger eine Runde mehr
    stehen = Spiel(weg, 1, zwang=False)
    assert int(stehen.werte[stehen.stellungen.index((2,)), 0b001]) == 2


def test_getrenntes_netz_kann_nie_sicher_gefangen_werden():
    netz = (4, [(0, 1, 0), (2, 3, 0)])
    assert Spiel(netz, 1).runden is None
    with pytest.raises(ValueError):
        partie((6, [(0, 1, 0), (2, 3, 0), (4, 5, 0)]))


def test_leere_menge_ist_gefangen_und_nie_ist_die_obergrenze():
    spiel = Spiel(N.ring(4), 1)
    assert int(spiel.werte[0, 0]) == 0
    assert spiel.startstellung() == (None, None)
    assert int(spiel.werte[0, 0b1110]) == NIE


def test_gleichstand_der_startstellung_nimmt_die_kleinste_stationsliste():
    netz = N.netz_aus(2, [(0, 1)])
    i, wert = Spiel(netz, 1).startstellung()
    assert (i, wert) == (0, 1)


def test_zwei_jaeger_sind_nie_schlechter_als_einer():
    for seed in range(1, 21):
        netz = N.stadt(3, 4, seed)
        eins, zwei = fangzeiten(netz)
        assert zwei is not None
        assert eins is None or zwei <= eins


def test_netz_ist_sortiert():
    for seed in (1, 37, 200):
        netz = N.stadt(3, 4, seed)
        assert netz[1] == sorted(netz[1]) and all(u < v for u, v, _ in netz[1])
