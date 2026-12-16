import sys
import types

import pytest

from bruhos.body.imu import MPU6050


class FakeBus:
    instances = []
    who_am_i = 0x68

    def __init__(self, bus):
        self.bus = bus
        self.writes = []
        self.closed = False
        FakeBus.instances.append(self)

    def read_byte_data(self, addr, reg):
        assert reg == 0x75  # WHO_AM_I
        return FakeBus.who_am_i

    def write_byte_data(self, addr, reg, val):
        self.writes.append((addr, reg, val))

    def read_i2c_block_data(self, addr, reg, n):
        # Upright: ax = ay = 0, az = +1g (16384 LSB at the +-2g range).
        return [0x40, 0x00] if reg == 0x3F else [0x00, 0x00]

    def close(self):
        self.closed = True


@pytest.fixture
def fake_bus(monkeypatch):
    FakeBus.instances = []
    FakeBus.who_am_i = 0x68
    monkeypatch.setitem(sys.modules, "smbus2", types.SimpleNamespace(SMBus=FakeBus))
    return FakeBus


def test_wrong_device_at_imu_address_is_refused_before_wake_write(fake_bus):
    fake_bus.who_am_i = 0x70  # some other chip answering at 0x68, not an MPU-6050
    with pytest.raises(RuntimeError, match="WHO_AM_I is 0x70"):
        MPU6050()
    bus = fake_bus.instances[0]
    assert bus.writes == []  # never write the wake register into a foreign device
    assert bus.closed


def test_genuine_mpu6050_wakes_and_reads_upright(fake_bus):
    imu = MPU6050()
    assert fake_bus.instances[0].writes == [(0x68, 0x6B, 0)]
    reading = imu.read()
    assert not reading.fallen
    assert (reading.roll_deg, reading.pitch_deg) == (0.0, 0.0)


def test_identity_value_is_fixed_when_ad0_selects_0x69(fake_bus):
    imu = MPU6050(address=0x69)
    assert fake_bus.instances[0].writes == [(0x69, 0x6B, 0)]
    assert not imu.read().fallen
