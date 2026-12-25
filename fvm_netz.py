"""Netze: Stadtpläne aus Stationen und Strecken, jede Strecke mit einem Verkehrsmittel. Nur Standardbibliothek und der eigene Zufallsgenerator.

Ein Netz ist (n, strecken) mit strecken = sortierte Liste von (u, v, art), u < v; die Stationen heißen 0 bis n-1, `art` ist die Nummer des Verkehrsmittels.
Alle Ergebnisse sind Listen oder Tupel in fester Reihenfolge (nie Reihenfolgen aus set oder dict)."""

from fvm_rng import SplitMix64

# Zufalls-Seed der Verkehrsmittel = MISCHUNG + Zufalls-Seed des Plans (eigener Strom neben dem Stadtplan)
MISCHUNG = 70000
# Jede Strecke bekommt ein Viertel 0..3; die Stufe sagt, welches Verkehrsmittel ein Viertel bei m Verkehrsmitteln hat. Jede Stufe teilt nur eine vorhandene Art.
KETTE_STUFE = {1: (0, 0, 0, 0), 2: (0, 0, 1, 1), 3: (0, 0, 1, 2), 4: (0, 3, 1, 2)}


def netz_aus(n, paare, art=0):
    """Netz aus Stationenpaaren; die Paare werden geordnet und sortiert, alle mit derselben Art."""
    return n, sorted((min(u, v), max(u, v), art) for u, v in paare)


def ring(n):
    return netz_aus(n, [(i, (i + 1) % n) for i in range(n)])


def gitter(zeilen, spalten):
    paare = []
    for z in range(zeilen):
        for s in range(spalten):
            v = z * spalten + s
            if s + 1 < spalten:
                paare.append((v, v + 1))
            if z + 1 < zeilen:
                paare.append((v, v + spalten))
    return netz_aus(zeilen * spalten, paare)


def stadt(zeilen, spalten, seed, p_extra=0.45, arten=3):
    """Zufälliger Stadtplan auf dem Gitter: die Gitterstrecken werden gemischt (Fisher-Yates); eine Strecke, die zwei noch getrennte Teile verbindet, gehört dazu,
    jede andere mit Wahrscheinlichkeit p_extra. Jede Strecke bekommt eine von `arten` Arten (diese werden von der Demo nicht gezeigt, siehe `kette`)."""
    zufall = SplitMix64(seed)
    n, alle = gitter(zeilen, spalten)
    rest = list(alle)
    for i in range(len(rest) - 1, 0, -1):
        j = zufall.below(i + 1)
        rest[i], rest[j] = rest[j], rest[i]
    wurzel = list(range(n))

    def finde(x):
        while wurzel[x] != x:
            wurzel[x] = wurzel[wurzel[x]]
            x = wurzel[x]
        return x

    strecken = []
    for u, v, _ in rest:
        a, b = finde(u), finde(v)
        nimm = a != b
        if nimm:
            wurzel[a] = b
        else:
            nimm = zufall.uniform() < p_extra
        if nimm:
            strecken.append((u, v, zufall.below(arten)))
    return n, sorted(strecken)


def teile(m, gewichte):
    """m Strecken nach ganzzahligen Gewichten auf Anzahlen verteilen (größte Reste; bei gleichem Rest die kleinere Nummer)."""
    summe = sum(gewichte)
    ganz = [m * g // summe for g in gewichte]
    rest = [m * g - ganz[i] * summe for i, g in enumerate(gewichte)]
    for i in sorted(range(len(gewichte)), key=lambda i: (-rest[i], i))[: m - sum(ganz)]:
        ganz[i] += 1
    return ganz


def _mischen(n, zufall):
    reihe = list(range(n))
    for i in range(n - 1, 0, -1):
        j = zufall.below(i + 1)
        reihe[i], reihe[j] = reihe[j], reihe[i]
    return reihe


def verlosen(netz, seed, anzahlen):
    """Neue Verkehrsmittel auf denselben Strecken: genau anzahlen[a] Strecken der Art a, zufällig verteilt (Fisher-Yates)."""
    n, strecken = netz
    if sum(anzahlen) != len(strecken):
        raise ValueError("Die Anzahlen passen nicht zur Zahl der Strecken")
    reihe = _mischen(len(strecken), SplitMix64(seed))
    art = [a for a, anz in enumerate(anzahlen) for _ in range(anz)]
    neu = [None] * len(strecken)
    for platz, strecke in enumerate(reihe):
        neu[strecke] = art[platz]
    return n, [(u, v, neu[i]) for i, (u, v, _) in enumerate(strecken)]


def breitensuche_reihenfolge(netz, start):
    """Nummern der Strecken in der Reihenfolge, in der eine Breitensuche ab `start` sie erreicht."""
    reihe, gesehen, rand = [], [start], [start]
    while rand:
        u = rand.pop(0)
        for i, (a, b, _) in enumerate(netz[1]):
            if u in (a, b) and i not in reihe:
                reihe.append(i)
                v = a + b - u
                if v not in gesehen:
                    gesehen.append(v)
                    rand.append(v)
    return reihe


def linien(netz, seed, anzahlen):
    """Wie `verlosen`, aber die Verkehrsmittel folgen der Reihenfolge einer Breitensuche ab einer Zufallsstation: Strecken derselben Art liegen beieinander."""
    n, strecken = netz
    if sum(anzahlen) != len(strecken):
        raise ValueError("Die Anzahlen passen nicht zur Zahl der Strecken")
    reihe = breitensuche_reihenfolge(netz, SplitMix64(seed).below(n))
    if len(reihe) != len(strecken):
        raise ValueError("Der Stadtplan ist nicht zusammenhängend")
    art = [a for a, anz in enumerate(anzahlen) for _ in range(anz)]
    neu = dict(zip(reihe, art))
    return n, [(u, v, neu[i]) for i, (u, v, _) in enumerate(strecken)]


def kette(netz, seed, m):
    """Die geschachtelte Kette mit m = 1 bis 4 Verkehrsmitteln: die Strecken werden auf vier gleich große Viertel verlost, die Stufe m fasst sie zusammen."""
    anzahl = len(netz[1])
    viertel = [anzahl // 4 + (i < anzahl % 4) for i in range(4)]
    n, strecken = verlosen(netz, MISCHUNG + seed, viertel)
    stufe = KETTE_STUFE[m]
    return n, [(u, v, stufe[a]) for u, v, a in strecken]


def komponenten(netz, art):
    """Zahl der zusammenhängenden Stücke, die die Strecken der Art `art` bilden (0, wenn es keine gibt)."""
    paare = [(u, v) for u, v, a in netz[1] if a == art]
    gruppen = []
    for u, v in paare:
        passend = [g for g in gruppen if u in g or v in g]
        neu = {u, v}.union(*passend)
        gruppen = [g for g in gruppen if g not in passend] + [neu]
    return len(gruppen)


def gitter_positionen(zeilen, spalten):
    """Koordinaten fürs Bild, Zeile 0 oben. Nur zum Zeichnen: nichts rechnet damit."""
    return [(s, -z) for z in range(zeilen) for s in range(spalten)]


def nachbarmasken(netz, offen=False, art=None):
    """Bitmaske der Nachbarn je Station; abgeschlossen (mit der Station selbst), wenn offen=False; mit `art` nur die Strecken dieser Art."""
    n, strecken = netz
    masken = [0 if offen else 1 << v for v in range(n)]
    for u, v, a in strecken:
        if art is None or a == art:
            masken[u] |= 1 << v
            masken[v] |= 1 << u
    return masken


def nachbarn(netz):
    """Abgeschlossene Nachbarschaft je Station (mit der Station selbst: Jäger dürfen stehen bleiben), aufsteigend."""
    n = netz[0]
    masken = nachbarmasken(netz)
    return [[v for v in range(n) if masken[u] >> v & 1] for u in range(n)]
