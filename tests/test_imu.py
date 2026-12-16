"""MPU6050 init must establish the register defaults it assumes.

``ACCEL_SCALE`` is the +-2g power-on sensitivity, but the chip can keep
power -- and a previous program's accel range, sample-rate divider, DLPF
and axis-standby settings -- across a Pi or process restart. Waking it
(PWR_MGMT_1 = 0) left that inherited state in place, so fall detection
could run on a silently wrong scale. Init now resets the device first,
then wakes it.
"""

import sys
from types import SimpleNamespace

from bruhos.body.imu import ACCEL_XOUT_H, DEVICE_RESET, PWR_MGMT_1, MPU6050


class FakeBus:
    writes = []

    def __init__(self, bus):
        self.bus = bus

    def write_byte_data(self, addr, reg, value):
        type(self).writes.append((addr, reg, value))

    def read_i2c_block_data(self, addr, reg, length):
        # Upright: ax = ay = 0, az = 16384 LSB = 1g at the +-2g scale.
        return [0x40, 0x00] if reg == ACCEL_XOUT_H + 4 else [0x00, 0x00]

    def close(self):
        pass


def test_init_resets_then_wakes(monkeypatch):
    FakeBus.writes = []
    monkeypatch.setitem(sys.modules, "smbus2", SimpleNamespace(SMBus=FakeBus))
    imu = MPU6050()
    assert FakeBus.writes == [(0x68, PWR_MGMT_1, DEVICE_RESET), (0x68, PWR_MGMT_1, 0)]
    reading = imu.read()
    assert not reading.fallen
    assert reading.roll_deg == 0.0 and reading.pitch_deg == 0.0
