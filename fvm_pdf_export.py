"""PDF-Bericht der aktuellen Einstellung (fpdf2, Standardschrift): Titel, die beiden Stadtpläne als Zeichnung, Verdikte und Tabellen.
Erst auf Klick erzeugt. Farben, Strichart und Formen wie im Stadtplan-Bild."""

from fpdf import FPDF

from fvm_plot import ARTEN_STIL, FARBE_HOF_RAND, FARBE_JAEGER, FARBE_STATION_RAND, jaeger_je_station

# Zeichen, die die Standardschrift (Latin-1) nicht kennt
ERSATZ = {"→": "->", "∞": "unendlich", "≤": "<=", "≥": ">=", "−": "-", "–": "-", "—": "-", "„": '"', "“": '"', "”": '"', "’": "'", "×": "x", "…": "..."}
STRICH_MM = {"solid": (0, 0), "dash": (2.5, 1.5), "dot": (0.8, 1.2), "dashdot": (2.5, 0.8)}
PLAN_BREITE = 90.0      # mm je Stadtplan (zwei nebeneinander)
RASTER_MM = 23.0        # Abstand zweier Stationen


def latin1(text: str) -> str:
    text = str(text).replace("**", "")
    for alt, neu in ERSATZ.items():
        text = text.replace(alt, neu)
    return text.encode("latin-1", "replace").decode("latin-1")


def _rgb(farbe: str):
    if farbe.startswith("#"):
        return tuple(int(farbe[i:i + 2], 16) for i in (1, 3, 5))
    return tuple(int(float(t)) for t in farbe[farbe.index("(") + 1:farbe.index(")")].split(",")[:3])


def _strich(pdf, strich):
    lang, luecke = STRICH_MM[strich]
    if lang:
        pdf.set_dash_pattern(dash=lang, gap=luecke)
    else:
        pdf.set_dash_pattern()


def zeichne_plan(pdf, netz, positionen, *, links, oben, jaeger=(), moeglich=()):
    """Stadtplan mit der oberen linken Station bei (links, oben); Rückgabe: die untere Kante der Zeichnung."""
    xs, ys = [p[0] for p in positionen], [p[1] for p in positionen]

    def ort(v):
        return links + (positionen[v][0] - min(xs)) * RASTER_MM, oben + (max(ys) - positionen[v][1]) * RASTER_MM

    def kreis(v, radius, stil="D"):
        x, y = ort(v)
        pdf.ellipse(x - radius, y - radius, 2 * radius, 2 * radius, style=stil)

    for v in sorted(set(moeglich)):
        pdf.set_fill_color(250, 214, 174)
        pdf.set_draw_color(*_rgb(FARBE_HOF_RAND))
        pdf.set_line_width(0.4)
        kreis(v, 7.0, "DF")
    for u, v, art in netz[1]:
        farbe, strich = ARTEN_STIL[art % len(ARTEN_STIL)]
        pdf.set_draw_color(*_rgb(farbe))
        pdf.set_line_width(0.9)
        _strich(pdf, strich)
        pdf.line(*ort(u), *ort(v))
    _strich(pdf, "solid")
    pdf.set_line_width(0.4)
    je_station = jaeger_je_station(jaeger)
    pdf.set_font("Helvetica", "B", 9)
    for v in range(netz[0]):
        x, y = ort(v)
        schrift = (17, 17, 17)
        if v in je_station:
            pdf.set_fill_color(*_rgb(FARBE_JAEGER))
            pdf.set_draw_color(*_rgb(FARBE_JAEGER))
            pdf.rect(x - 4.2, y - 4.2, 8.4, 8.4, style="DF")
            schrift = (255, 255, 255)
        else:
            pdf.set_fill_color(255, 255, 255)
            pdf.set_draw_color(*_rgb(FARBE_STATION_RAND))
            kreis(v, 3.8, "DF")
        pdf.set_text_color(*schrift)
        pdf.text(x - pdf.get_string_width(str(v)) / 2, y + 1.2, str(v))
    pdf.set_text_color(0, 0, 0)
    pdf.set_draw_color(0, 0, 0)
    return oben + (max(ys) - min(ys)) * RASTER_MM + 8


def _tabelle(pdf, kopf, zeilen):
    pdf.set_font("Helvetica", "", 9)
    with pdf.table(text_align="LEFT", line_height=5) as tabelle:
        for reihe in [kopf, *zeilen]:
            zeile = tabelle.row()
            for zelle in reihe:
                zeile.cell(latin1(zelle))


def bericht(titel, *, zeilen=(), plaene=(), legende="", tabellen=(), verdikte=(), fussnote="") -> bytes:
    """zeilen: (Bezeichnung, Wert); plaene: bis zu zwei (Überschrift, Argumente für zeichne_plan ohne links/oben); tabellen: (Überschrift, Kopf, Zeilen)."""
    pdf = FPDF()
    pdf.add_page()
    pdf.set_font("Helvetica", "B", 16)
    pdf.multi_cell(0, 8, latin1(titel), new_x="LMARGIN", new_y="NEXT")
    pdf.set_font("Helvetica", "", 11)
    for name, wert in zeilen:
        pdf.multi_cell(0, 6, latin1(f"{name}: {wert}"), new_x="LMARGIN", new_y="NEXT")
    if plaene:
        oben = pdf.get_y() + 4
        unten = oben
        for i, (ueberschrift, kwargs) in enumerate(plaene):
            links = pdf.l_margin + i * (PLAN_BREITE + 5)
            pdf.set_font("Helvetica", "B", 10)
            pdf.text(links, oben + 3, latin1(ueberschrift))
            unten = max(unten, zeichne_plan(pdf, links=links + 8, oben=oben + 14, **kwargs))
        pdf.set_y(unten)
        if legende:
            pdf.set_font("Helvetica", "I", 9)
            pdf.multi_cell(0, 5, latin1(legende), new_x="LMARGIN", new_y="NEXT")
    pdf.ln(3)
    pdf.set_font("Helvetica", "", 11)
    for text in verdikte:
        pdf.multi_cell(0, 6, latin1(text), new_x="LMARGIN", new_y="NEXT")
        pdf.ln(1)
    for ueberschrift, kopf, reihen in tabellen:
        pdf.ln(3)
        pdf.set_font("Helvetica", "B", 11)
        pdf.multi_cell(0, 6, latin1(ueberschrift), new_x="LMARGIN", new_y="NEXT")
        _tabelle(pdf, kopf, reihen)
    if fussnote:
        pdf.ln(4)
        pdf.set_font("Helvetica", "I", 9)
        pdf.multi_cell(0, 5, latin1(fussnote), new_x="LMARGIN", new_y="NEXT")
    return bytes(pdf.output())
