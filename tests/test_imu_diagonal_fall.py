"""Diagonal-tip fall detection for the MPU-6050 reader (fake I2C bus, no hardware)."""

from bruhos.body.imu import ACCEL_SCALE, MPU6050


class FakeBus:
    def __init__(self, accel_g):
        self.accel_g = accel_g

    def read_i2c_block_data(self, addr, reg, n):
        v = int(round(self.accel_g[(reg - 0x3B) // 2] * ACCEL_SCALE)) & 0xFFFF
        return [v >> 8, v & 0xFF]


def reader(accel_g, fall_deg=55.0):
    m = MPU6050.__new__(MPU6050)
    m.bus, m.addr, m.fall_deg, m.forward_sign = FakeBus(accel_g), 0x68, fall_deg, 1
    return m


def test_diagonal_tip_past_fall_deg_is_fallen():
    # roll ~= pitch ~= 50 deg (each under the 55 deg threshold) but the total
    # tilt from vertical is ~65.6 deg: the robot is down, diagonally.
    imu = reader((-0.766, 0.492, 0.413)).read()
    assert abs(imu.roll_deg) < 55.0 and abs(imu.pitch_deg) < 55.0
    assert imu.fallen is True
    assert imu.fell_forward is True


def test_upright_and_mild_diagonal_tilt_are_not_fallen():
    assert reader((0.0, 0.0, 1.0)).read().fallen is False
    # ~28 deg total tilt split across both axes.
    assert reader((-0.35, 0.35, 0.87)).read().fallen is False


def test_single_axis_fall_still_detected():
    assert reader((0.0, 0.94, 0.34)).read().fallen is True   # roll ~70 deg
    assert reader((-0.94, 0.0, 0.34)).read().fallen is True  # pitch ~70 deg
