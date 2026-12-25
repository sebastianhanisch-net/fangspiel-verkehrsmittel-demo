"""Das Stadtplan-Bild: Stationen als nummerierte Kreise, Strecken nach Verkehrsmittel (Farbe und Strichart), Jäger als blaues Quadrat, die möglichen Stationen
des Flüchtigen als heller oranger Hof. Farbe ist nie das einzige Merkmal (Form, Strichart, Beschriftung und Legende). Alle Achsen fest, gleicher Maßstab, keine Klicks.

Netz = (n, [(u, v, art)]), `positionen` = Liste (x, y) je Station."""

import plotly.graph_objects as go

FARBE_JAEGER = "#1f6fd1"
FARBE_HOF = "rgba(242,142,43,0.40)"
FARBE_HOF_RAND = "#f28e2b"
FARBE_STRECKE = "rgba(128,128,128,0.85)"
FARBE_STATION = "#ffffff"
FARBE_STATION_RAND = "#4a4a4a"
FARBE_PFEIL = "#1f6fd1"
# je Verkehrsmittel (Farbe, Strichart); Reihenfolge = Nummer der Art
ARTEN_STIL = (("#3a7d44", "solid"), ("#8c5a2b", "dash"), ("#6a5acd", "dot"), ("#c2185b", "dashdot"))
STRICH_NAMEN = {"solid": "durchgezogen", "dash": "gestrichelt", "dot": "gepunktet", "dashdot": "Strich-Punkt"}

GROESSE_STATION = 30
GROESSE_FIGUR = 34
GROESSE_HOF = 54


def jaeger_namen(anzahl):
    """„Jäger“ bei einem, sonst J1, J2, …"""
    return ["Jäger"] if anzahl == 1 else [f"J{i + 1}" for i in range(anzahl)]


def jaeger_je_station(jaeger):
    """{Station: [Namen der Jäger dort]}."""
    je = {}
    for name, v in zip(jaeger_namen(len(jaeger)), jaeger):
        je.setdefault(v, []).append(name)
    return je


def _linie(positionen, paare):
    xs, ys = [], []
    for u, v in paare:
        xs += [positionen[u][0], positionen[v][0], None]
        ys += [positionen[u][1], positionen[v][1], None]
    return xs, ys


def _strecken_spuren(netz, positionen, art_namen):
    spuren = []
    if not art_namen:
        xs, ys = _linie(positionen, [(u, v) for u, v, _ in netz[1]])
        if xs:
            spuren.append(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=FARBE_STRECKE, width=4), name="Strecke", hoverinfo="skip"))
        return spuren
    for art, name in enumerate(art_namen):
        paare = [(u, v) for u, v, a in netz[1] if a == art]
        if paare:
            farbe, strich = ARTEN_STIL[art % len(ARTEN_STIL)]
            xs, ys = _linie(positionen, paare)
            spuren.append(go.Scatter(x=xs, y=ys, mode="lines", line=dict(color=farbe, width=4, dash=strich), name=name, hoverinfo="skip"))
    return spuren


def stadtplan(netz, positionen, *, jaeger=(), moeglich=(), moeglich_name="Hier kann er sein", art_namen=None, pfeile=(), hoehe=380):
    """Die Figur.

    jaeger: Stationen der Jäger (mehrere auf einer Station erlaubt); moeglich: Stationen mit Hof;
    art_namen: Namen der Verkehrsmittel je Art (dann Farbe und Strichart je Art); pfeile: Paare (von, nach) für die Jägerzüge."""
    n = netz[0]
    fig = go.Figure()
    xs_alle, ys_alle = [p[0] for p in positionen], [p[1] for p in positionen]
    # unsichtbare Ecken halten den Rand frei (Achsen mit gleichem Maßstab vertragen keinen festen Bereich)
    fig.add_trace(go.Scatter(x=[min(xs_alle) - 0.45, max(xs_alle) + 0.45], y=[min(ys_alle) - 0.45, max(ys_alle) + 0.55], mode="markers",
                             marker=dict(opacity=0), hoverinfo="skip", showlegend=False))
    moeglich = sorted(set(moeglich))
    if moeglich:
        fig.add_trace(go.Scatter(x=[positionen[v][0] for v in moeglich], y=[positionen[v][1] for v in moeglich], mode="markers", name=moeglich_name,
                                 marker=dict(size=GROESSE_HOF, color=FARBE_HOF, line=dict(color=FARBE_HOF_RAND, width=2)), hoverinfo="skip"))
    for spur in _strecken_spuren(netz, positionen, art_namen):
        fig.add_trace(spur)
    fig.add_trace(go.Scatter(x=[positionen[v][0] for v in range(n)], y=[positionen[v][1] for v in range(n)], mode="markers+text", name="Station",
                             marker=dict(size=GROESSE_STATION, color=FARBE_STATION, line=dict(color=FARBE_STATION_RAND, width=2)),
                             text=[str(v) for v in range(n)], textfont=dict(color="#111111", size=13), textposition="middle center",
                             hovertemplate="Station %{text}<extra></extra>"))
    je_station = jaeger_je_station(jaeger)
    if je_station:
        orte = sorted(je_station)
        fig.add_trace(go.Scatter(x=[positionen[v][0] for v in orte], y=[positionen[v][1] for v in orte], mode="markers+text", name="Jäger",
                                 marker=dict(symbol="square", size=GROESSE_FIGUR, color=FARBE_JAEGER, line=dict(color="#ffffff", width=2)),
                                 text=[str(v) for v in orte], textfont=dict(color="#ffffff", size=13), textposition="middle center",
                                 hovertext=[f"{' + '.join(je_station[v])} auf Station {v}" for v in orte], hoverinfo="text"))
    for v in sorted(je_station):
        x, y = positionen[v]
        fig.add_annotation(x=x, y=y, text=" + ".join(je_station[v]), showarrow=False, yshift=29, font=dict(size=13, color="#111111"),
                           bgcolor="rgba(255,255,255,0.9)", bordercolor=FARBE_JAEGER, borderwidth=1, borderpad=2)
    for von, nach in pfeile:
        fig.add_annotation(x=positionen[nach][0], y=positionen[nach][1], ax=positionen[von][0], ay=positionen[von][1], xref="x", yref="y", axref="x",
                           ayref="y", text="", showarrow=True, arrowhead=3, arrowsize=1.2, arrowwidth=2.5, arrowcolor=FARBE_PFEIL, standoff=19,
                           startstandoff=19)

    fig.update_xaxes(visible=False, fixedrange=True)
    fig.update_yaxes(visible=False, fixedrange=True, scaleanchor="x", scaleratio=1)
    fig.update_layout(height=hoehe, margin=dict(l=5, r=5, t=5, b=5), plot_bgcolor="rgba(0,0,0,0)", dragmode=False,
                      legend=dict(orientation="h", y=-0.02, x=0.5, xanchor="center", yanchor="top", itemclick=False, itemdoubleclick=False,
                                  itemsizing="constant"))
    return fig
