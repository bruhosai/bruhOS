"""MPU-6050 fall direction: a sideways (roll-dominant) fall is not a backward fall."""

import sys
import types

from bruhos.body.imu import ACCEL_XOUT_H, MPU6050


class _FakeBus:
    regs: dict = {}

    def __init__(self, bus):
        pass

    def write_byte_data(self, addr, reg, value):
        pass

    def read_i2c_block_data(self, addr, reg, length):
        value = self.regs[reg] & 0xFFFF
        return [value >> 8, value & 0xFF]

    def close(self):
        pass


def _imu_reading(ax, ay, az):
    fake = types.ModuleType("smbus2")
    fake.SMBus = _FakeBus
    previous = sys.modules.get("smbus2")
    sys.modules["smbus2"] = fake
    try:
        imu = MPU6050()
    finally:
        if previous is None:
            del sys.modules["smbus2"]
        else:
            sys.modules["smbus2"] = previous
    for i, g in enumerate((ax, ay, az)):
        _FakeBus.regs[ACCEL_XOUT_H + 2 * i] = int(g * 16384)
    return imu.read()


def test_sideways_fall_direction_is_unknown_not_backward():
    reading = _imu_reading(0.0, 1.0, 0.0)  # roll 90 deg, pitch 0
    assert reading.fallen
    assert reading.fell_forward is None


def test_roll_dominant_fall_direction_is_unknown():
    reading = _imu_reading(0.17, 0.98, 0.1)  # roll ~84 deg, pitch ~-10 deg
    assert reading.fallen
    assert reading.fell_forward is None


def test_forward_and_backward_falls_keep_direction():
    assert _imu_reading(-0.98, 0.0, 0.17).fell_forward is True
    assert _imu_reading(0.98, 0.0, 0.17).fell_forward is False


def test_upright_is_not_fallen():
    reading = _imu_reading(0.0, 0.0, 1.0)
    assert not reading.fallen
    assert reading.fell_forward is None
