"""Exakte Lösung des Fangspiels ohne Sicht: die Jäger kennen den Flüchtigen nie, nur (je nach Regel) das Verkehrsmittel jedes Fluchtzugs.

Regeln: c Jäger und der Flüchtige stehen auf Stationen. Je Runde ziehen erst die Jäger (jeder höchstens eine Strecke, Stehen erlaubt), dann der Flüchtige (höchstens
eine Strecke, nie auf einen Jäger). Trifft ein Jäger den Flüchtigen, ist er gefangen. Im Hauptspiel muss der Flüchtige jede Runde ziehen (`zwang`): wer nicht ziehen
kann, ist gefangen. Gesucht ist der **sichere** Fang: der Flüchtige kennt den Plan der Jäger.

Wissen der Jäger = Menge der möglichen Stationen als Bitmaske. W[Stellung][Menge] = kleinste Rundenzahl, in der die Jäger von dort sicher fangen:

    W(C, leer) = 0,  W(C, S) = min über Jägerzüge C' von (1 + max über die gemeldeten Verkehrsmittel a von W(C', Folgemenge(S, C', a)))

Nur ganze Zahlen; die Iteration endet, wenn sich nichts mehr ändert."""

from itertools import combinations_with_replacement, product

import numpy as np

from fvm_netz import nachbarmasken, nachbarn

NIE = 250                     # Rundenzahl „nicht sicher zu fangen“ (alle Fangzeiten liegen weit darunter; Werte in uint8)


class Spiel:
    def __init__(self, netz, jaeger, *, karte=False, zwang=True, stehen_signal=False, jeder_zug=False):
        """karte: bei jedem Fluchtzug wird das Verkehrsmittel gemeldet. zwang: der Flüchtige muss ziehen.
        stehen_signal: nur mit zwang=False: wer stehen bleibt, wird als „steht“ gemeldet (mit zwang=False und karte=True, ohne stehen_signal, zeigt ein Stehender
        eine beliebige Karte). jeder_zug: nach jedem Fluchtzug wird stattdessen der Standort gemeldet."""
        if stehen_signal and zwang:
            raise ValueError("stehen_signal hat ohne Stehenbleiben keinen Sinn")
        n, strecken = netz
        self.netz, self.n, self.jaeger = netz, n, jaeger
        self.jeder_zug = jeder_zug
        self.stellungen = list(combinations_with_replacement(range(n), jaeger))
        nummer = {s: i for i, s in enumerate(self.stellungen)}
        listen = nachbarn(netz)
        self.zuege = [np.array(sorted({nummer[tuple(sorted(w))] for w in product(*(listen[u] for u in s))})) for s in self.stellungen]
        self.voll = 1 << n
        self.besetzt = [sum({1 << v for v in s}) for s in self.stellungen]
        # Arten der Meldung; None = alle Strecken zusammen
        self.arten = sorted({a for _, _, a in strecken}) if karte and not jeder_zug else [None]
        offen = zwang or stehen_signal
        masken = [nachbarmasken(netz, offen=offen, art=a) for a in self.arten]
        if stehen_signal:
            self.arten = self.arten + ["steht"]
            masken.append([1 << v for v in range(n)])
        menge = np.arange(self.voll, dtype=np.int64)
        besetzt = np.array(self.besetzt, dtype=np.int64)
        frei = (self.voll - 1) ^ besetzt[:, None]
        zeile = (np.arange(len(self.stellungen), dtype=np.int64) * self.voll)[:, None]
        # idx[a][C'][S] = flacher Index (C', mögliche Stationen nach Jägerzug C' und Fluchtzug mit Art a)
        self.idx = []
        for m in masken:
            tabelle = np.zeros(self.voll, dtype=np.int64)
            for v in range(n):
                tabelle[1 << v:1 << (v + 1)] = tabelle[: 1 << v] | m[v]
            folge = tabelle[menge[None, :] & frei] & frei
            self.idx.append((zeile + folge).astype(np.int32))
        self.werte = self._loesen()

    def _groesster_einzelner(self, v):
        """tab[C'][S] = größter Wert v[C'][{x}] über alle x in S (0 für die leere Menge): der Wert, wenn der Standort gemeldet wird."""
        tab = np.zeros_like(v)
        for x in range(self.n):
            tab[:, 1 << x:1 << (x + 1)] = np.maximum(tab[:, : 1 << x], v[:, 1 << x][:, None])
        return tab

    def nach_zug(self, v):
        """val[C'][S] = Restrunden, wenn die Jäger jetzt nach C' ziehen."""
        quelle = (self._groesster_einzelner(v) if self.jeder_zug else v).ravel()
        val = quelle[self.idx[0]]
        for i in self.idx[1:]:
            np.maximum(val, quelle[i], out=val)
        np.minimum(val + 1, NIE, out=val)
        return val

    def _loesen(self):
        v = np.full((len(self.stellungen), self.voll), NIE, dtype=np.uint8)
        v[:, 0] = 0
        while True:
            val = self.nach_zug(v)
            neu = np.empty_like(v)
            for i, z in enumerate(self.zuege):
                neu[i] = val[z].min(axis=0)
            neu[:, 0] = 0
            if np.array_equal(neu, v):
                return v
            v = neu

    # --- Ergebnisse ------------------------------------------------------------------------------------------------------------------------

    def startmenge(self, i):
        return (self.voll - 1) ^ self.besetzt[i]

    def startstellung(self):
        """(Nummer der Startstellung mit der kleinsten Fangzeit, diese Fangzeit); bei Gleichstand die kleinste Stationsliste. (None, None): nie sicher."""
        werte = [int(self.werte[i, self.startmenge(i)]) for i in range(len(self.stellungen))]
        beste = min(werte)
        if beste >= NIE:
            return None, None
        return werte.index(beste), beste

    @property
    def runden(self):
        """Garantierte Fangzeit bei freier Wahl der Startstellung; None, wenn die Jäger nie sicher fangen."""
        return self.startstellung()[1]

    def runden_mit_start(self):
        """Fangzeit, wenn die Jäger zuerst ihre Stationen wählen und der Flüchtige dann sichtbar seinen Start (nur mit jeder_zug=True)."""
        if not self.jeder_zug:
            raise ValueError("Der Start ist nur bei Ortung nach jedem Zug bekannt")
        werte = [max(int(self.werte[i, 1 << x]) for x in range(self.n) if not self.besetzt[i] >> x & 1) for i in range(len(self.stellungen))]
        return None if min(werte) >= NIE else min(werte)


def fangzeiten(netz, **regeln):
    """(Fangzeit mit einem Jäger, mit zwei Jägern); None, wenn nicht sicher zu fangen."""
    return tuple(Spiel(netz, c, **regeln).runden for c in (1, 2))
