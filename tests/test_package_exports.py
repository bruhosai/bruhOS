"""Star imports must expose only the public API, like every other bruhos subpackage."""


def _star(module):
    namespace = {}
    exec(f"from {module} import *", namespace)
    return {name for name in namespace if not name.startswith("__") or name == "__version__"}


def test_top_level_star_import_exports_version_only():
    assert _star("bruhos") == {"__version__"}


def test_speech_star_import_does_not_leak_stdlib():
    assert _star("bruhos.speech") == {
        "DEFAULT_LANGUAGE", "SpeechConfig", "ASR", "TTS",
        "WhisperASR", "EspeakTTS", "PrintTTS",
    }


def test_dashboard_star_import_does_not_leak_internals():
    assert _star("bruhos.dashboard") == {"Handler", "serve", "status_data"}
