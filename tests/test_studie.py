"""Die eingefrorene Messdatei: vollständig, eine Stichprobe neu gerechnet, und die Eigenschaften, die über alle Pläne gelten müssen."""

import pytest

import fvm_constants as C
import fvm_studie as S

STICHPROBE = 5             # je Messreihe die ersten Pläne neu rechnen (alle: tools/fvm_messung.py --pruefen)


def test_datei_vollstaendig():
    for name in S.schluessel():
        werte = S.werte(name)
        assert len(werte) == len(S.seeds_fuer(name)), name
        assert all(len(p) == 2 for p in werte)
        assert all(x is None or (isinstance(x, int) and 0 <= x < 250) for p in werte for x in p)


@pytest.mark.parametrize("name", S.schluessel())
def test_stichprobe_neu_gerechnet(name):
    for seed in range(1, STICHPROBE + 1):
        assert S.rechne_plan(name, seed) == S.werte(name)[seed - 1], (name, seed)


def test_der_letzte_plan_jeder_messreihe_neu_gerechnet():
    for name in ("ohne", "kette3", "v_1811_gebuendelt", "diag6_karte"):
        seed = len(S.seeds_fuer(name))
        assert S.rechne_plan(name, seed) == S.werte(name)[seed - 1], name


def nie(x):
    return 10 ** 6 if x is None else x


def nicht_schlechter(a, b):
    """Auf keinem Plan braucht a mehr Runden als b (ein und zwei Jäger)."""
    return all(nie(x[c]) <= nie(y[c]) for x, y in zip(S.werte(a), S.werte(b)) for c in (0, 1))


def test_ein_verkehrsmittel_ist_wie_keine_meldung():
    assert S.werte("kette1") == S.werte("ohne")


def test_die_kette_wird_nie_schlechter():
    for m in (1, 2, 3):
        assert nicht_schlechter(f"kette{m + 1}", f"kette{m}")


@pytest.mark.parametrize("name", ["kette2", "kette3", "kette4"] + [S.verteilung_schluessel(v, a) for v in C.VERTEILUNGEN for a in C.ANORDNUNGEN])
def test_die_fahrkarte_liegt_zwischen_nichts_und_standort(name):
    assert nicht_schlechter(name, "ohne")
    assert nicht_schlechter("jeder_zug", name)


def test_start_bekannt_ist_nie_schlechter_als_ortung_nach_jedem_zug():
    assert nicht_schlechter("sicht", "jeder_zug")


def test_stehenbleiben_hilft_dem_fluechtigen():
    # darf er stehen, hat er alle Züge des Zwangsspiels und einen mehr; das Signal „steht“ sagt den Jägern mehr als eine beliebige Karte
    assert nicht_schlechter("ohne", "stehen_ohne")
    assert nicht_schlechter("kette3", "stehen_signal")
    assert nicht_schlechter("kette3", "stehen_beliebig")
    assert nicht_schlechter("stehen_signal", "stehen_beliebig")
    assert nicht_schlechter("stehen_beliebig", "stehen_ohne")


def test_diagonalen_reihenfolge():
    for anzahl in S.DIAGONALEN:
        assert nicht_schlechter(f"diag{anzahl}_karte", f"diag{anzahl}_ohne")
        assert nicht_schlechter(f"diag{anzahl}_jeder", f"diag{anzahl}_karte")


def test_diagonalen_kommen_zum_gitter_hinzu():
    import fvm_netz as N

    for seed in (1, 37, 100):
        netz = N.stadt(3, 4, seed)
        for anzahl in S.DIAGONALEN:
            mit = S.netz_mit_diagonalen(netz, seed, anzahl)
            neu = [(u, v) for u, v, _ in mit[1] if (u, v) not in [(a, b) for a, b, _ in netz[1]]]
            assert len(neu) == anzahl and all(v - u in (3, 5) for u, v in neu)


def test_dezimal_rundet_kaufmaennisch():
    assert str(S.dezimal(595, 200)) == "2.98"
    assert str(S.dezimal(793, 200)) == "3.97"
    assert str(S.dezimal(1167, 200)) == "5.84"
    assert S.zahl(S.dezimal(1039, 200)) == "5,20"


def test_statistik_zaehlt_und_mittelt():
    s = S.statistik([[None, 4], [3, 2], [None, None]])
    assert (s.plaene, s.einer, s.zwei, s.summe_zwei) == (3, 1, 2, 6)
    assert str(s.mittel_zwei) == "3.00"
