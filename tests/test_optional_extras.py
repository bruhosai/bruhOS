"""Missing optional extras must name the extra to install, not just the module."""

import sys

import pytest

from bruhos.body.imu import MPU6050
from bruhos.body.perception import ColorBlobDetector, LineDetector
from bruhos.body.tonypi import TonyPiBody
from bruhos.speech import WhisperASR


def _hide(monkeypatch, name):
    # A None entry makes `import name` raise ImportError even if it is installed.
    monkeypatch.setitem(sys.modules, name, None)


def test_whisper_asr_names_the_speech_extra(monkeypatch):
    _hide(monkeypatch, "faster_whisper")
    with pytest.raises(RuntimeError, match=r"bruhos\[speech\]"):
        WhisperASR()


def test_mpu6050_names_the_imu_extra(monkeypatch):
    _hide(monkeypatch, "smbus2")
    with pytest.raises(RuntimeError, match=r"bruhos\[imu\]"):
        MPU6050()


def test_color_blob_detector_names_the_vision_extra(monkeypatch):
    _hide(monkeypatch, "cv2")
    with pytest.raises(RuntimeError, match=r"bruhos\[vision\]"):
        ColorBlobDetector().detect(None)


def test_line_detector_names_the_vision_extra(monkeypatch):
    _hide(monkeypatch, "cv2")
    with pytest.raises(RuntimeError, match=r"bruhos\[vision\]"):
        LineDetector().read(None)


def test_tonypi_camera_names_the_vision_extra(monkeypatch):
    _hide(monkeypatch, "cv2")
    body = TonyPiBody.__new__(TonyPiBody)
    with pytest.raises(RuntimeError, match=r"bruhos\[vision\]"):
        body._setup_sensors({"camera": {"enabled": True}, "imu": {"enabled": False}})
