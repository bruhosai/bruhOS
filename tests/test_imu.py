"""MPU-6050 init must not inherit accelerometer standby from a previous program."""

import sys
import types
from unittest import mock

from bruhos.body.imu import MPU6050

PWR_MGMT_1 = 0x6B
PWR_MGMT_2 = 0x6C


class FakeBus:
    """Records register writes; PWR_MGMT_2 starts at a preset value."""

    def __init__(self, pwr_mgmt_2):
        self.pwr_mgmt_2 = pwr_mgmt_2
        self.writes = []

    def write_byte_data(self, addr, reg, value):
        self.writes.append((addr, reg, value))

    def read_byte_data(self, addr, reg):
        assert reg == PWR_MGMT_2
        return self.pwr_mgmt_2

    def read_i2c_block_data(self, addr, reg, length):
        # Upright: az = +1g (16384 LSB), ax = ay = 0.
        words = {0x3B: 0, 0x3D: 0, 0x3F: 16384}
        v = words[reg]
        return [v >> 8, v & 0xFF]

    def close(self):
        pass


def _make_imu(pwr_mgmt_2):
    bus = FakeBus(pwr_mgmt_2)
    fake_smbus2 = types.SimpleNamespace(SMBus=lambda _bus: bus)
    with mock.patch.dict(sys.modules, {"smbus2": fake_smbus2}):
        imu = MPU6050()
    return imu, bus


def test_init_clears_inherited_accel_standby():
    # 0x3F = STBY_XA|STBY_YA|STBY_ZA|STBY_XG|STBY_YG|STBY_ZG, a low-power
    # config a previous program may have left behind (registers survive a
    # process restart; only a power cycle resets them). Waking via
    # PWR_MGMT_1 alone leaves the accelerometer axes in standby, so read()
    # never sees fresh tilt and fall detection is blind.
    imu, bus = _make_imu(0x3F)
    # Accel standby bits (5:3) cleared; gyro standby bits (2:0) preserved.
    assert bus.writes == [(0x68, PWR_MGMT_1, 0), (0x68, PWR_MGMT_2, 0x07)]
    assert not imu.read().fallen


def test_init_leaves_enabled_accel_axes_alone():
    # Accel axes already enabled (only gyro standby set): no PWR_MGMT_2 write.
    _imu, bus = _make_imu(0x07)
    assert bus.writes == [(0x68, PWR_MGMT_1, 0)]
