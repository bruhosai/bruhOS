"""English-first speech. ASR language, TTS voice and planner prompts default to English."""

from __future__ import annotations

import shutil
import subprocess
from abc import ABC, abstractmethod
from dataclasses import dataclass

DEFAULT_LANGUAGE = "en"

# Language codes faster-whisper accepts in WhisperModel.transcribe(language=...).
# Anything else raises ValueError there, deep inside the first transcription,
# so reject it here where the config is loaded instead.
ASR_LANGUAGE_CODES = frozenset(
    "af am ar as az ba be bg bn bo br bs ca cs cy da de el en es et eu fa fi fo fr gl gu "
    "ha haw he hi hr ht hu hy id is it ja jw ka kk km kn ko la lb ln lo lt lv mg mi mk ml "
    "mn mr ms mt my ne nl nn no oc pa pl ps pt ro ru sa sd si sk sl sn so sq sr su sv sw "
    "ta te tg th tk tl tr tt uk ur uz vi yi yo zh yue".split()
)


@dataclass
class SpeechConfig:
    language: str = DEFAULT_LANGUAGE
    asr_model: str = "base.en"          # faster-whisper English-only checkpoint
    tts_voice: str = "en-us"
    allow_non_english: bool = False

    def __post_init__(self) -> None:
        if self.language != "en" and not self.allow_non_english:
            raise ValueError(f"bruhOS is English-first; language={self.language!r} needs allow_non_english=True")
        if not isinstance(self.language, str) or self.language not in ASR_LANGUAGE_CODES:
            raise ValueError(
                f"unsupported ASR language code {self.language!r}; "
                "faster-whisper expects a code like 'en' or 'zh'"
            )


class ASR(ABC):
    @abstractmethod
    def transcribe(self, wav_path: str) -> str: ...


class TTS(ABC):
    @abstractmethod
    def say(self, text: str) -> None: ...


class WhisperASR(ASR):
    """faster-whisper on CPU (int8). ``base.en`` runs on a Raspberry Pi 5 for short commands."""

    def __init__(self, cfg: SpeechConfig | None = None):
        from faster_whisper import WhisperModel  # optional extra: pip install bruhos[speech]
        self.cfg = cfg or SpeechConfig()
        self.model = WhisperModel(self.cfg.asr_model, device="cpu", compute_type="int8")

    def transcribe(self, wav_path: str) -> str:
        segments, _ = self.model.transcribe(wav_path, language=self.cfg.language, beam_size=1, vad_filter=True)
        return " ".join(s.text.strip() for s in segments).strip()


class EspeakTTS(TTS):
    def __init__(self, cfg: SpeechConfig | None = None):
        self.cfg = cfg or SpeechConfig()
        self.bin = shutil.which("espeak-ng") or shutil.which("espeak")
        if not self.bin:
            raise RuntimeError("espeak-ng not found (apt install espeak-ng)")

    def say(self, text: str) -> None:
        # Text goes in on stdin: as an argument, text starting with "-" is parsed as an option (e.g. -w <file>).
        subprocess.run([self.bin, "-v", self.cfg.tts_voice, "--stdin"], input=text.encode(), check=False)


class PrintTTS(TTS):
    def say(self, text: str) -> None:
        print(f"[bruh] {text}")
