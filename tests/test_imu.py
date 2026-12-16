"""MPU-6050 accel reads: one burst transaction, signed big-endian axes."""

import sys
import types

from bruhos.body.imu import ACCEL_XOUT_H, MPU6050


def _bytes(*axes):
    out = []
    for v in axes:
        v &= 0xFFFF
        out += [v >> 8, v & 0xFF]
    return out


class FakeBus:
    def __init__(self, data):
        self.data = data
        self.reads = []
        self.writes = []

    def write_byte_data(self, addr, reg, value):
        self.writes.append((addr, reg, value))

    def read_i2c_block_data(self, addr, reg, length):
        self.reads.append((addr, reg, length))
        return self.data[:length]

    def close(self):
        pass


def _imu(monkeypatch, data):
    bus = FakeBus(data)
    monkeypatch.setitem(sys.modules, "smbus2", types.SimpleNamespace(SMBus=lambda _: bus))
    return MPU6050(), bus


def test_read_is_a_single_burst_transaction(monkeypatch):
    imu, bus = _imu(monkeypatch, _bytes(0, 0, 16384))  # az = +1g: upright
    reading = imu.read()
    assert bus.reads == [(0x68, ACCEL_XOUT_H, 6)]
    assert reading.roll_deg == 0.0
    assert reading.pitch_deg == 0.0
    assert not reading.fallen
    assert reading.fell_forward is None


def test_read_decodes_signed_axes(monkeypatch):
    imu, _ = _imu(monkeypatch, _bytes(-16384, 0, 0))  # ax = -1g: pitched fully forward
    reading = imu.read()
    assert reading.pitch_deg == 90.0
    assert reading.fallen
    assert reading.fell_forward is True

    imu, _ = _imu(monkeypatch, _bytes(0, -16384, 0))  # ay = -1g: rolled fully sideways
    reading = imu.read()
    assert reading.roll_deg == -90.0
    assert reading.fallen
