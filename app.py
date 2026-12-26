"""Die Fahrkarte verrät - interaktive Konzept-Demo
Sebastian Hanisch - Operations Research und Machine Learning

Jäger suchen einen Flüchtigen, den sie nie sehen; bei jedem seiner Züge erfahren sie nur, welches Verkehrsmittel er nimmt. Der Flüchtige muss jede Runde ziehen.
Der Beispielplan wird live exakt gerechnet, die Zahlen über 200 Zufallspläne sind vorgerechnet (tools/fvm_messung.py, fvm_zahlen.json).

Lauffähig mit: streamlit run app.py
"""

# ruff: noqa: E402  (die Hilfsimporte stehen absichtlich hinter dem ersten Aufruf von modul_frisch)
import modul_frisch

modul_frisch.aktualisieren(__file__)      # vor den Hilfsimporten: nach einem Update neu laden, bevor einzelne Namen importiert werden

import time

import pandas  # noqa: F401  früh geladen, damit kein Lauf beim Kaltstart ein halb geladenes Modul sieht
import streamlit as st

import fvm_constants as C
import fvm_evaluation as ev
import fvm_netz as N
import fvm_studie as S
from fvm_layout import dunkles_design, kopf_css
from fvm_partie import partie, stand
from fvm_pdf_export import bericht
from fvm_plot import ARTEN_STIL, STRICH_NAMEN, stadtplan
from fvm_presets import init_session_state_defaults, load_permalink_settings, sidebar_presets, sync_query_params
from fvm_spiel import Spiel, fangzeiten

modul_frisch.aktualisieren(__file__)      # zweiter Aufruf: Stand der eben erst geladenen Hilfsmodule merken

st.set_page_config(page_title="Die Fahrkarte verrät – Sebastian Hanisch", layout="wide")

MINI_NETZ = (4, [(0, 1, 0), (0, 3, 1), (1, 2, 0), (2, 3, 0)])        # Ring mit 4 Stationen: drei Buslinien, eine Straßenbahn
MINI_POS = [(0, 0), (1, 0), (1, -1), (0, -1)]


@st.cache_data(show_spinner=False)
def _partie(m):
    return partie(ev.beispiel_netz(m))


@st.cache_data(show_spinner=False)
def _beispiel(m):
    return ev.beispiel(m)


@st.cache_data(show_spinner=False)
def _verteilt(verteilung, anordnung):
    netz = S.netz_verteilt(N.stadt(C.ZEILEN, C.SPALTEN, C.PLAN_SEED), C.PLAN_SEED, verteilung, anordnung)
    return netz, fangzeiten(netz, karte=True)


@st.cache_data(show_spinner=False)
def _anteil(verteilung):
    return S.anteil_haeufigste(verteilung)


@st.cache_data(show_spinner=False)
def _mini():
    return (Spiel(MINI_NETZ, 1, karte=True).runden, Spiel(MINI_NETZ, 1).runden, Spiel(MINI_NETZ, 1, jeder_zug=True).runden,
            Spiel(MINI_NETZ, 1, jeder_zug=True).runden_mit_start(), Spiel(MINI_NETZ, 2).runden)


def _legende(netz):
    return ", ".join(f"{name} {STRICH_NAMEN[ARTEN_STIL[art][1]]}" for art, name, _ in ev.anzahl_je_art(netz))


# Fester Kopf: nur der Titel bleibt beim Scrollen oben (Stylesheet in fvm_layout.py).
st.html(kopf_css(dunkles_design()))
with st.container(key="kopf"):
    st.title("🎫 Die Fahrkarte verrät")

st.markdown(
    """
Fahndung in einer erfundenen Stadt: **Jäger** suchen einen **Flüchtigen** auf einem **Stadtplan** aus Stationen und Strecken, ohne ihn je zu sehen. Bei jedem seiner Züge erfahren sie nur,
welches **Verkehrsmittel** er nimmt, nicht wohin (eine Abwandlung des Spiels *Zero-Visibility Cops and Robbers*). Was ist diese Fahrkarte wert, wenn die Jäger ihn **sicher** fangen wollen,
also auch dann, wenn er ihren Plan kennt? Weiter unten folgen **Warum muss er ziehen?**, **Wo die Annahmen enden** und die **Mathematische Formulierung**.
"""
)

with st.expander("So funktioniert das Fangspiel mit Fahrkarte", expanded=True):
    st.markdown(
        """
1. **Start:** Die Jäger wählen ihre Stationen. Wo der Flüchtige steht, wissen sie nicht: jede andere Station ist möglich (im Bild mit einem hellen orangen Hof).
2. **Runde:** Erst ziehen die Jäger, jeder höchstens eine Strecke (Stehenbleiben ist erlaubt). Dann **muss** der Flüchtige eine Strecke nehmen, nie auf einen Jäger.
3. **Fahrkarte:** Die Jäger erfahren, welches Verkehrsmittel er genommen hat. Es bleiben nur die Stationen möglich, die von den bisherigen über eine Strecke dieses Verkehrsmittels erreichbar sind.
4. **Fang:** Zieht ein Jäger auf die Station des Flüchtigen, ist er gefangen. Wer nicht ziehen kann, ist gefangen. Bleibt keine Station mehr möglich, ist der Fang sicher.
5. **Der Gegner:** Der Flüchtige kennt den Plan der Jäger. Gezeigt wird darum die für die Jäger ungünstigste Folge von Fahrkarten.
"""
    )

st.caption("🔗 Die Adresszeile oben spiegelt Ihre aktuelle Konfiguration wider – einfach kopieren, um ein Szenario zu teilen.")

load_permalink_settings()
init_session_state_defaults()

with st.sidebar:
    sidebar_presets()  # Schnellstart oben, die aktive Auswahl ist hervorgehoben
    st.header("⚙️ Einstellungen")
    st.markdown("**Reiter „Mit und ohne Fahrkarte“**")
    m = st.slider("Zahl der Verkehrsmittel", C.ARTEN[0], C.ARTEN[-1], key="arten_slider",
                  help="Jede Stufe teilt ein vorhandenes Verkehrsmittel in zwei: 1 nur Bus, 2 Bus und Straßenbahn, 3 dazu die Fähre, 4 dazu die U-Bahn. "
                       "Stadtplan und Strecken bleiben gleich.")
    st.markdown("**Reiter „Wie verteilt?“**")
    verteilung = st.radio("Verteilung der drei Verkehrsmittel", options=list(C.VERTEILUNGEN), format_func=C.VERTEILUNG_NAMEN.get, key="verteilung_wahl",
                          help="Verhältnis der Strecken je Verkehrsmittel (Bus : Straßenbahn : Fähre), auf ganze Strecken gerundet.")
    anordnung = st.radio("Anordnung", options=list(C.ANORDNUNGEN), format_func=C.ANORDNUNGEN.get, key="anordnung_wahl",
                         help="Verstreut: ausgelost. Gebündelt: die Verkehrsmittel werden entlang einer Breitensuche ab einer Zufallsstation vergeben, "
                              "Strecken desselben Verkehrsmittels liegen dann öfter beieinander.")

sync_query_params({"arten_slider": int(m), "verteilung_wahl": verteilung, "anordnung_wahl": anordnung})

m = int(m)
netz = ev.beispiel_netz(m)
beispiel = _beispiel(m)
ohne, mit, jeder = S.stat("ohne"), S.stat(f"kette{m}"), S.stat("jeder_zug")
kern_art, kern_text = ev.verdict_kern(m, ohne, mit, jeder)
positionen = ev.positionen()

st.info("**Der Flüchtige muss hier jede Runde ziehen; wer nicht ziehen kann, ist gefangen.** Was passiert, wenn er stehen bleiben darf, steht unten unter „Warum muss er ziehen?“.")

reiter_karte, reiter_verteilung = st.tabs(["Mit und ohne Fahrkarte", "Wie verteilt?"])

# --- Reiter 1 -----------------------------------------------------------------------------------------------------------------------------

with reiter_karte:
    st.markdown("## 🎯 Dieselbe Jagd, mit und ohne Fahrkarte")
    art, text = ev.verdict_bild(m, beispiel)
    getattr(st, art)(text)
    k1, k2, k3, k4 = st.columns(4)
    k1.metric("Ein Jäger, ohne Fahrkarte", ev.fang_text(beispiel.ohne[0]))
    k2.metric("Ein Jäger, mit Fahrkarte", ev.fang_text(beispiel.mit[0]))
    k3.metric("Zwei Jäger, ohne Fahrkarte", ev.fang_text(beispiel.ohne[1]))
    k4.metric("Zwei Jäger, mit Fahrkarte", ev.fang_text(beispiel.mit[1]))
    st.caption(f"Garantierte Fangzeit auf dem Beispielplan (Zufalls-Seed {C.PLAN_SEED}), bei freier Wahl der Startstationen; live gerechnet. {ev.arten_satz(netz)}.")

    jagd = _partie(m)
    T = len(jagd.runden)
    if st.session_state.get("runde_stand") != m:
        st.session_state["runde"] = 0
        st.session_state["runde_stand"] = m
    st.session_state["runde"] = min(st.session_state.get("runde", 0), T)
    s1, s2 = st.columns([4, 1])
    runde = s1.slider("Runde", 0, T, key="runde", help="Die Jagd Runde für Runde. 0 ist der Start.")
    abspielen = s2.button("▶ Abspielen", key="abspielen", width="stretch", help="Spielt die Runden vom Start bis zum Fang ab.")

    if jagd.jaeger == 1:
        zusatz = ("Die Jäger ziehen nach den Fahrkarten so gut wie möglich; links läuft **dieselbe Route** ohne Fahrkarten. Ohne Fahrkarte gibt es für einen Jäger hier "
                  "keine Route, die sicher fängt." if jagd.fang_ohne is None else
                  "Links läuft dieselbe Route des Jägers ohne Fahrkarten.")
    else:
        zusatz = ("Ein Jäger reicht hier auch mit Fahrkarte nicht; das Bild zeigt darum **zwei Jäger** (J1 und J2), links mit derselben Route ohne Fahrkarten.")
    st.markdown(zusatz)

    platz = st.empty()

    def zeichne(nummer, kennung):
        jaeger, moeglich, moeglich_ohne, karte = stand(jagd, nummer, netz[0])
        vorher = jagd.runden[nummer - 1].vorher if nummer else jaeger
        pfeile = [(a, b) for a, b in zip(vorher, jaeger) if a != b]
        with platz.container():
            st.markdown(ev.runde_text(jagd.jaeger, nummer, vorher, jaeger, karte, nummer > 0 and not moeglich))
            links, rechts = st.columns(2)
            for spalte, titel, menge, name in ((links, "Ohne Fahrkarte", moeglich_ohne, "ohne"), (rechts, "Mit Fahrkarte", moeglich, "mit")):
                with spalte:
                    if not menge:
                        stand_text = "gefangen"
                    else:
                        stand_text = f"{len(menge)} {'Station' if len(menge) == 1 else 'Stationen'} möglich"
                    st.markdown(f"**{titel}:** {stand_text}")
                    st.plotly_chart(
                        stadtplan(netz, positionen, jaeger=jaeger, moeglich=menge, art_namen=ev.arten_namen(netz), pfeile=pfeile),
                        width="stretch", key=f"karte_{name}_{kennung}", config={"displayModeBar": False},
                    )

    if abspielen:
        for nummer in range(T + 1):
            zeichne(nummer, f"spiel{nummer}")
            time.sleep(C.PLAY_PAUSE)
    else:
        zeichne(int(runde), "stand")

    legende = (f"Blaues Quadrat: Jäger (Pfeil: letzter Zug). Heller oranger Hof: dort kann der Flüchtige nach dem Wissen der Jäger sein. Strecken: {_legende(netz)}. "
               "Die Zahlen sind die Nummern der Stationen.")
    st.caption(legende)
    if m == 3:
        st.caption("Der Bus fährt auf etwa der Hälfte der Strecken, Straßenbahn und Fähre auf je etwa einem Viertel.")

    # PDF unter dem Hauptbild, erzeugt erst auf Klick
    stand_pdf = (m, int(runde))
    if st.button("📄 PDF erstellen", key="pdf_knopf"):
        jaeger, moeglich, moeglich_ohne, _ = stand(jagd, int(runde), netz[0])
        kopf, zeilen = ev.vergleich_zeilen(m, ohne, mit, jeder, beispiel)
        daten = bericht(
            "Die Fahrkarte verrät",
            zeilen=[("Verkehrsmittel", m), ("Runde", int(runde)), ("Der Flüchtige muss jede Runde ziehen", "ja"),
                    ("Mögliche Stationen ohne / mit Fahrkarte", f"{len(moeglich_ohne)} / {len(moeglich)}")],
            plaene=[("Ohne Fahrkarte", dict(netz=netz, positionen=positionen, jaeger=jaeger, moeglich=moeglich_ohne)),
                    ("Mit Fahrkarte", dict(netz=netz, positionen=positionen, jaeger=jaeger, moeglich=moeglich))],
            legende=legende,
            verdikte=[ev.verdict_bild(m, beispiel)[1], kern_text],
            tabellen=[(f"Was die Jäger erfahren ({S.stat('ohne').plaene} Zufallspläne, vorgerechnet)", kopf, zeilen)],
            fussnote="Demo von Sebastian Hanisch, sebastianhanisch.net. Ein erfundener Stadtplan; der Flüchtige spielt bestmöglich.",
        )
        st.session_state["pdf"] = (daten, stand_pdf)
    if st.session_state.get("pdf", (None, None))[1] == stand_pdf:
        st.download_button("📥 PDF herunterladen", st.session_state["pdf"][0], file_name="die-fahrkarte-verraet.pdf", mime="application/pdf", key="pdf_laden")

# --- Reiter 2 -----------------------------------------------------------------------------------------------------------------------------

with reiter_verteilung:
    st.markdown("## Wie verteilt?")
    st.markdown(
        "Gleiche Strecken, drei Verkehrsmittel: hier werden sie **eigens neu verteilt**, nicht wie im ersten Reiter (dort liegt bei drei Verkehrsmitteln der Bus auf etwa der Hälfte). "
        "Die Verteilung ändert, wie viel eine Fahrkarte sagt, die Stadt selbst nicht."
    )
    netz_v, werte_v = _verteilt(verteilung, anordnung)
    links, rechts = st.columns([3, 2])
    with links:
        st.plotly_chart(stadtplan(netz_v, positionen, art_namen=ev.arten_namen(netz_v), hoehe=360), width="stretch", key="karte_verteilung",
                        config={"displayModeBar": False})
        st.caption(f"Beispielplan, {C.ANORDNUNGEN[anordnung]}: {ev.arten_satz(netz_v)}. Strecken: {_legende(netz_v)}. "
                   "Bei 18:1:1 geht eine Art manchmal leer aus.")
    with rechts:
        st.metric("Beispielplan: ein Jäger", ev.fang_text(werte_v[0]))
        st.metric("Beispielplan: zwei Jäger", ev.fang_text(werte_v[1]))
        st.caption("Live gerechnet, mit Fahrkarte.")

    gewaehlt = S.stat(S.verteilung_schluessel(verteilung, anordnung))
    gleich = S.stat(S.verteilung_schluessel(C.DEFAULT_VERTEILUNG, anordnung))
    anders = S.stat(S.verteilung_schluessel(verteilung, C.GEBUENDELT if anordnung == C.VERSTREUT else C.VERSTREUT))
    st.markdown(f"**Über {gewaehlt.plaene} Zufallspläne** (vorgerechnet): häufigstes Verkehrsmittel im Mittel auf {S.zahl(_anteil(verteilung))} der Strecken.")
    art, text = ev.verdict_verteilung(verteilung, anordnung, gewaehlt, gleich, anders)
    getattr(st, art)(text)
    kopf, zeilen = ev.verteilung_tabelle({(v, a): S.stat(S.verteilung_schluessel(v, a)) for v in C.VERTEILUNGEN for a in C.ANORDNUNGEN})
    st.table([dict(zip(kopf, zeile)) for zeile in zeilen])
    st.caption(f"Ohne Fahrkarte: ein Jäger auf {ohne.einer} von {ohne.plaene} Plänen, zwei Jäger im Mittel {S.zahl(ohne.mittel_zwei)} Runden. "
               "Gebündelt heißt nicht, dass jedes Verkehrsmittel ein einziges zusammenhängendes Netz bildet; die Strecken liegen nur öfter beieinander.")

# --- Kernfrage -----------------------------------------------------------------------------------------------------------------------------

st.markdown("## ❓ Kernfrage: Was verrät die Fahrkarte den Jägern?")
getattr(st, kern_art)(kern_text)
kopf, zeilen = ev.vergleich_zeilen(m, ohne, mit, jeder, beispiel)
st.table([dict(zip(kopf, zeile)) for zeile in zeilen])
st.caption(f"Zufallspläne mit {C.STATIONEN} Stationen (Zufalls-Seeds 1 bis {ohne.plaene}), Zahl der Verkehrsmittel wie im Regler, vorgerechnet; "
           "Beispielplan live. Fangzeiten mit einem Jäger über verschiedene Planmengen sind nicht vergleichbar, darum nur die Zählung.")

with st.expander("Warum muss er ziehen?"):
    st.markdown(f"Darf er stehen bleiben, fängt ein einzelner Jäger mit Fahrkarte statt auf {S.stat('kette3').einer} nur noch auf {S.stat('stehen_signal').einer} von "
                f"{ohne.plaene} Plänen sicher, wenn „steht“ gemeldet wird, und auf {S.stat('stehen_beliebig').einer}, wenn er eine beliebige Karte zeigt. "
                "Drei Verkehrsmittel wie im ersten Reiter (Regler auf 3):")
    kopf, zeilen = ev.stehen_tabelle(ev.stehen_daten())
    st.table([dict(zip(kopf, zeile)) for zeile in zeilen])
    art, text = ev.verdict_stehen(S.stat("ohne"), S.stat("kette3"), S.stat("stehen_ohne"), S.stat("stehen_signal"),
                                  ev.gleiche_werte("stehen_ohne", "stehen_beliebig"))
    getattr(st, art)(text)
    st.markdown("**Zum Nachrechnen: ein Ring mit 4 Stationen, ein Jäger, der Flüchtige muss ziehen.** Drei Strecken fahren mit dem Bus, die Strecke 0–3 mit der Straßenbahn.")
    links, rechts = st.columns([2, 3])
    with links:
        st.plotly_chart(stadtplan(MINI_NETZ, MINI_POS, jaeger=(0,), moeglich=(1, 2, 3), art_namen=("Bus", "Straßenbahn"), hoehe=270),
                        width="stretch", key="karte_mini", config={"displayModeBar": False})
    with rechts:
        karte, keine, jeden, start, zwei = _mini()
        st.markdown(
            f"""
* Start: Jäger auf 0, möglich sind {{1, 2, 3}}.
* Runde 1, Jäger nach 1: fährt der Flüchtige Straßenbahn, bleibt nur {{0}} (Runde 2: Jäger nach 0, gefangen). Fährt er Bus, bleibt {{2, 3}}.
* Runde 2, Jäger nach 2: Bus ist unmöglich, bei Straßenbahn bleibt {{0}}.
* Runde 3, Jäger bleibt: je nach Fahrkarte {{1}} oder {{3}}.
* Runde 4: der Jäger zieht dorthin. **Sicher in {karte} Runden.**

Ohne Fahrkarte: {ev.fang_text(keine)} (die Menge bleibt immer bei 3 Stationen). Mit Standort nach jedem Zug: {ev.fang_text(jeden)}; Start bekannt: {ev.fang_text(start)};
zwei Jäger ohne Fahrkarte: {ev.fang_text(zwei)}.
"""
        )

st.markdown("---")

# --- Grenzen -------------------------------------------------------------------------------------------------------------------------------

st.subheader("🚧 Wo die Annahmen enden")
d2 = {k: S.stat(f"diag2_{k}") for k in ("ohne", "karte", "jeder")}
d6 = {k: S.stat(f"diag6_{k}") for k in ("ohne", "karte", "jeder")}
st.markdown(
    f"""
| Annahme | Wenn sie nicht gilt | Wo es weitergeht |
|---|---|---|
| **Der Flüchtige muss ziehen.** | Darf er stehen bleiben und zeigt dann eine beliebige Karte, half die Fahrkarte auf keinem der {ohne.plaene} Pläne (Messung, kein Satz). | „Warum muss er ziehen?“ |
| **Stadtpläne aus einem Gitter.** | Mit Diagonalen (auch ungerade Rundwege) bleibt der Effekt: je {d2["ohne"].plaene} Pläne, ein Jäger ohne / mit Fahrkarte mit 2 Diagonalen {d2["ohne"].einer} / {d2["karte"].einer}, mit 6 Diagonalen {d6["ohne"].einer} / {d6["karte"].einer}; bei 6 Diagonalen aber weit unter dem Standort nach jedem Zug ({d6["jeder"].einer}). Andere Netzfamilien sind nicht gemessen. | – |
| **Unbegrenzte Fahrkarten, kein Doppelzug, keine verdeckte Karte.** | Nicht gerechnet. | – |
| **Die Meldung ist fehlerfrei und nennt nur das Verkehrsmittel.** | Mit Rauschen und Wahrscheinlichkeiten statt Mengen rechnet die Demo „HMM-Dekodieren“. | – |
| **Die Jäger erfahren den Standort nie.** | Wird er ab und zu gemeldet, ändern sich die Zahlen. | „Ortung alle k Züge“ |
| **Auch ohne Fahrkarte muss er ziehen.** | Darf er dann stehen bleiben, ist es das Räumen eines Netzes, mit anderen Zahlen. | „Das Netz räumen“ |
"""
)

st.markdown("---")

with st.expander("📐 Mathematische Formulierung"):
    st.markdown(
        r"""
**Lesehilfe.** Gegeben ist der Stadtplan als Graph, jede Strecke mit einem Verkehrsmittel, und die Zahl der Jäger. Gesucht ist die kleinste Zahl von Runden, nach der der Fang **sicher** ist.

| Symbol | Bedeutung |
|---|---|
| $C$ | Stationen der Jäger (ein Tupel) |
| $C'$ | Stationen der Jäger nach ihrem Zug, jeder höchstens eine Strecke weiter |
| $S$ | mögliche Stationen des Flüchtigen |
| $N_a(S)$ | alle Stationen, die von $S$ aus über eine Strecke des Verkehrsmittels $a$ erreicht werden |
| $T(C, S)$ | Runden bis zum sicheren Fang, $\infty$ heißt: nicht sicher zu erzwingen |

**Ein Zug.** Ziehen die Jäger nach $C'$ und meldet die Fahrkarte $a$, sind danach die Stationen
$S'_a = N_a(S \setminus C') \setminus C'$
möglich (der Flüchtige muss ziehen, nie auf einen Jäger). Ist $S'_a$ für jedes $a$ leer, ist er gefangen.

**Rekursion.**
$$T(C, \emptyset) = 0, \qquad T(C, S) = 1 + \min_{C'} \max_{a} \, T(C', S'_a) \quad (S \neq \emptyset).$$
Gerechnet wird Runde für Runde über alle Mengen $S$ (bei 12 Stationen sind es 4096), bis sich nichts mehr ändert. Die **garantierte Fangzeit** ist $T^\ast = \min_C T(C, V \setminus C)$ mit $V$ allen Stationen.

**Vergleiche.** Ohne Fahrkarte ist $N_a$ durch die Nachbarschaft über alle Strecken ersetzt. Mit Standort nach jedem Zug wird aus $S'_a$ die eine gemeldete Station. Wird die Meldung feiner
(ein Verkehrsmittel in zwei geteilt), liegt jede neue Menge in einer alten: mehr Wissen kann den Jägern nie schaden, und mit dem Standort sind sie nie schlechter als mit der Fahrkarte.
"""
    )

st.markdown("---")
st.caption(
    "Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – "
    "Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). "
    "Mehr zur Reihe: [Fangen und Entkommen: Jäger gegen Flüchtigen](https://sebastianhanisch.net/konzepte-fangen.html)."
)
