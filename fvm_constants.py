"""Konstanten: der Beispielplan, die Verkehrsmittel, Regler-Werte und Schnellstart-Einstellungen. Gemessene Zahlen stehen in fvm_zahlen.json."""

# Beispielplan: Gitter aus 3 mal 4 Stationen, erzeugt aus dem Zufalls-Seed 37
ZEILEN, SPALTEN, PLAN_SEED = 3, 4, 37
STATIONEN = ZEILEN * SPALTEN
PLAENE = 200                     # die Messreihen laufen auf den Plänen mit den Zufalls-Seeds 1 bis 200

ARTEN = (1, 2, 3, 4)             # Zahl der Verkehrsmittel (geschachtelte Kette)
ARTEN_NAMEN = ("Bus", "Straßenbahn", "Fähre", "U-Bahn")     # Name je Art-Nummer
DEFAULT_ARTEN = 3

VERTEILUNGEN = {"1:1:1": (1, 1, 1), "3:1:1": (3, 1, 1), "8:1:1": (8, 1, 1), "18:1:1": (18, 1, 1)}
VERTEILUNG_NAMEN = {"1:1:1": "gleich (1:1:1)", "3:1:1": "3:1:1", "8:1:1": "8:1:1", "18:1:1": "18:1:1"}
DEFAULT_VERTEILUNG = "1:1:1"
VERSTREUT, GEBUENDELT = "verstreut", "gebuendelt"
ANORDNUNGEN = {VERSTREUT: "verstreut", GEBUENDELT: "gebündelt"}
DEFAULT_ANORDNUNG = VERSTREUT

PLAY_PAUSE = 0.8                 # Sekunden je Runde beim Abspielen

PRESETS = {
    "Drei Verkehrsmittel": {"arten": DEFAULT_ARTEN, "verteilung": DEFAULT_VERTEILUNG, "anordnung": VERSTREUT},
    "Nur ein Verkehrsmittel": {"arten": 1},
    "Vier Verkehrsmittel": {"arten": 4},
    "Fast alles Bus (18:1:1)": {"verteilung": "18:1:1"},
    "Gleiche Arten beieinander": {"anordnung": GEBUENDELT},
}
PRESET_HELP = {
    "Drei Verkehrsmittel": "Die Voreinstellung: Bus, Straßenbahn und Fähre, der Bus auf etwa der Hälfte der Strecken.",
    "Nur ein Verkehrsmittel": "Alle Strecken sind Buslinien: die Fahrkarte sagt nichts Neues (Reiter „Mit und ohne Fahrkarte“).",
    "Vier Verkehrsmittel": "Bus, Straßenbahn, Fähre und U-Bahn zu je etwa einem Viertel der Strecken (Reiter „Mit und ohne Fahrkarte“).",
    "Fast alles Bus (18:1:1)": "Verhältnis 18 : 1 : 1: auf dem Beispielplan 12 Buslinien, eine Straßenbahn, keine Fähre (Reiter „Wie verteilt?“).",
    "Gleiche Arten beieinander": "Strecken desselben Verkehrsmittels liegen öfter nebeneinander (Reiter „Wie verteilt?“).",
}
