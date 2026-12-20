"""Fall-detection config: thresholds/signs that would silently disable or invert
fall detection are refused at load, on both bodies that read an IMU."""

import math

import pytest

from bruhos.body.eliza_bridge import ElizaBridgeBody
from bruhos.body.imu import MPU6050


@pytest.mark.parametrize("fall_deg", [0, -5.0, 90.0, 95.0, math.nan, math.inf, True])
def test_mpu6050_refuses_fall_deg_that_cannot_detect_a_flat_fall(fall_deg):
    # Validation runs before the smbus2 import, so this needs no I2C hardware.
    with pytest.raises(ValueError, match="fall_deg"):
        MPU6050(fall_deg=fall_deg)


@pytest.mark.parametrize("forward_sign", [0, 2, -2, 0.5, True])
def test_mpu6050_refuses_forward_sign_that_zeroes_or_scales_pitch(forward_sign):
    with pytest.raises(ValueError, match="forward_sign"):
        MPU6050(forward_sign=forward_sign)


@pytest.mark.parametrize("body", [
    {"fall_deg": 0}, {"fall_deg": 90.0}, {"fall_deg": 120.0}, {"fall_deg": math.nan},
    {"fall_deg": True}, {"forward_sign": 0}, {"forward_sign": 0.5}, {"forward_sign": 2},
    # int() before the check would let these through as 1:
    {"forward_sign": True}, {"forward_sign": 1.9}, {"forward_sign": -1.5},
])
def test_bridge_refuses_fall_config_that_disables_detection(body):
    # Refused before connecting: the URL is never dialed.
    with pytest.raises(ValueError, match="fall_deg|forward_sign"):
        ElizaBridgeBody({"body": {"url": "ws://127.0.0.1:1", **body}})
