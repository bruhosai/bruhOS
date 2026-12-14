"""MPU-6050 init/read against a fake I2C bus (no smbus2, no hardware)."""

import sys
import types

from bruhos.body.imu import ACCEL_CONFIG, PWR_MGMT_1, MPU6050


class FakeBus:
    def __init__(self, bus):
        self.writes = []

    def write_byte_data(self, addr, reg, value):
        self.writes.append((addr, reg, value))

    def read_i2c_block_data(self, addr, reg, length):
        # Upright: az = 16384 LSB = 1g at the +-2g range, ax = ay = 0.
        return [0x40, 0x00] if reg == 0x3F else [0x00, 0x00]

    def close(self):
        pass


def _make_imu(monkeypatch):
    fake = types.ModuleType("smbus2")
    fake.SMBus = FakeBus
    monkeypatch.setitem(sys.modules, "smbus2", fake)
    return MPU6050()


def test_init_establishes_the_accel_range_the_scale_assumes(monkeypatch):
    imu = _make_imu(monkeypatch)
    # Wake alone does not reset ACCEL_CONFIG; without this write a range or
    # self-test setting left by a previous program silently carries over.
    assert (0x68, PWR_MGMT_1, 0) in imu.bus.writes
    assert (0x68, ACCEL_CONFIG, 0) in imu.bus.writes


def test_read_upright_is_not_fallen(monkeypatch):
    imu = _make_imu(monkeypatch)
    reading = imu.read()
    assert reading.roll_deg == 0.0
    assert reading.pitch_deg == 0.0
    assert reading.fallen is False
    assert reading.fell_forward is None
