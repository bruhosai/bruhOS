"""MPU-6050 init must not inherit a narrow DLPF setting from a previous program."""

import sys
import types
from unittest import mock

from bruhos.body.imu import CONFIG, PWR_MGMT_1, MPU6050


class FakeBus:
    """Records register writes; CONFIG starts at a preset inherited value."""

    def __init__(self, config):
        self.regs = {CONFIG: config}
        self.writes = []

    def write_byte_data(self, addr, reg, value):
        self.writes.append((addr, reg, value))
        self.regs[reg] = value

    def read_i2c_block_data(self, addr, reg, length):
        # Upright: az = +1g (16384 LSB), ax = ay = 0.
        words = {0x3B: 0, 0x3D: 0, 0x3F: 16384}
        v = words[reg]
        return [v >> 8, v & 0xFF][:length]

    def close(self):
        pass


def _make_imu(config):
    bus = FakeBus(config)
    fake_smbus2 = types.SimpleNamespace(SMBus=lambda _bus: bus)
    with mock.patch.dict(sys.modules, {"smbus2": fake_smbus2}):
        imu = MPU6050()
    return imu, bus


def test_init_clears_an_inherited_narrow_dlpf():
    # DLPF_CFG=6 low-passes the accelerometer at 5 Hz with 19 ms of delay.
    # Registers survive a process restart (only a power cycle resets them)
    # and waking via PWR_MGMT_1 alone does not clear it, so read() would
    # report lagging tilt and fall detection would cross fall_deg late.
    imu, bus = _make_imu(0x06)
    assert bus.writes == [(0x68, PWR_MGMT_1, 0), (0x68, CONFIG, 0)]
    assert bus.regs[CONFIG] & 0x07 == 0
    reading = imu.read()
    assert not reading.fallen
    assert reading.roll_deg == 0.0 and reading.pitch_deg == 0.0


def test_init_establishes_power_on_config_from_reserved_dlpf():
    # DLPF_CFG=7 is reserved/undefined; init must not leave it in place.
    _imu, bus = _make_imu(0x07)
    assert (0x68, CONFIG, 0) in bus.writes
    assert bus.regs[CONFIG] == 0
