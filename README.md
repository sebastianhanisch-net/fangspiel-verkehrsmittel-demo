# Die Fahrkarte verrät – Streamlit-Demo

**[→ Demo live ausprobieren](https://sebastianhanisch-fangspiel-verkehrsmittel-demo.streamlit.app/)**

Demo der Reihe „Fangen und Entkommen“ (Bereich Spieltheorie) auf der Website „Sebastian Hanisch – Operations Research und Machine Learning“. In einer erfundenen Stadt suchen **Jäger** einen **Flüchtigen**
auf einem **Stadtplan**, ohne ihn je zu sehen. Bei jedem seiner Züge erfahren sie nur, welches **Verkehrsmittel** er nimmt, nicht wohin. Das Spiel ist eine Abwandlung von *Zero-Visibility Cops and Robbers*.
**Der Flüchtige muss hier jede Runde ziehen; wer nicht ziehen kann, ist gefangen.**

## Kernfrage

Was verrät es den Jägern, wenn sie bei jedem Zug das Verkehrsmittel des Flüchtigen erfahren, aber nicht, wohin er fährt?

Muss der Flüchtige jede Runde ziehen, verrät schon die Fahrkarte viel: Ein einzelner Jäger fängt mit ihr auf **75 von 200** Plänen sicher, ohne sie auf **2** (mit dem Standort nach jedem Zug auf **100**).
Mit zwei Jägern sinkt die mittlere garantierte Fangzeit von **5,20** auf **3,97** Runden (mit dem Standort nach jedem Zug **2,98**).

Voraussetzungen: sicherer Fang (der Flüchtige kennt den Plan der Jäger); er muss ziehen; nie geortet; 200 Zufallspläne mit 12 Stationen (Zufalls-Seeds 1 bis 200, 11 bis 17 Strecken); drei Verkehrsmittel,
der Bus auf etwa der Hälfte der Strecken. Die Idee kennt man aus einem bekannten Brettspiel; dessen Regeln weichen ab, keine Zahl stammt von dort.

## Modell

* Ein Netz aus Stationen und Strecken auf einem Raster von 3 mal 4 Stationen; jede Strecke hat ein Verkehrsmittel.
* Die Jäger wählen ihre Stationen. Je Runde ziehen erst die Jäger (jeder höchstens eine Strecke, Stehen erlaubt), dann der Flüchtige: er nimmt eine Strecke, nie auf einen Jäger.
* Die Jäger erfahren nur das Verkehrsmittel dieser Strecke. Ihr Wissen ist die Menge der möglichen Stationen; sie ist der helle orange Hof im Bild.
* **Garantierte Fangzeit** = kleinste Rundenzahl, in der die Jäger den Fang erzwingen, auch wenn der Flüchtige ihren Plan kennt. „Nie sicher“, wenn keine Strategie das leistet.
* Beispielplan: aus dem Zufalls-Seed 37, 13 Strecken; bei drei Verkehrsmitteln 7 Buslinien, 3 Straßenbahnlinien und 3 Fähren.
* Die Zahl der Verkehrsmittel (Regler 1 bis 4) folgt einer **geschachtelten Kette**: jede Stufe teilt genau ein vorhandenes Verkehrsmittel. Deshalb wird kein Plan beim Hochschalten schlechter.

Die Rekursion steht im 📐-Expander der App.

## Methodik

* **Exakte Rechnung** (`fvm_spiel.py`): Fixpunkt über alle Stellungen der Jäger und alle Mengen möglicher Stationen (2 hoch 12 = 4096) als Bitmasken. Ein oder zwei Jäger.
* **Gezeigte Jagd** (`fvm_partie.py`): die Jäger ziehen bestmöglich nach den Fahrkarten; der Flüchtige wählt die Karte mit den meisten Restrunden. Gleichstände: kleinste Stationsliste, kleinste Nummer der Art.
  Links läuft **dieselbe Route** ohne Fahrkarten. Auf dem Beispielplan reicht mit zwei bis vier Verkehrsmitteln ein Jäger; mit nur einem zeigt das Bild zwei Jäger.
* **Messreihen** (`tools/fvm_messung.py`): dieselben Pläne, nur die Regel oder die Beschriftung wechselt; die Werte je Plan stehen in `fvm_zahlen.json`.

## Befunde (gemessen, keine Behauptungen)

200 Pläne, ein Jäger = Zahl der Pläne, auf denen er sicher fängt; zwei Jäger = mittlere garantierte Fangzeit (auf allen 200 Plänen fangen sie sicher). Fangzeiten eines Jägers über verschiedene Planmengen
sind nicht vergleichbar, darum nur die Zählung.

### Was die Jäger erfahren

| Die Jäger erfahren | ein Jäger | zwei Jäger | Test (`tests/test_claims.py`) |
|---|---|---|---|
| nichts | 2 | 5,20 | `test_kernbotschaft` |
| je Zug das Verkehrsmittel (drei) | 75 | 3,97 | `test_kernbotschaft` |
| nach jedem Zug den Standort | 100 | 2,98 | `test_kernbotschaft` |
| dazu den Start (ständige Sicht) | 100 | 1,98 | `test_start_bekannt` |

Zwei Jäger, Plan für Plan: die Fahrkarte ist auf 33 Plänen so viel wert wie der Standort nach jedem Zug und auf 48 Plänen nichts (`test_vergleichswerte_mit_und_ohne_standort_pro_plan`).

### Zahl der Verkehrsmittel (geschachtelte Kette)

| Verkehrsmittel | 1 | 2 | 3 | 4 |
|---|---|---|---|---|
| ein Jäger | 2 | 66 | 75 | 98 |
| zwei Jäger | 5,20 | 4,33 | 3,97 | 3,57 |
| Beispielplan, ein Jäger | nie sicher | 14 | 9 | 7 |
| Beispielplan, zwei Jäger | 6 | 5 | 4 | 4 |

Ein Verkehrsmittel ist dasselbe Spiel wie keine Meldung (auf allen 200 Plänen gleiche Werte), und auf keinem Plan wird die Fangzeit mit einem weiteren Verkehrsmittel länger (`test_regler_tabelle_der_verkehrsmittel`,
`test_kette_ist_auf_keinem_plan_bei_mehr_arten_laenger`). Ohne Fahrkarte braucht der Beispielplan mit zwei Jägern 6 Runden, mit dem Standort nach jedem Zug 5 (ein Jäger) bzw. 3 (zwei).

### Wie verteilt? (drei Verkehrsmittel, hier eigens neu verteilt)

| Strecken je Verkehrsmittel | gleich | 3:1:1 | 8:1:1 | 18:1:1 |
|---|---|---|---|---|
| Anteil der häufigsten Art (Mittel) | 0,36 | 0,60 | 0,81 | 0,88 |
| verstreut: ein Jäger / zwei Jäger | 94 / 3,88 | 64 / 4,03 | 15 / 4,45 | 3 / 4,65 |
| gebündelt: ein Jäger / zwei Jäger | 67 / 3,39 | 17 / 3,42 | 4 / 3,96 | 2 / 4,38 |

In den vier gemessenen Verhältnissen verrät die Karte desto weniger, je ungleicher verteilt ist (bei 18:1:1 bleibt auf 74 von 200 Plänen eine der drei Arten ohne Strecke; `test_fast_alles_bus_laesst_oft_eine_art_leer`). Gebündelte Arten: ein Jäger reicht in allen vier Verteilungen seltener, zwei Jäger sind in allen vier schneller als bei verstreuten. **Gebündelt** heißt: die Arten werden
in der Reihenfolge einer Breitensuche ab einer Zufallsstation vergeben. Das ist nicht dasselbe wie zusammenhängend: bei gleicher Verteilung bildet nur auf 40 von 200 Plänen jedes Verkehrsmittel für sich ein zusammenhängendes Netz
(im Mittel zerfallen die drei in 4,2 Teile je Plan, verstreut in 8,0). Tests: `test_verteilung`, `test_gebuendelt_heisst_nicht_zusammenhaengend`.

### Darf er stehen bleiben? (drei Verkehrsmittel der Kette)

| Regel | ein Jäger | zwei Jäger |
|---|---|---|
| er muss ziehen, ohne Fahrkarte | 2 | 5,20 |
| er muss ziehen, mit Fahrkarte | 75 | 3,97 |
| Stehen erlaubt, ohne Fahrkarte | 0 | 6,86 |
| Stehen erlaubt, mit Fahrkarte, „steht“ wird gemeldet | 2 | 5,84 |
| Stehen erlaubt, mit Fahrkarte, wer steht, zeigt eine beliebige Karte | 0 | 6,86 |

Mit beliebiger Karte ist die Fangzeit auf allen 200 Plänen mit einem und mit zwei Jägern dieselbe wie ohne Fahrkarte (Messung, kein Satz; `test_beliebige_karte_wie_ohne_meldung_auf_jedem_plan`).

### Mini-Instanz zum Nachrechnen

Ring mit 4 Stationen, ein Jäger, Bus auf 0–1, 1–2, 2–3, Straßenbahn auf 0–3: mit Fahrkarte sicher in 4 Runden, ohne nie; mit dem Standort nach jedem Zug 3, mit bekanntem Start 2; zwei Jäger ohne Fahrkarte 1.
Die Handrechnung steht in `tests/test_partie.py` und im Expander „Warum muss er ziehen?“.

## Ehrliche Grenzen

* Die Aussagen gelten mit Zugzwang. Darf der Flüchtige stehen bleiben und dabei eine beliebige Karte zeigen, half die Meldung auf keinem von 200 Plänen.
* Netze aus einem Gitter. Mit Diagonalen (auch ungerade Rundwege) bleibt der Effekt (je 100 Pläne, ein Jäger ohne / mit Karte: +2 Diagonalen 1 / 36, +6 Diagonalen 0 / 36), liegt mit 6 Diagonalen aber weit unter
  der Ortung nach jedem Zug (92; `test_diagonalen`). Andere Netzfamilien sind nicht gemessen.
* Keine begrenzten Fahrkarten, keine Doppelzüge, keine verdeckten Karten.
* Wie die Arten im Netz liegen, verschiebt die Zahlen deutlich (verstreut gegen gebündelt).
* Ein Mittelwert über Pläne ist keine Zusage für einen einzelnen Plan.
* Die Zahlen über 200 Pläne sind vorgerechnet; live gerechnet wird nur der Beispielplan.

## Tests

316 Tests (`pytest tests`):

* **Kern:** Netze, Verkehrsmittel-Kette, Verteilung; Ring 4 und Beispielplan von Hand bzw. mit festen Werten; Randfälle (eine und zwei Stationen, getrenntes Netz, Zugzwang).
* **Orakel:** `tests/test_oracle_fahrkarte.py` rechnet als Vorwärtssuche in reinem Python (Python-Mengen statt Bitmasken und numpy) auf kleinen Zufallsplänen mit allen sechs Regeln und mit ein und zwei Jägern nach.
* **Messdatei:** `tests/test_studie.py` rechnet eine Stichprobe je Messreihe neu und prüft die Eigenschaften über alle Pläne (mehr Wissen schadet nie). Alle Pläne: `python tools/fvm_messung.py --pruefen`.
* **Zahlen:** `tests/test_claims.py`.
* **Oberfläche:** AppTest (jeder Knopf, jeder Schnellstart, alle Regler an den Grenzen, Permalink, Abspielen, PDF), Layout, Footer, Laufzeit-Importe, Bild und PDF.

## Dateistruktur

| Datei | Zweck |
|---|---|
| `app.py` | Streamlit-App |
| `fvm_netz.py` | Netze: Gitter, Stadtplan-Erzeuger, Verkehrsmittel (Kette, verstreut, gebündelt) |
| `fvm_rng.py` | SplitMix64 (einzige Zufallsquelle) |
| `fvm_spiel.py` | Exakte Rechnung: Fangzeiten mit und ohne Meldung |
| `fvm_partie.py` | Die gezeigte schlimmste Jagd |
| `fvm_studie.py` | Messreihen und Zählungen aus `fvm_zahlen.json` |
| `fvm_zahlen.json` | Eingefrorene Fangzeiten je Messreihe und Plan |
| `fvm_evaluation.py` | Verdikte, Texte, Tabellen |
| `fvm_plot.py` | Stadtplan-Bild (Plotly, Achsen fest) |
| `fvm_pdf_export.py` | PDF-Bericht (fpdf2) |
| `fvm_presets.py` | Permalink, Schnellstart |
| `fvm_constants.py` | Beispielplan, Reglerwerte |
| `fvm_layout.py` | Fester Kopf (Stylesheet) |
| `modul_frisch.py` | Geänderte Hilfsmodule nach einem Update neu laden |
| `tools/fvm_messung.py` | Erzeugt und prüft `fvm_zahlen.json` |
| `.github/workflows/tests.yml` | CI: Push, Pull Request, wöchentlicher Lauf |
| `requirements.txt` / `requirements-dev.txt` | Laufzeit / zusätzlich pytest |
| `tests/` | siehe oben |

## Bewusst nicht umgesetzt

* Keine Klicks ins Diagramm, kein Netz-Editor.
* Ortung ab und zu (Demo „Ortung alle k Züge“) und das Räumen eines Netzes ohne jede Meldung mit erlaubtem Stehen (Demo „Das Netz räumen“) sind Themen eigener Demos.

## Lokal ausführen

```bash
python3 -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
streamlit run app.py
```

## Tests ausführen

```bash
pip install -r requirements-dev.txt
pytest tests/ -v
```

Gebaut mit Streamlit, Plotly, NumPy und fpdf2.

---

Diese Demo ist Teil des Portfolios von [Sebastian Hanisch](https://sebastianhanisch.net) – Operations Research und Machine Learning ([Über mich](https://sebastianhanisch.net/ueber-mich.html)). Mehr zur Reihe: [Fangen und Entkommen: Jäger gegen Flüchtigen](https://sebastianhanisch.net/konzepte-fangen.html).
