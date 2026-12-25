"""Stadtplan-Bild und PDF-Zeichnung: Formen, Farben, Strichart je Verkehrsmittel, Beschriftungen, feste Achsen."""

import fvm_constants as C
import fvm_evaluation as ev
import fvm_netz as N
import fvm_pdf_export as P
import fvm_plot as V

NETZ = N.kette(N.stadt(3, 4, 37), 37, 3)
POS = ev.positionen()


def spur(fig, name):
    return next(t for t in fig.data if t.name == name)


def texte(fig):
    return [a.text for a in fig.layout.annotations if a.text]


def test_form_und_farbe_nie_nur_farbe():
    fig = V.stadtplan(NETZ, POS, jaeger=(4,), moeglich=(6, 7), art_namen=ev.arten_namen(NETZ))
    assert spur(fig, "Jäger").marker.symbol == "square" and spur(fig, "Jäger").marker.color == V.FARBE_JAEGER
    assert list(spur(fig, "Hier kann er sein").x) == [2, 3]
    assert texte(fig) == ["Jäger"]
    assert len(spur(fig, "Station").x) == 12
    striche = [spur(fig, n).line.dash for n in ("Bus", "Straßenbahn", "Fähre")]
    assert striche == ["solid", "dash", "dot"]
    assert len({spur(fig, n).line.color for n in ("Bus", "Straßenbahn", "Fähre")}) == 3


def test_vier_arten_vier_striche():
    netz = N.kette(N.stadt(3, 4, 37), 37, 4)
    fig = V.stadtplan(netz, POS, art_namen=ev.arten_namen(netz))
    assert sorted(spur(fig, n).line.dash for n in C.ARTEN_NAMEN) == sorted(V.STRICH_NAMEN)


def test_achsen_fest_gleicher_massstab_kein_ziehen():
    fig = V.stadtplan(NETZ, POS)
    assert fig.layout.xaxis.fixedrange and fig.layout.yaxis.fixedrange
    assert fig.layout.yaxis.scaleanchor == "x" and fig.layout.yaxis.scaleratio == 1 and fig.layout.dragmode is False


def test_zwei_jaeger_auf_einer_station_und_pfeile():
    fig = V.stadtplan(NETZ, POS, jaeger=(5, 5), pfeile=[(1, 5)])
    assert "J1 + J2" in texte(fig)
    assert any(a.showarrow and (a.ax, a.ay) == POS[1] for a in fig.layout.annotations)


def test_ohne_moeglich_kein_hof():
    fig = V.stadtplan(NETZ, POS, jaeger=(0,), moeglich=())
    assert not [t for t in fig.data if t.name == "Hier kann er sein"]


def test_pdf_bericht_mit_zwei_plaenen_und_tabellen():
    daten = P.bericht("Titel – „Ü“ →", zeilen=[("a", 1)], legende="Legende",
                      plaene=[("A", dict(netz=NETZ, positionen=POS, jaeger=(0, 0), moeglich=(1,))),
                              ("B", dict(netz=NETZ, positionen=POS, jaeger=(3,), moeglich=()))],
                      verdikte=["**Ja** ≤ 3"], tabellen=[("T", ["x", "y"], [["1", "2"]])], fussnote="Fuß")
    assert daten[:5] == b"%PDF-" and len(daten) > 2000
    assert P.latin1("**a** – → ∞ ≤ „x“ 漢") == 'a - -> unendlich <= "x" ?'
    assert P._rgb("#1f6fd1") == (31, 111, 209) and P._rgb("rgba(242,142,43,0.40)") == (242, 142, 43)
