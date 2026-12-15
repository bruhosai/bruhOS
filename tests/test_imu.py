"""MPU-6050 init against a fake smbus2 bus (no hardware)."""

import sys
import types

from bruhos.body.imu import MPU6050, PWR_MGMT_1, SMPLRT_DIV


def _fake_smbus2(monkeypatch):
    writes = []

    class FakeBus:
        def __init__(self, bus):
            self.bus = bus

        def write_byte_data(self, addr, reg, val):
            writes.append((addr, reg, val))

        def read_i2c_block_data(self, addr, reg, n):
            # az = +1g, ax = ay = 0: upright.
            return {0x3B: [0, 0], 0x3D: [0, 0], 0x3F: [0x40, 0x00]}[reg][:n]

        def close(self):
            pass

    fake = types.ModuleType("smbus2")
    fake.SMBus = FakeBus
    monkeypatch.setitem(sys.modules, "smbus2", fake)
    return writes


def test_init_clears_an_inherited_sample_rate_divider(monkeypatch):
    writes = _fake_smbus2(monkeypatch)
    imu = MPU6050()
    # Wake-up alone is not a reset: without the SMPLRT_DIV write, a divider left by a
    # previous program (up to 255) keeps throttling sensor-register refresh, so read()
    # returns stale tilt and fall detection lags.
    assert (0x68, PWR_MGMT_1, 0) in writes
    assert (0x68, SMPLRT_DIV, 0) in writes
    reading = imu.read()
    assert not reading.fallen
    assert reading.roll_deg == 0.0 and reading.pitch_deg == 0.0
