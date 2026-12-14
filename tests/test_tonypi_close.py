"""TonyPiBody.close() must attempt every hardware resource, even if one fails."""
import pytest

from bruhos.body.tonypi import TonyPiBody


class _Cap:
    def __init__(self, fail=False):
        self.fail = fail
        self.released = False

    def release(self):
        self.released = True
        if self.fail:
            raise RuntimeError("camera driver error")


class _Imu:
    def __init__(self):
        self.closed = False

    def close(self):
        self.closed = True


def _body(cap, imu):
    body = TonyPiBody.__new__(TonyPiBody)
    body.cap = cap
    body.imu = imu
    return body


def test_close_closes_imu_even_when_camera_release_raises():
    cap, imu = _Cap(fail=True), _Imu()
    with pytest.raises(RuntimeError, match="camera driver error"):
        _body(cap, imu).close()
    assert cap.released
    assert imu.closed


def test_close_releases_both_normally():
    cap, imu = _Cap(), _Imu()
    _body(cap, imu).close()
    assert cap.released
    assert imu.closed
