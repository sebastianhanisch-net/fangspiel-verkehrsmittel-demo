"""Verdikte an von Hand gesetzten Werten: jede Zahl im Text und jede Verzweigung."""

import fvm_evaluation as ev
import fvm_studie as S


def stat(einer, summe, n=10):
    return S.Stat(n, einer, n, summe)


def test_runden_und_fang_text():
    assert ev.runden_text(1) == "1 Runde" and ev.runden_text(2) == "2 Runden"
    assert ev.fang_text(None) == "nie sicher" and ev.jaeger_text(1) == "ein Jäger" and ev.jaeger_text(2) == "zwei Jäger"


def test_bild_ein_verkehrsmittel():
    art, text = ev.verdict_bild(1, ev.Beispiel((None, 6), (None, 6), (5, 3)))
    assert art == "info" and "sagt die Fahrkarte nichts" in text and "6 Runden" in text


def test_bild_karte_macht_einen_jaeger_moeglich():
    art, text = ev.verdict_bild(3, ev.Beispiel((None, 6), (9, 4), (5, 3)))
    assert art == "success" and "in 9 Runden" in text and "ohne Fahrkarte nie sicher" in text and "Fahrkarte 4 Runden, ohne 6 Runden" in text


def test_bild_karte_reicht_nicht_und_karte_beschleunigt():
    art, text = ev.verdict_bild(2, ev.Beispiel((None, 7), (None, 5), (5, 3)))
    assert art == "info" and "auch mit Fahrkarte nicht" in text and "5 Runden" in text and "7 Runden" in text
    art, text = ev.verdict_bild(2, ev.Beispiel((12, 7), (9, 5), (5, 3)))
    assert art == "success" and "9 Runden statt 12 Runden" in text


def test_kern_ein_verkehrsmittel():
    art, text = ev.verdict_kern(1, stat(2, 52), stat(2, 52), stat(5, 30))
    assert art == "info" and "auf 2 von 10 Plänen" in text and "5,20" in text


def test_kern_karte_hilft():
    art, text = ev.verdict_kern(3, stat(2, 52), stat(7, 40), stat(9, 30))
    assert art == "success"
    for zahl in ("auf 7 von 10", "ohne sie auf 2", "nach jedem Zug auf 9", "4,00 statt 5,20", "3,00"):
        assert zahl in text, zahl


def test_kern_karte_hilft_nicht():
    art, text = ev.verdict_kern(2, stat(2, 52), stat(2, 40), stat(9, 30))
    assert art == "info" and "nichts" in text and "4,00 statt 5,20" in text


def test_verteilung_verdikt_richtungen():
    art, text = ev.verdict_verteilung("3:1:1", "verstreut", stat(6, 40), stat(9, 38), stat(2, 34))
    assert art == "info" and "auf 6 von 10" in text and "Gleich verteilt wären es 9 Pläne und 3,80" in text
    assert "gebündelten Arten" in text and "öfter (6 gegen 2 Pläne)" in text and "langsamer (4,00 gegen 3,40 Runden)" in text
    _, text = ev.verdict_verteilung("1:1:1", "gebuendelt", stat(2, 34), stat(2, 34), stat(6, 40))
    assert "Gleich verteilt wären" not in text and "verstreuten Arten" in text and "seltener (2 gegen 6 Pläne)" in text and "schneller (3,40 gegen 4,00" in text
    _, text = ev.verdict_verteilung("1:1:1", "gebuendelt", stat(2, 34), stat(2, 34), stat(2, 34))
    assert "gleich oft" in text and "gleich schnell" in text


def test_stehen_verdikt():
    art, text = ev.verdict_stehen(stat(2, 52), stat(7, 40), stat(0, 69), stat(2, 58), 0)
    assert art == "warning" and "dieselbe wie ohne" in text
    for zahl in ("2 statt 0", "Zugzwang auf 7", "5,80 statt 6,90", "6,90 auf 5,20", "weiter auf 4,00"):
        assert zahl in text, zahl
    _, text = ev.verdict_stehen(stat(2, 52), stat(7, 40), stat(0, 69), stat(2, 58), 3)
    assert "auf 3 von 10 Plänen ab" in text


def test_tabellen():
    kopf, zeilen = ev.vergleich_zeilen(3, stat(2, 52), stat(7, 40), stat(9, 30), ev.Beispiel((None, 6), (9, 4), (5, 3)))
    assert len(kopf) == 4 and zeilen[0][1:] == ["2", "5,20", "nie sicher / 6 Runden"] and zeilen[1][3] == "9 Runden / 4 Runden"
    assert "(3 zur Wahl)" in zeilen[1][0]
    kopf, zeilen = ev.vergleich_zeilen(1, stat(2, 52), stat(2, 52), stat(9, 30), ev.Beispiel((None, 6), (None, 6), (5, 3)))
    assert "(nur eines)" in zeilen[1][0]
    kopf, zeilen = ev.stehen_tabelle([("R", stat(3, 45))])
    assert zeilen == [["R", "3 von 10", "4,50"]]


def test_runde_text_start_zug_und_fang():
    assert ev.runde_text(1, 0, (0,), (0,), None, False) == "**Start:** Der Jäger steht auf Station 0."
    assert "Die Jäger stehen auf Station 0 und 3" in ev.runde_text(2, 0, (0, 3), (0, 3), None, False)
    assert ev.runde_text(1, 2, (1,), (2,), 1, False) == "**Runde 2:** Der Jäger geht von 1 nach 2. Fahrkarte des Flüchtigen: **Straßenbahn**."
    assert "bleibt auf 2" in ev.runde_text(1, 3, (2,), (2,), 0, False)
    assert "gefangen" in ev.runde_text(1, 4, (2,), (3,), None, True)
    assert "Die Jäger stehen danach auf Station 1 und 4" in ev.runde_text(2, 1, (0, 3), (1, 4), 0, False)
