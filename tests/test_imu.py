"""MPU-6050 reads must take all three accel axes from one sample.

The accel registers update at the sample rate, so three separate 2-byte I2C
reads can straddle an update and mix axes from two instants: an upright ax
paired with a fallen ay/az reads as a zero vector and reports perfectly
upright mid-fall. read() must issue a single 6-byte burst from ACCEL_XOUT_H.
"""

import math
import sys
import types

from bruhos.body.imu import ACCEL_XOUT_H, MPU6050


def _bytes(*values):
    out = []
    for v in values:
        out += [(v >> 8) & 0xFF, v & 0xFF]
    return out


class FakeBus:
    """Register file whose sample changes after the first transaction."""

    def __init__(self, samples):
        self.samples = samples          # list of (ax, ay, az) raw counts
        self.reads = []
        self.writes = []

    def write_byte_data(self, addr, reg, value):
        self.writes.append((addr, reg, value))

    def read_i2c_block_data(self, addr, reg, length):
        self.reads.append((addr, reg, length))
        sample = self.samples[min(len(self.reads) - 1, len(self.samples) - 1)]
        data = _bytes(*sample)
        start = reg - ACCEL_XOUT_H
        return data[start:start + length]

    def close(self):
        pass


def _imu(monkeypatch, bus):
    monkeypatch.setitem(sys.modules, "smbus2", types.SimpleNamespace(SMBus=lambda n: bus))
    return MPU6050()


def test_read_is_one_burst_so_axes_come_from_one_sample(monkeypatch):
    # Upright, then fallen forward from the next sample on. Split reads would
    # take ax from the upright sample and ay/az from the fallen one (a zero
    # vector: roll 0, pitch 0, not fallen) exactly while the robot falls.
    bus = FakeBus([(0, 0, 16384), (-16384, 0, 0)])
    imu = _imu(monkeypatch, bus).read()
    assert bus.reads == [(0x68, ACCEL_XOUT_H, 6)]
    assert (imu.roll_deg, imu.pitch_deg, imu.fallen) == (0.0, 0.0, False)


def test_read_decodes_signed_axes_from_the_burst(monkeypatch):
    bus = FakeBus([(-8192, 8192, 11585)])
    imu = _imu(monkeypatch, bus).read()
    ax, ay, az = -8192 / 16384.0, 8192 / 16384.0, 11585 / 16384.0
    assert imu.roll_deg == round(math.degrees(math.atan2(ay, az)), 2)
    assert imu.pitch_deg == round(math.degrees(math.atan2(-ax, math.hypot(ay, az))), 2)
