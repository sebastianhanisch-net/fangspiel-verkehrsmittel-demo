"""Jede Zahl, die App und README nennen, aus der Messdatei bzw. neu gerechnet. Die Messdatei selbst prüft tests/test_studie.py (Stichprobe)
und `python tools/fvm_messung.py --pruefen` (alle Pläne)."""

import pytest

import fvm_constants as C
import fvm_evaluation as ev
import fvm_netz as N
import fvm_studie as S


def werte(name):
    s = S.stat(name)
    return s.einer, S.zahl(s.mittel_zwei) if s.zwei == s.plaene else (s.zwei, S.zahl(s.mittel_zwei))


def test_alle_messreihen_auf_200_plaenen_und_alle_mit_zwei_jaegern_fangbar():
    for name in S.schluessel():
        s = S.stat(name)
        assert s.plaene == (100 if name.startswith("diag") else 200)
        assert s.zwei == s.plaene, name


def test_kernbotschaft():
    assert werte("ohne") == (2, "5,20")
    assert werte("kette3") == (75, "3,97")
    assert werte("jeder_zug") == (100, "2,98")


def test_regler_tabelle_der_verkehrsmittel():
    assert [werte(f"kette{m}") for m in C.ARTEN] == [(2, "5,20"), (66, "4,33"), (75, "3,97"), (98, "3,57")]


def test_start_bekannt():
    assert werte("sicht") == (100, "1,98")


def test_vergleichswerte_mit_und_ohne_standort_pro_plan():
    """Für die Verfahrenswahl: zwei Jäger, drei Verkehrsmittel."""
    karte, jeder, ohne = S.werte("kette3"), S.werte("jeder_zug"), S.werte("ohne")
    assert sum(a[1] == b[1] for a, b in zip(karte, jeder)) == 33
    assert sum(a[1] == b[1] for a, b in zip(karte, ohne)) == 48
    spanne = lambda name: (min(p[1] for p in S.werte(name)), max(p[1] for p in S.werte(name)))  # noqa: E731
    assert [spanne(n) for n in ("ohne", "kette3", "jeder_zug", "sicht")] == [(3, 8), (3, 6), (2, 4), (1, 3)]


def test_kette_ist_auf_keinem_plan_bei_mehr_arten_laenger():
    zaehler = sum(10 ** 6 if b[c] is None else b[c] for m in (1, 2, 3) for b, a in zip(S.werte(f"kette{m + 1}"), S.werte(f"kette{m}"))
                  for c in (0, 1) if (10 ** 6 if b[c] is None else b[c]) > (10 ** 6 if a[c] is None else a[c]))
    assert zaehler == 0


VERTEILUNG = {
    ("1:1:1", "verstreut"): (94, "3,88"), ("1:1:1", "gebuendelt"): (67, "3,39"),
    ("3:1:1", "verstreut"): (64, "4,03"), ("3:1:1", "gebuendelt"): (17, "3,42"),
    ("8:1:1", "verstreut"): (15, "4,45"), ("8:1:1", "gebuendelt"): (4, "3,96"),
    ("18:1:1", "verstreut"): (3, "4,65"), ("18:1:1", "gebuendelt"): (2, "4,38"),
}


@pytest.mark.parametrize("zelle", list(VERTEILUNG))
def test_verteilung(zelle):
    assert werte(S.verteilung_schluessel(*zelle)) == VERTEILUNG[zelle]


def test_gebuendelt_ein_jaeger_seltener_und_zwei_schneller_in_allen_vier_verteilungen():
    for v in C.VERTEILUNGEN:
        g, s = S.stat(S.verteilung_schluessel(v, C.GEBUENDELT)), S.stat(S.verteilung_schluessel(v, C.VERSTREUT))
        assert g.einer < s.einer and g.summe_zwei < s.summe_zwei


def test_anteil_der_haeufigsten_art():
    assert [S.zahl(S.anteil_haeufigste(v)) for v in C.VERTEILUNGEN] == ["0,36", "0,60", "0,81", "0,88"]


def test_gebuendelt_heisst_nicht_zusammenhaengend():
    """Gleich verteilt: nur auf 40 von 200 Plänen ist jedes der drei Verkehrsmittel ein einziges Stück; im Mittel 4,2 statt 8,0 Stücke je Plan."""
    alle, stuecke, verstreut = 0, 0, 0
    for seed in range(1, 201):
        netz = N.stadt(3, 4, seed)
        g = S.netz_verteilt(netz, seed, "1:1:1", C.GEBUENDELT)
        v = S.netz_verteilt(netz, seed, "1:1:1", C.VERSTREUT)
        alle += all(N.komponenten(g, a) == 1 for a in (0, 1, 2))
        stuecke += sum(N.komponenten(g, a) for a in (0, 1, 2))
        verstreut += sum(N.komponenten(v, a) for a in (0, 1, 2))
    assert alle == 40
    assert S.zahl(S.dezimal(stuecke, 200, 1)) == "4,2" and S.zahl(S.dezimal(verstreut, 200, 1)) == "8,0"


def test_strecken_der_messplaene():
    anzahlen = [len(N.stadt(3, 4, s)[1]) for s in range(1, 201)]
    assert (min(anzahlen), max(anzahlen)) == (11, 17)


def test_stehen_zeilen():
    assert [werte(k) for _, k in ev.STEHEN_REGELN] == [(2, "5,20"), (75, "3,97"), (0, "6,86"), (2, "5,84"), (0, "6,86")]


def test_beliebige_karte_wie_ohne_meldung_auf_jedem_plan():
    assert ev.gleiche_werte("stehen_ohne", "stehen_beliebig") == 0


def test_diagonalen():
    assert [S.stat(f"diag2_{k}").einer for k in ("ohne", "karte", "jeder")] == [1, 36, 49]
    assert [S.stat(f"diag6_{k}").einer for k in ("ohne", "karte", "jeder")] == [0, 36, 92]
    assert [S.zahl(S.stat(f"diag2_{k}").mittel_zwei) for k in ("ohne", "karte")] == ["5,19", "3,83"]
    assert [S.zahl(S.stat(f"diag6_{k}").mittel_zwei) for k in ("ohne", "karte")] == ["5,85", "3,78"]


def test_beispielplan_je_verkehrsmittelzahl():
    erwartet = {1: ((None, 6), (None, 6)), 2: ((None, 6), (14, 5)), 3: ((None, 6), (9, 4)), 4: ((None, 6), (7, 4))}
    for m, (ohne, mit) in erwartet.items():
        b = ev.beispiel(m)
        assert (b.ohne, b.mit, b.jeder_zug) == (ohne, mit, (5, 3)), m


def test_beispielplan_strecken_je_verkehrsmittel():
    assert ev.anzahl_je_art(ev.beispiel_netz(3)) == [(0, "Bus", 7), (1, "Straßenbahn", 3), (2, "Fähre", 3)]
    assert [n for _, _, n in ev.anzahl_je_art(ev.beispiel_netz(1))] == [13]


def test_fast_alles_bus_laesst_oft_eine_art_leer():
    ohne = sum(min(N.teile(len(N.stadt(3, 4, s)[1]), (18, 1, 1))) == 0 for s in range(1, 201))
    assert ohne == 74
    netz = S.netz_verteilt(N.stadt(3, 4, 37), 37, "18:1:1", C.VERSTREUT)
    assert [n for _, _, n in ev.anzahl_je_art(netz)] == [12, 1]


def test_stellungen_und_mengen_der_rechnung():
    assert 2 ** C.STATIONEN == 4096
