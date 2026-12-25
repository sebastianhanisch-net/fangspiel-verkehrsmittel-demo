"""AppTest: Standard, jedes Preset, jeder Regler an beiden Grenzen, Runde und Abspielen, Permalink, PDF-Knopf."""

import os

import pytest
from streamlit.testing.v1 import AppTest

import fvm_constants as C

APP_PATH = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "app.py")
TIMEOUT = int(os.environ.get("APPTEST_TIMEOUT", "300"))


def _fresh_app(**query) -> AppTest:
    at = AppTest.from_file(APP_PATH, default_timeout=TIMEOUT)
    for k, v in query.items():
        at.query_params[k] = v
    at.run()
    _ok(at)
    return at


def _ok(at):
    assert not at.exception, [str(e) for e in at.exception]


def _metrics(at):
    return {m.label: m.value for m in at.metric}


def _klick(at, key):
    at.button(key=key).click().run()
    _ok(at)


def _runde(at):
    return at.slider(key="runde")


def test_standard():
    at = _fresh_app()
    m = _metrics(at)
    assert m["Ein Jäger, ohne Fahrkarte"] == "nie sicher" and m["Ein Jäger, mit Fahrkarte"] == "9 Runden"
    assert m["Zwei Jäger, ohne Fahrkarte"] == "6 Runden" and m["Zwei Jäger, mit Fahrkarte"] == "4 Runden"
    assert any("Mit Fahrkarte reicht ein Jäger" in s.value for s in at.success)
    assert any("75 von 200" in s.value for s in at.success)
    assert _runde(at).value == 0 and _runde(at).max == 9
    assert any("jede Runde ziehen" in i.value for i in at.info)


@pytest.mark.parametrize("name", list(C.PRESETS))
def test_jedes_preset(name):
    at = _fresh_app()
    _klick(at, f"preset_{name}")
    preset = C.PRESETS[name]
    assert at.session_state["arten_slider"] == preset.get("arten", C.DEFAULT_ARTEN)
    assert at.session_state["verteilung_wahl"] == preset.get("verteilung", C.DEFAULT_VERTEILUNG)
    assert at.session_state["anordnung_wahl"] == preset.get("anordnung", C.DEFAULT_ANORDNUNG)


@pytest.mark.parametrize("m", [1, 4])
def test_regler_verkehrsmittel_an_den_grenzen(m):
    at = _fresh_app()
    at.sidebar.slider(key="arten_slider").set_value(m).run()
    _ok(at)
    erwartet = {1: ("nie sicher", "6 Runden", 6), 4: ("7 Runden", "4 Runden", 7)}[m]
    assert _metrics(at)["Ein Jäger, mit Fahrkarte"] == erwartet[0]
    assert _metrics(at)["Zwei Jäger, mit Fahrkarte"] == erwartet[1]
    assert _runde(at).max == erwartet[2]


@pytest.mark.parametrize("verteilung", list(C.VERTEILUNGEN))
@pytest.mark.parametrize("anordnung", list(C.ANORDNUNGEN))
def test_alle_verteilungen(verteilung, anordnung):
    at = _fresh_app()
    at.sidebar.radio(key="verteilung_wahl").set_value(verteilung).run()
    at.sidebar.radio(key="anordnung_wahl").set_value(anordnung).run()
    _ok(at)
    assert "Beispielplan: ein Jäger" in _metrics(at)


@pytest.mark.parametrize("m", C.ARTEN)
def test_runde_an_beiden_grenzen(m):
    at = _fresh_app(arten=str(m))
    ende = _runde(at).max
    _runde(at).set_value(ende).run()
    _ok(at)
    assert any("gefangen" in md.value for md in at.markdown)
    assert not any(":** 0 Stationen" in md.value for md in at.markdown)          # leere Menge heißt auf beiden Karten „gefangen“
    _runde(at).set_value(0).run()
    _ok(at)


def test_runde_beginnt_bei_anderen_verkehrsmitteln_neu():
    at = _fresh_app()
    _runde(at).set_value(9).run()
    at.sidebar.slider(key="arten_slider").set_value(4).run()
    _ok(at)
    assert _runde(at).value == 0


def test_abspielen(monkeypatch):
    monkeypatch.setattr(C, "PLAY_PAUSE", 0)
    at = _fresh_app()
    _klick(at, "abspielen")
    assert any("Der Flüchtige ist gefangen" in md.value for md in at.markdown)


def test_jeder_knopf_ohne_fehler(monkeypatch):
    monkeypatch.setattr(C, "PLAY_PAUSE", 0)
    anzahl = len(_fresh_app().button)
    for index in range(anzahl):
        at = _fresh_app()
        at.button[index].click().run()
        _ok(at)


def test_permalink_wird_gelesen_und_begrenzt():
    at = _fresh_app(arten="4", verteilung="8:1:1", anordnung="gebuendelt")
    assert at.session_state["arten_slider"] == 4 and at.session_state["verteilung_wahl"] == "8:1:1" and at.session_state["anordnung_wahl"] == "gebuendelt"
    at = _fresh_app(arten="99", verteilung="unsinn", anordnung="x")
    assert at.session_state["arten_slider"] == 4 and at.session_state["verteilung_wahl"] == "1:1:1" and at.session_state["anordnung_wahl"] == "verstreut"
    at = _fresh_app(arten="abc")
    assert at.session_state["arten_slider"] == C.DEFAULT_ARTEN


def test_pdf_erst_auf_klick_und_verworfen_bei_neuem_stand():
    at = _fresh_app()
    assert not at.get("download_button")
    _klick(at, "pdf_knopf")
    assert at.get("download_button") and at.session_state["pdf"][0][:5] == b"%PDF-"
    _runde(at).set_value(1).run()
    assert not at.get("download_button")


def test_texte_im_expander_und_in_den_tabellen():
    at = _fresh_app()
    titel = [e.label for e in at.expander]
    assert "Warum muss er ziehen?" in titel and titel[-1] == "📐 Mathematische Formulierung"
    markdown = " ".join(md.value for md in at.markdown)
    assert "Sicher in 4 Runden" in markdown and "Eines ist" not in markdown
    assert len(at.table) == 3
