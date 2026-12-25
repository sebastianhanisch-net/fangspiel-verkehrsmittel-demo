"""Verdikte, Texte und Tabellen (reine Funktionen; die App ruft st.<Art>(Text)). Jede Zahl kommt als Argument herein."""

from dataclasses import dataclass

import fvm_constants as C
import fvm_netz as N
import fvm_studie as S
from fvm_spiel import fangzeiten


@dataclass(frozen=True)
class Beispiel:
    """Garantierte Fangzeiten auf dem Beispielplan: (ein Jäger, zwei Jäger), None = nie sicher."""
    ohne: tuple
    mit: tuple
    jeder_zug: tuple


def beispiel_netz(m: int):
    return N.kette(N.stadt(C.ZEILEN, C.SPALTEN, C.PLAN_SEED), C.PLAN_SEED, m)


def beispiel(m: int) -> Beispiel:
    netz = beispiel_netz(m)
    return Beispiel(fangzeiten(netz), fangzeiten(netz, karte=True), fangzeiten(netz, jeder_zug=True))


def positionen():
    return N.gitter_positionen(C.ZEILEN, C.SPALTEN)


def arten_namen(netz):
    """Namen der Verkehrsmittel 0 bis zur höchsten benutzten Art-Nummer."""
    return C.ARTEN_NAMEN[: max(a for _, _, a in netz[1]) + 1]


def anzahl_je_art(netz):
    """(Art-Nummer, Name, Zahl der Strecken) je vorkommender Art, in der Reihenfolge der Art-Nummern."""
    zaehler = {}
    for _, _, a in netz[1]:
        zaehler[a] = zaehler.get(a, 0) + 1
    return [(a, C.ARTEN_NAMEN[a], zaehler[a]) for a in sorted(zaehler)]


def arten_satz(netz) -> str:
    return ", ".join(f"{name} auf {anzahl} Strecken" if anzahl != 1 else f"{name} auf 1 Strecke" for _, name, anzahl in anzahl_je_art(netz))


def runden_text(t: int) -> str:
    return "1 Runde" if t == 1 else f"{t} Runden"


def fang_text(t) -> str:
    return "nie sicher" if t is None else runden_text(t)


def jaeger_text(anzahl: int) -> str:
    return "ein Jäger" if anzahl == 1 else "zwei Jäger"


def zahl(x) -> str:
    return S.zahl(x)


def verdict_bild(m: int, b: Beispiel) -> tuple[str, str]:
    """Was die Fahrkarte auf dem Beispielplan bringt, mit m Verkehrsmitteln."""
    if m == 1:
        return "info", (f"**Mit nur einem Verkehrsmittel sagt die Fahrkarte nichts.** Ein Jäger fängt ihn auf diesem Stadtplan nie sicher, zwei Jäger brauchen "
                        f"mit wie ohne Fahrkarte {runden_text(b.ohne[1])}.")
    eins_ohne, eins_mit = b.ohne[0], b.mit[0]
    zwei = f"Zwei Jäger brauchen mit Fahrkarte {runden_text(b.mit[1])}, ohne {runden_text(b.ohne[1])}."
    if eins_mit is None:
        return "info", f"**Ein Jäger reicht hier auch mit Fahrkarte nicht.** {zwei}"
    if eins_ohne is None:
        return "success", f"**Mit Fahrkarte reicht ein Jäger:** Er fängt ihn hier in {runden_text(eins_mit)}, ohne Fahrkarte nie sicher. {zwei}"
    return "success", f"**Die Fahrkarte beschleunigt:** ein Jäger braucht {runden_text(eins_mit)} statt {runden_text(eins_ohne)}. {zwei}"


def verdict_kern(m: int, ohne: S.Stat, mit: S.Stat, jeder_zug: S.Stat) -> tuple[str, str]:
    """Die Kernfrage über die Zufallspläne: ohne Meldung, mit dem Verkehrsmittel (m zur Wahl), mit dem Standort nach jedem Zug."""
    n = ohne.plaene
    if m == 1:
        return "info", (f"**Ein einziges Verkehrsmittel verrät nichts.** Ein Jäger fängt mit und ohne Fahrkarte auf {mit.einer} von {n} Plänen sicher, "
                        f"zwei Jäger brauchen im Mittel {zahl(mit.mittel_zwei)} Runden.")
    if mit.einer > ohne.einer:
        return "success", (f"**Die Fahrkarte verrät viel, wenn er ziehen muss:** Ein Jäger fängt mit ihr auf {mit.einer} von {n} Plänen sicher, ohne sie auf "
                           f"{ohne.einer} (mit dem Standort nach jedem Zug auf {jeder_zug.einer}). Zwei Jäger brauchen im Mittel {zahl(mit.mittel_zwei)} "
                           f"statt {zahl(ohne.mittel_zwei)} Runden, mit dem Standort nach jedem Zug {zahl(jeder_zug.mittel_zwei)}.")
    return "info", (f"**Hier bringt die Fahrkarte dem einzelnen Jäger nichts:** {mit.einer} von {n} Plänen, ohne sie {ohne.einer}. Zwei Jäger brauchen "
                    f"im Mittel {zahl(mit.mittel_zwei)} statt {zahl(ohne.mittel_zwei)} Runden.")


def verdict_verteilung(verteilung: str, anordnung: str, gewaehlt: S.Stat, gleich: S.Stat, anders: S.Stat) -> tuple[str, str]:
    """Verteilung und Anordnung: `gleich` = 1:1:1 in derselben Anordnung, `anders` = gleiche Verteilung in der anderen Anordnung."""
    n = gewaehlt.plaene
    teile = [f"Ein Jäger fängt auf {gewaehlt.einer} von {n} Plänen sicher, zwei Jäger brauchen im Mittel {zahl(gewaehlt.mittel_zwei)} Runden."]
    if verteilung != C.DEFAULT_VERTEILUNG:
        teile.append(f"Gleich verteilt wären es {gleich.einer} Pläne und {zahl(gleich.mittel_zwei)} Runden.")
    andere = "verstreut" if anordnung == C.GEBUENDELT else "gebündelt"
    eins = "seltener" if gewaehlt.einer < anders.einer else "öfter" if gewaehlt.einer > anders.einer else "gleich oft"
    zwei = "schneller" if gewaehlt.summe_zwei < anders.summe_zwei else "langsamer" if gewaehlt.summe_zwei > anders.summe_zwei else "gleich schnell"
    teile.append(f"Gegenüber {andere}en Arten gilt: ein Jäger reicht {eins} ({gewaehlt.einer} gegen {anders.einer} Pläne), zwei Jäger sind {zwei} "
                 f"({zahl(gewaehlt.mittel_zwei)} gegen {zahl(anders.mittel_zwei)} Runden).")
    return "info", " ".join(teile)


def vergleich_zeilen(m: int, ohne: S.Stat, mit: S.Stat, jeder_zug: S.Stat, b: Beispiel) -> tuple[list, list]:
    """(Kopf, Zeilen): was die Jäger erfahren, über die Zufallspläne und auf dem Beispielplan."""
    kopf = ["Die Jäger erfahren", f"ein Jäger fängt sicher (von {ohne.plaene} Plänen)", "zwei Jäger: Runden im Mittel", "Beispielplan: ein / zwei Jäger"]
    stufen = [("nichts", ohne, b.ohne), (f"je Zug das Verkehrsmittel ({m if m > 1 else 'nur eines'}{' zur Wahl' if m > 1 else ''})", mit, b.mit),
              ("nach jedem Zug den Standort", jeder_zug, b.jeder_zug)]
    zeilen = [[name, str(s.einer), zahl(s.mittel_zwei), f"{fang_text(x[0])} / {fang_text(x[1])}"] for name, s, x in stufen]
    return kopf, zeilen


def verteilung_tabelle(statistiken: dict) -> tuple[list, list]:
    """(Kopf, Zeilen) der acht Zellen; `statistiken`: {(Verteilung, Anordnung): Stat}."""
    kopf = ["Verteilung", "Anordnung", "ein Jäger fängt sicher", "zwei Jäger: Runden im Mittel"]
    zeilen = []
    for verteilung in C.VERTEILUNGEN:
        for anordnung in C.ANORDNUNGEN:
            s = statistiken[verteilung, anordnung]
            zeilen.append([C.VERTEILUNG_NAMEN[verteilung], C.ANORDNUNGEN[anordnung], f"{s.einer} von {s.plaene}", zahl(s.mittel_zwei)])
    return kopf, zeilen


def stehen_tabelle(zeilen_daten) -> tuple[list, list]:
    """(Kopf, Zeilen); `zeilen_daten`: Liste von (Regel, Stat)."""
    kopf = ["Regel", "ein Jäger fängt sicher", "zwei Jäger: Runden im Mittel"]
    return kopf, [[name, f"{s.einer} von {s.plaene}", zahl(s.mittel_zwei)] for name, s in zeilen_daten]


STEHEN_REGELN = (
    ("Er muss ziehen, ohne Fahrkarte", "ohne"),
    ("Er muss ziehen, mit Fahrkarte", "kette3"),
    ("Stehen erlaubt, ohne Fahrkarte", "stehen_ohne"),
    ("Stehen erlaubt, mit Fahrkarte, „steht“ wird gemeldet", "stehen_signal"),
    ("Stehen erlaubt, mit Fahrkarte, wer steht, zeigt eine beliebige Karte", "stehen_beliebig"),
)


def stehen_daten():
    return [(name, S.stat(k)) for name, k in STEHEN_REGELN]


def gleiche_werte(a: str, b: str) -> int:
    """Auf wie vielen Plänen die Werte zweier Messreihen verschieden sind (beide Jägerzahlen)."""
    return sum(x != y for x, y in zip(S.werte(a), S.werte(b)))


def verdict_stehen(ohne: S.Stat, mit: S.Stat, stehen_ohne: S.Stat, signal: S.Stat, abweichungen_beliebig: int) -> tuple[str, str]:
    """Warum der Flüchtige ziehen muss: Vergleich der Regeln."""
    n = ohne.plaene
    karte = (f"Darf er stehen bleiben und zeigt dann eine beliebige Karte, war die Fangzeit mit Fahrkarte auf allen {n} Plänen dieselbe wie ohne"
             if abweichungen_beliebig == 0 else
             f"Darf er stehen bleiben und zeigt dann eine beliebige Karte, wich die Fangzeit mit Fahrkarte auf {abweichungen_beliebig} von {n} Plänen ab")
    return "warning", (f"{karte} (gemessen, kein Satz). Wird „steht“ gemeldet, fängt ein Jäger auf {signal.einer} statt {stehen_ohne.einer} Plänen sicher (mit "
                       f"Zugzwang auf {mit.einer}), zwei Jäger brauchen {zahl(signal.mittel_zwei)} statt {zahl(stehen_ohne.mittel_zwei)} Runden. "
                       f"Schon der Zwang selbst verkürzt die Jagd ohne Fahrkarte von {zahl(stehen_ohne.mittel_zwei)} auf {zahl(ohne.mittel_zwei)} Runden, "
                       f"die Fahrkarte dann weiter auf {zahl(mit.mittel_zwei)}.")


def runde_text(partie_jaeger: int, nummer: int, vorher, nachher, art, gefangen: bool) -> str:
    """Ein Satz zur Runde im Abspielbild."""
    if nummer == 0:
        return f"**Start:** {'Der Jäger steht' if partie_jaeger == 1 else 'Die Jäger stehen'} auf {_stationsliste(nachher)}."
    if partie_jaeger == 1:
        zug = f"Der Jäger bleibt auf {nachher[0]}" if vorher == nachher else f"Der Jäger geht von {vorher[0]} nach {nachher[0]}"
    else:
        zug = f"Die Jäger stehen danach auf {_stationsliste(nachher)}"
    if gefangen:
        return f"**Runde {nummer}:** {zug}. **Der Flüchtige ist gefangen**, es kommt keine Fahrkarte mehr."
    return f"**Runde {nummer}:** {zug}. Fahrkarte des Flüchtigen: **{C.ARTEN_NAMEN[art]}**."


def _stationsliste(stationen) -> str:
    if len(stationen) == 1:
        return f"Station {stationen[0]}"
    return "Station " + " und ".join(str(v) for v in stationen)
