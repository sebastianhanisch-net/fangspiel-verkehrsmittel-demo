"""Presets: Vollständigkeit und gültige Werte, Standard-Preset gleich Standardeinstellungen, Hilfetexte zu jedem."""

import fvm_constants as C
import fvm_presets as P


def test_jedes_preset_hat_hilfe_und_nur_bekannte_schluessel():
    assert set(C.PRESETS) == set(C.PRESET_HELP)
    for name, preset in C.PRESETS.items():
        assert set(preset) <= set(P.PRESET_KEYS), name
        assert C.PRESET_HELP[name]


def test_werte_sind_gueltig():
    for preset in C.PRESETS.values():
        assert C.ARTEN[0] <= preset.get("arten", C.DEFAULT_ARTEN) <= C.ARTEN[-1]
        assert preset.get("verteilung", C.DEFAULT_VERTEILUNG) in C.VERTEILUNGEN
        assert preset.get("anordnung", C.DEFAULT_ANORDNUNG) in C.ANORDNUNGEN


def test_das_erste_preset_ist_der_standard():
    erstes = next(iter(C.PRESETS.values()))
    assert erstes == {"arten": C.DEFAULT_ARTEN, "verteilung": C.DEFAULT_VERTEILUNG, "anordnung": C.DEFAULT_ANORDNUNG}


def test_setting_specs_decken_jeden_preset_schluessel():
    assert set(P.PRESET_KEYS.values()) == set(P.SETTING_SPECS)


def test_presets_unterscheiden_sich():
    voll = [tuple(C.PRESETS[n].get(k, P.SETTING_SPECS[s].default) for k, s in P.PRESET_KEYS.items()) for n in C.PRESETS]
    assert len(set(voll)) == len(voll)
