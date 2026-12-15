"""MPU6050 fall classification must ignore dynamic-acceleration samples.

Tilt from an accelerometer assumes gravity is the only acceleration (|a| ~= 1g).
An upright robot accelerating/kicked at 1.5g reads ax=-1.5g, az=1g, which the old
per-axis tilt check classified as pitch=56.31 deg > fall_deg=55: fallen, fell_forward.
The runtime then enters fall recovery (stand_up) on a robot that never fell.
"""
import sys
import types

import pytest


class FakeBus:
    regs = {}

    def __init__(self, bus):
        pass

    def write_byte_data(self, addr, reg, val):
        pass

    def read_i2c_block_data(self, addr, reg, n):
        v = FakeBus.regs[reg] & 0xFFFF
        return [v >> 8, v & 0xFF]

    def close(self):
        pass


@pytest.fixture()
def imu(monkeypatch):
    monkeypatch.setitem(sys.modules, "smbus2", types.SimpleNamespace(SMBus=FakeBus))
    from bruhos.body.imu import MPU6050

    return MPU6050()


def read_g(imu, ax, ay, az):
    from bruhos.body.imu import ACCEL_SCALE, ACCEL_XOUT_H

    for i, a in enumerate((ax, ay, az)):
        FakeBus.regs[ACCEL_XOUT_H + 2 * i] = round(a * ACCEL_SCALE)
    return imu.read()


def test_upright_forward_acceleration_is_not_a_fall(imu):
    reading = read_g(imu, -1.5, 0.0, 1.0)  # |a| = 1.80g, apparent pitch 56.31 deg
    assert reading.pitch_deg == pytest.approx(56.31, abs=0.01)
    assert not reading.fallen
    assert reading.fell_forward is None


def test_upright_lateral_acceleration_is_not_a_fall(imu):
    reading = read_g(imu, 0.0, 1.5, 1.0)  # |a| = 1.80g, apparent roll 56.31 deg
    assert not reading.fallen
    assert reading.fell_forward is None


def test_settled_forward_fall_still_detected(imu):
    reading = read_g(imu, -1.0, 0.0, 0.0)  # |a| = 1g, pitch 90 deg
    assert reading.fallen
    assert reading.fell_forward is True


def test_settled_sideways_fall_still_detected(imu):
    reading = read_g(imu, 0.0, 1.0, 0.0)  # |a| = 1g, roll 90 deg
    assert reading.fallen


def test_upright_static_is_not_a_fall(imu):
    reading = read_g(imu, 0.0, 0.0, 1.0)
    assert not reading.fallen
    assert reading.fell_forward is None
